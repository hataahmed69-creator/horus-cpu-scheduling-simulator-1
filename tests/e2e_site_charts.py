"""Browser check of the static site's comparison charts against the Python engine.

Needs Playwright + Chromium:  python tests/e2e_site_charts.py [screenshot_dir]
Opens site/index.html, drives the UI like a user, and compares every bar with scheduler.compare_all().
"""
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from playwright.sync_api import sync_playwright  # noqa: E402

from scheduler import Process, compare_all  # noqa: E402
from scheduler.metrics import average_chart_data  # noqa: E402
from scheduler.presets import PRESETS  # noqa: E402

KEYS = dict(zip(["A", "B", "C", "D1", "D2", "E"], PRESETS))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
ALGO_ORDER = ["FCFS", "SJF", "SRTF", "PRIO_NP", "PRIO_P", "RR"]


def bars(page, chart_id):
    return {el.get_attribute("data-algo"): float(el.get_attribute("data-value"))
            for el in page.locator(f"#{chart_id} .hc-item").all()}


def expected(procs, q):
    results, _ = compare_all(procs, q)
    return {m: {d["algo"]: d["value"] for d in average_chart_data(results, m)} for m in ("WT", "TAT")}, results


def check_bars(page, procs, q, label):
    exp, _ = expected(procs, q)
    for metric, chart in (("WT", "chart-wt"), ("TAT", "chart-tat")):
        got = bars(page, chart)
        assert set(got) == set(exp[metric]), (label, metric, got.keys(), exp[metric].keys())
        for algo, value in exp[metric].items():
            assert abs(got[algo] - value) < 1e-9, (label, metric, algo, got[algo], value)
    # the table beside the charts shows the same numbers
    rows = page.locator("#compare-rows tr").all()
    assert len(rows) == len(exp["WT"]), label
    for row, algo in zip(rows, [a for a in ALGO_ORDER if a in exp["WT"]]):
        cells = [c.inner_text() for c in row.locator("td").all()]
        assert abs(float(cells[1]) - exp["WT"][algo]) < 0.006 and abs(float(cells[2]) - exp["TAT"][algo]) < 0.006, (label, cells)
    print("ok", label, f"{len(exp['WT'])} bars")


def go(page, name):
    page.click(f'.nav-link[data-page="{name}"]')
    page.wait_for_timeout(250)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/fonts.g*/**", lambda r: r.abort())
    page.goto((ROOT / "site" / "index.html").as_uri(), wait_until="domcontentloaded")
    page.wait_for_timeout(400)

    # 1. every lecture example, quantum 3
    go(page, "simulator")
    page.select_option("#algorithm", "RR")
    page.fill("#quantum", "3")
    for key, name in KEYS.items():
        go(page, "simulator")
        page.select_option("#preset-select", key)
        page.fill("#quantum", "3")
        go(page, "compare")
        check_bars(page, PRESETS[name], 3, f"example {key}")

    # 2. quantum change on example E updates only through the page (lecture values 17/3 and 19/3)
    go(page, "simulator")
    page.select_option("#preset-select", "E")
    for q in (4, 2, 7):
        page.fill("#quantum", str(q))
        page.wait_for_timeout(300)                       # debounced refresh, no navigation needed
        exp, _ = expected(PRESETS[KEYS["E"]], q)
        assert abs(bars(page, "chart-wt")["RR"] - exp["WT"]["RR"]) < 1e-9, q
        assert f"(q={q})" in page.inner_text("#chart-wt"), "quantum must appear in the algorithm name"
    page.fill("#quantum", "4")
    page.wait_for_timeout(300)
    assert abs(bars(page, "chart-wt")["RR"] - float(Fraction(17, 3))) < 1e-9
    print("ok quantum changes refresh the Round Robin bars (17/3 at q=4)")

    # 3. editing a burst time refreshes both charts
    page.select_option("#preset-select", "B")
    page.wait_for_timeout(250)
    page.locator("#process-rows tr").first.locator("input").nth(2).fill("12")
    page.wait_for_timeout(300)
    edited = [Process("P1", 0, 12), Process("P2", 2, 4), Process("P3", 4, 1), Process("P4", 5, 4)]
    page.fill("#quantum", "3")
    page.wait_for_timeout(300)
    check_bars(page, edited, 3, "edited burst time")

    # 4. invalid data -> guidance, no empty/broken chart
    page.locator("#process-rows tr").first.locator("input").nth(2).fill("0")
    page.wait_for_timeout(300)
    text = page.evaluate("document.querySelector('#chart-wt').innerText")
    assert "لا توجد بيانات صالحة" in text and page.locator("#chart-wt svg").count() == 0, text
    print("ok invalid input shows guidance instead of a chart")

    # 5. running the simulation keeps charts in sync
    page.locator("#process-rows tr").first.locator("input").nth(2).fill("7")
    page.select_option("#algorithm", "FCFS")
    page.click("#run-btn")
    page.wait_for_timeout(300)
    check_bars(page, [Process("P1", 0, 7), Process("P2", 2, 4), Process("P3", 4, 1), Process("P4", 5, 4)], 3, "after run")

    # 6. layout on desktop and mobile
    go(page, "compare")
    if OUT:
        OUT.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(OUT / "compare_desktop.png"), full_page=True)
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mobile.route("**/fonts.g*/**", lambda r: r.abort())
    mobile.goto((ROOT / "site" / "index.html").as_uri(), wait_until="domcontentloaded")
    mobile.click('.nav-link[data-page="simulator"]')
    mobile.select_option("#preset-select", "C")
    mobile.click('.nav-link[data-page="compare"]')
    mobile.wait_for_timeout(300)
    check_bars(mobile, PRESETS[KEYS["C"]], 4, "mobile example C")
    overflow = mobile.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    scale = mobile.evaluate("document.querySelector('#chart-wt svg').getBoundingClientRect().width / 420")
    name_px = 11.5 * scale
    print(f"mobile page overflow: {overflow}px, chart scale {scale:.2f}, label font ~{name_px:.1f}px")
    assert overflow <= 0 and name_px >= 8.5
    if OUT:
        mobile.screenshot(path=str(OUT / "compare_mobile.png"), full_page=True)
    assert not errors, errors
    browser.close()
print("e2e site charts passed")
