"""Process Scheduling Simulator — scheduling engine (independent of the UI)."""
from __future__ import annotations

from typing import List, Optional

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


__all__ = ["simulate", "ALGORITHMS", "SHORT_NAMES", "PRIORITY_ALGOS", "IDLE",
           "Process", "Segment", "ScheduleResult"]
