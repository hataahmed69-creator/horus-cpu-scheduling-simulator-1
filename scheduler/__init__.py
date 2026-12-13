"""Process Scheduling Simulator — scheduling engine (independent of the UI)."""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .algorithms import build_schedule
from .metrics import compute_metrics
from .models import (ALGORITHMS, IDLE, PRIORITY_ALGOS, SHORT_NAMES, Process, ScheduleResult, Segment)
from .validation import validate_processes


def simulate(procs: List[Process], algo: str, quantum: Optional[int] = None) -> ScheduleResult:
    """Validate, schedule and compute metrics. Raises ValueError with all validation messages."""
    procs = [Process(p.pid, p.at, p.bt, p.priority, i) for i, p in enumerate(procs)]
    errors = validate_processes(procs, algo, quantum)
    if errors:
        raise ValueError(" ".join(errors))
    return compute_metrics(procs, build_schedule(procs, algo, quantum), algo, quantum)


def compare_all(procs: List[Process], quantum: Optional[int]) -> Tuple[Dict[str, ScheduleResult], Dict[str, str]]:
    """Run every algorithm that the supplied fields allow on the SAME processes.

    Returns (results by algorithm key, skipped algorithm names with the reason). Priority algorithms are
    skipped (never given invented priorities) when a process has no priority. Raises ValueError when the
    processes or the Round Robin quantum are invalid.
    """
    errors = validate_processes(procs, "RR", quantum)
    if errors:
        raise ValueError(" ".join(errors))
    has_priorities = all(p.priority is not None for p in procs)
    results: Dict[str, ScheduleResult] = {}
    skipped: Dict[str, str] = {}
    for key, name in ALGORITHMS.items():
        if key in PRIORITY_ALGOS and not has_priorities:
            skipped[name] = "الأولويات غير مكتملة"
            continue
        results[key] = simulate(procs, key, quantum)
    return results, skipped


__all__ = ["simulate", "compare_all", "ALGORITHMS", "SHORT_NAMES", "PRIORITY_ALGOS", "IDLE",
           "Process", "Segment", "ScheduleResult"]
