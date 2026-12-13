"""Chart data must come from, and agree with, the simulation results.  Run: python tests/test_chart_data.py

Expected numbers are recomputed here from first principles (CT/TAT/WT from the execution segments), not
by calling the function under test, and lecture reference averages are used as an extra, separate check.
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduler import ALGORITHMS, IDLE, Process, compare_all, simulate  # noqa: E402
from scheduler.metrics import average_chart_data  # noqa: E402
from scheduler.presets import PRESETS, REFERENCE  # noqa: E402

NAMES = list(PRESETS)


def mean_from_segments(procs, res, metric):
    """Independent average: rebuild CT from the Gantt segments, then TAT = CT - AT and WT = TAT - BT."""
    total = Fraction(0)
    for p in procs:
        ct = max(s.end for s in res.segments if s.pid == p.pid)
        tat = ct - p.at
        total += tat if metric == "TAT" else tat - p.bt
    return total / len(procs)


def test_chart_values_equal_average_of_every_algorithm_result():
    for name in NAMES:
        for q in (1, 2, 4, 7):
            procs = PRESETS[name]
            results, skipped = compare_all(procs, q)
            has_prio = all(p.priority is not None for p in procs)
            assert len(results) == (6 if has_prio else 4), (name, list(results))
            assert (not skipped) == has_prio
            for metric in ("WT", "TAT"):
                data = average_chart_data(results, metric)
                assert [d["algo"] for d in data] == list(results), "one bar per compared algorithm, in order"
                for d in data:
                    res = results[d["algo"]]
                    expected = mean_from_segments(procs, res, metric)
                    assert Fraction(d["exact"]) == expected, (name, q, d["algo"], metric)
                    assert abs(d["value"] - float(expected)) < 1e-12
                    assert d["value"] == (res.avg_wt if metric == "WT" else res.avg_tat)   # same number as the table


def test_all_algorithms_run_on_the_same_processes():
    procs = PRESETS[NAMES[2]]
    before = [(p.pid, p.at, p.bt, p.priority) for p in procs]
    results, _ = compare_all(procs, 3)
    assert [(p.pid, p.at, p.bt, p.priority) for p in procs] == before
    for res in results.values():
        assert [(r["Process"], r["AT"], r["BT"], r["Priority"]) for r in res.rows] == before


def test_round_robin_label_shows_quantum_and_chart_follows_quantum():
    e = PRESETS[NAMES[5]]
    for q, wt, tat in ((4, Fraction(17, 3), Fraction(47, 3)), (2, Fraction(19, 3), Fraction(49, 3))):
        results, _ = compare_all(e, q)
        rr_wt = next(d for d in average_chart_data(results, "WT") if d["algo"] == "RR")
        rr_tat = next(d for d in average_chart_data(results, "TAT") if d["algo"] == "RR")
        assert rr_wt["label"] == f"Round Robin (q={q})" and rr_wt["quantum"] == q
        assert Fraction(rr_wt["exact"]) == wt and Fraction(rr_tat["exact"]) == tat      # lecture values
    # changing the quantum changes only the Round Robin bar
    a, _ = compare_all(e, 4)
    b, _ = compare_all(e, 2)
    for key in a:
        same = a[key].avg_wt == b[key].avg_wt
        assert same == (key != "RR"), key


def test_lecture_reference_averages_appear_in_chart_data():
    for (name, algo, q), ref in REFERENCE.items():
        results, _ = compare_all(PRESETS[name], q or 4)
        for metric, ref_key in (("WT", "avg_wt"), ("TAT", "avg_tat")):
            d = next(x for x in average_chart_data(results, metric) if x["algo"] == algo)
            assert abs(d["value"] - ref[ref_key]) < 1e-9, (name, algo, q, metric)


def test_chart_updates_when_processes_change():
    base = [Process("P1", 0, 5, 2), Process("P2", 1, 3, 1)]
    first, _ = compare_all(base, 2)
    changed = [Process("P1", 0, 9, 2), Process("P2", 1, 3, 1)]          # longer burst
    second, _ = compare_all(changed, 2)
    f = {d["algo"]: d["value"] for d in average_chart_data(first, "TAT")}
    s = {d["algo"]: d["value"] for d in average_chart_data(second, "TAT")}
    assert f != s and all(s[k] >= f[k] for k in f)


def test_no_priorities_means_no_invented_priority_bars_and_invalid_input_rejected():
    results, skipped = compare_all([Process("A", 0, 2), Process("B", 1, 2)], 2)
    assert "PRIO_NP" not in results and "PRIO_P" not in results and len(skipped) == 2
    for bad in (lambda: compare_all([], 2), lambda: compare_all([Process("A", 0, 0)], 2),
                lambda: compare_all([Process("A", 0, 2)], 0), lambda: compare_all([Process("A", 0, 2)], 2.5),
                lambda: average_chart_data(results, "RT")):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")


def test_figure_builder_when_plotly_is_installed():
    try:
        import plotly  # noqa: F401
    except ImportError:
        print("   (plotly not installed here: figure builder not exercised)")
        return
    from components.charts import average_bar_chart
    results, _ = compare_all(PRESETS[NAMES[5]], 4)
    for metric in ("WT", "TAT"):
        fig = average_bar_chart(results, metric)
        bar = fig.data[0]
        assert list(bar.x) == [d["label"] for d in average_chart_data(results, metric)]
        assert [round(v, 9) for v in bar.y] == [round(d["value"], 9) for d in average_chart_data(results, metric)]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
