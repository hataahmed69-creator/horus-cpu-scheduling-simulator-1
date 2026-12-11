"""Run with:  python tests/test_scheduler.py   (or pytest)"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduler import ALGORITHMS, IDLE, Process, simulate  # noqa: E402
from scheduler.presets import PRESETS, REFERENCE, review_against_reference  # noqa: E402
from scheduler.validation import (read_csv_text, validate_processes)  # noqa: E402

NAMES = list(PRESETS)


def tuples(res):
    return [(s.pid, s.start, s.end) for s in res.segments]


def test_all_lecture_references():
    for (name, algo, q), ref in REFERENCE.items():
        res = simulate(PRESETS[name], algo, q)
        checks = review_against_reference(ref, res)
        assert all(checks.values()), (name, algo, q, checks)


def test_priority_np_and_p_match_when_all_arrive_at_zero():
    c = PRESETS[NAMES[2]]
    assert tuples(simulate(c, "PRIO_NP")) == tuples(simulate(c, "PRIO_P"))


def test_round_robin_quantum_boundaries_and_arrival_order():
    res = simulate(PRESETS[NAMES[5]], "RR", 4)
    assert tuples(res) == [("P1", 0, 4), ("P2", 4, 7), ("P3", 7, 10), ("P1", 10, 14),
                           ("P1", 14, 18), ("P1", 18, 22), ("P1", 22, 26), ("P1", 26, 30)]
    # arrival during a slice enters the queue BEFORE the preempted process
    res = simulate([Process("P1", 0, 5), Process("P2", 2, 3)], "RR", 2)
    assert tuples(res) == [("P1", 0, 2), ("P2", 2, 4), ("P1", 4, 6), ("P2", 6, 7), ("P1", 7, 8)]


def test_tie_rules():
    # SRTF: tie keeps current process
    r = simulate([Process("P1", 0, 4), Process("P2", 1, 3)], "SRTF")
    assert tuples(r) == [("P1", 0, 4), ("P2", 4, 7)]
    # Preemptive priority: equal priority does not preempt
    r = simulate([Process("P1", 0, 4, 2), Process("P2", 1, 2, 2)], "PRIO_P")
    assert tuples(r) == [("P1", 0, 4), ("P2", 4, 6)]
    # SJF: equal burst -> input order
    r = simulate([Process("A", 0, 3), Process("B", 0, 3)], "SJF")
    assert [s.pid for s in r.segments] == ["A", "B"]


def test_idle_and_metrics_definitions():
    r = simulate([Process("A", 3, 2)], "FCFS")
    assert tuples(r) == [(IDLE, 0, 3), ("A", 3, 5)]
    assert r.total_time == 5 and abs(r.utilization - 40) < 1e-9 and abs(r.throughput - 0.2) < 1e-9
    assert r.rows[0]["Response"] == 0 and r.rows[0]["WT"] == 0


def test_invariants_on_random_inputs():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(1, 7)
        procs = [Process(f"P{i + 1}", rng.randint(0, 12), rng.randint(1, 9), rng.randint(1, 4)) for i in range(n)]
        for algo in ALGORITHMS:
            res = simulate(procs, algo, rng.randint(1, 5))
            segs = res.segments
            assert segs[0].start == 0 and all(a.end == b.start for a, b in zip(segs, segs[1:]))
            for p in procs:
                mine = [s for s in segs if s.pid == p.pid]
                assert sum(s.duration for s in mine) == p.bt
                assert min(s.start for s in mine) >= p.at
                if algo in ("FCFS", "SJF", "PRIO_NP"):
                    assert len(mine) == 1
            for row in res.rows:
                assert row["WT"] >= 0 and row["Response"] >= 0 and row["CT"] >= row["AT"] + row["BT"]


def test_validation_and_csv():
    assert validate_processes([Process("A", 0, 0)])
    assert validate_processes([Process("A", 0, 1), Process("A", 0, 1)])
    assert validate_processes([Process("A", -1, 1)])
    assert validate_processes([Process("A", 0, 1)], "PRIO_P")
    assert not validate_processes([Process("A", 0, 1)], "FCFS")
    assert validate_processes([Process("A", 0, 1)], "RR", 0)
    df, errs = read_csv_text("pid,arrival,burst\nP1,0,3\nP2,1,2\n")
    assert not errs and list(df["Process ID"]) == ["P1", "P2"] and df["Priority"].isna().all()
    assert read_csv_text("a,b\n1,2\n")[1]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
