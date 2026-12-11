"""Lecture example presets and their lecture-provided reference results.

References are used ONLY to review calculated results; the scheduler never reads them.
D1/D2 are practice exercises: the lectures give no final answers, so none are stored.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .models import Process, ScheduleResult, IDLE


def _p(rows) -> List[Process]:
    return [Process(*r, order=i) if len(r) == 4 else Process(r[0], r[1], r[2], None, i)
            for i, r in enumerate(rows)]


PRESETS: Dict[str, List[Process]] = {
    "A — FCFS & SJF (all arrive at 0)": _p([("P1", 0, 6), ("P2", 0, 8), ("P3", 0, 7), ("P4", 0, 3)]),
    "B — SRTF with arrivals": _p([("P1", 0, 7), ("P2", 2, 4), ("P3", 4, 1), ("P4", 5, 4)]),
    "C — Priority (all arrive at 0)": _p([("P1", 0, 10, 3), ("P2", 0, 1, 1), ("P3", 0, 2, 4),
                                          ("P4", 0, 1, 5), ("P5", 0, 5, 2)]),
    "D1 — Priority with arrivals (practice)": _p([("P1", 0, 5, 3), ("P2", 2, 6, 1), ("P3", 5, 4, 2),
                                                  ("P4", 7, 2, 5), ("P5", 9, 5, 4)]),
    "D2 — Priority with arrivals (practice)": _p([("P1", 0, 5, 3), ("P2", 2, 9, 4), ("P3", 3, 4, 1),
                                                  ("P4", 5, 2, 2), ("P5", 6, 1, 5), ("P6", 8, 8, 2)]),
    "E — FCFS & Round Robin (all arrive at 0)": _p([("P1", 0, 24), ("P2", 0, 3), ("P3", 0, 3)]),
}
PRACTICE_PRESETS = {"D1 — Priority with arrivals (practice)", "D2 — Priority with arrivals (practice)"}

_A, _B, _C, _E = list(PRESETS)[0], list(PRESETS)[1], list(PRESETS)[2], list(PRESETS)[5]

# (preset, algorithm, quantum) -> lecture values listed in P-number order
REFERENCE: Dict[tuple, dict] = {
    (_A, "FCFS", None): dict(order=["P1", "P2", "P3", "P4"], wt=[0, 6, 14, 21], tat=[6, 14, 21, 24], avg_wt=10.25, avg_tat=16.25),
    (_A, "SJF", None): dict(order=["P4", "P1", "P3", "P2"], wt=[3, 16, 9, 0], tat=[9, 24, 16, 3], avg_wt=7, avg_tat=13),
    (_B, "SRTF", None): dict(order=["P1", "P2", "P3", "P2", "P4", "P1"], wt=[9, 1, 0, 2], tat=[16, 5, 1, 6], avg_wt=3, avg_tat=7,
                             intervals=[("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5), ("P2", 5, 7), ("P4", 7, 11), ("P1", 11, 16)]),
    (_C, "PRIO_NP", None): dict(order=["P2", "P5", "P1", "P3", "P4"], wt=[6, 0, 16, 18, 1], tat=[16, 1, 18, 19, 6], avg_wt=8.2, avg_tat=12),
    (_C, "PRIO_P", None): dict(order=["P2", "P5", "P1", "P3", "P4"], wt=[6, 0, 16, 18, 1], tat=[16, 1, 18, 19, 6], avg_wt=8.2, avg_tat=12),
    (_E, "FCFS", None): dict(order=["P1", "P2", "P3"], wt=[0, 24, 27], tat=[24, 27, 30], avg_wt=17, avg_tat=27),
    (_E, "RR", 4): dict(order=None, wt=[6, 4, 7], tat=[30, 7, 10], avg_wt=17 / 3, avg_tat=47 / 3,
                        prefix=[("P1", 0, 4), ("P2", 4, 7), ("P3", 7, 10)]),
    (_E, "RR", 2): dict(order=None, wt=[6, 6, 7], tat=[30, 9, 10], avg_wt=19 / 3, avg_tat=49 / 3,
                        prefix=[("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 6), ("P1", 6, 8), ("P2", 8, 9), ("P3", 9, 10)]),
}


def get_reference(preset: Optional[str], algo: str, quantum: Optional[int]) -> Optional[dict]:
    return REFERENCE.get((preset, algo, quantum if algo == "RR" else None))


def review_against_reference(ref: dict, result: ScheduleResult) -> Dict[str, bool]:
    """Compare a calculated result with lecture values. Returns named checks -> pass/fail."""
    checks = {
        "Waiting times": [r["WT"] for r in result.rows] == ref["wt"],
        "Turnaround times": [r["TAT"] for r in result.rows] == ref["tat"],
        "Average WT": abs(result.avg_wt - ref["avg_wt"]) < 1e-9,
        "Average TAT": abs(result.avg_tat - ref["avg_tat"]) < 1e-9,
    }
    segs = [(s.pid, s.start, s.end) for s in result.segments if s.pid != IDLE]
    if ref.get("order"):
        checks["Gantt order"] = [s[0] for s in segs] == ref["order"]
    if ref.get("intervals"):
        checks["Gantt intervals"] = segs == ref["intervals"]
    if ref.get("prefix"):
        checks["Gantt start"] = segs[:len(ref["prefix"])] == ref["prefix"]
    return checks
