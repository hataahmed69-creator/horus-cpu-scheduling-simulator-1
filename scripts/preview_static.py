"""Static visual preview of the UI building blocks (no Streamlit needed).

Renders header, results, Gantt, tables and comparison HTML with the real theme CSS and saves
screenshots at desktop and mobile widths. Streamlit widgets are NOT part of this preview.
    python scripts/preview_static.py [output_dir]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from components import markup as m  # noqa: E402
from components.theme import CSS  # noqa: E402
from scheduler import ALGORITHMS, Process, simulate  # noqa: E402
from scheduler.presets import PRESETS  # noqa: E402


def build_page() -> str:
    e = list(PRESETS)[5]
    rr = simulate(PRESETS[e], "RR", 2)
    idle = simulate([Process("P1", 3, 2), Process("P2", 4, 6), Process("P3", 20, 3)], "FCFS")
    b = list(PRESETS)[1]
    results = {k: simulate(PRESETS[b], k, 3) for k in ("FCFS", "SJF", "SRTF", "RR")}
    parts = [m.header_html(None),
             m.section_head("مساحة العمل", "ابدأ بإدخال العمليات.", "اختر مثالاً من المحاضرات أو أدخل العمليات يدويًا."),
             f'<div class="nx-panel">{m.field("الكوانتم الزمني")}{m.errors_html(["الكوانتم الزمني يجب أن يكون عددًا صحيحًا لا يقل عن 1."])}</div>',
             m.invalid_state(2), m.empty_state(),
             m.section_head("النتائج", "الأداء في لمحة."), m.stats_html(rr, 3),
             m.section_head("مخطط جانت", "كيف نُفِّذت العمليات."), m.gantt_html([("Round Robin (q=2)", rr)]),
             m.section_head("مخطط جانت مع فترة خمول", "CPU Idle"), m.gantt_html([("FCFS", idle)]),
             m.section_head("نتائج العمليات", "جدول لكل عملية."), m.results_table_html(rr),
             m.section_head("المقارنة", "مقارنة الخوارزميات."), m.comparison_table_html(results),
             m.gantt_html([(r.label, r) for r in results.values()])]
    return (f'<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<style>{CSS}body{{margin:0}}.page{{max-width:1120px;margin:0 auto;padding:1rem 1.25rem}}'
            f'.stApp{{min-height:100vh}}</style><div class="stApp"><div class="page">{"".join(parts)}</div></div></html>')


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "preview")
    out.mkdir(parents=True, exist_ok=True)
    (out / "preview.html").write_text(build_page(), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, w, h in (("desktop", 1280, 900), ("mobile", 390, 800)):
            page = browser.new_page(viewport={"width": w, "height": h})
            page.goto((out / "preview.html").resolve().as_uri())
            page.screenshot(path=str(out / f"preview_{name}.png"), full_page=True)
            overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            print(name, "horizontal page overflow px:", overflow)
        browser.close()


if __name__ == "__main__":
    main()
