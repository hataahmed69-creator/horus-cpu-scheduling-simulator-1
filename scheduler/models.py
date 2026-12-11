"""Plain data models and constants shared by the scheduling package (no UI code)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

IDLE = "Idle"

ALGORITHMS: Dict[str, str] = {
    "FCFS": "FCFS — First Come, First Served",
    "SJF": "SJF/SJN — Non-preemptive",
    "SRTF": "SRTF — Preemptive SJF",
    "PRIO_NP": "Priority — Non-preemptive",
    "PRIO_P": "Priority — Preemptive",
    "RR": "Round Robin",
}
SHORT_NAMES: Dict[str, str] = {
    "FCFS": "FCFS", "SJF": "SJF/SJN", "SRTF": "SRTF",
    "PRIO_NP": "Priority (NP)", "PRIO_P": "Priority (P)", "RR": "Round Robin",
}
PRIORITY_ALGOS = frozenset({"PRIO_NP", "PRIO_P"})


@dataclass
class Process:
    pid: str
    at: int                      # arrival time (>= 0)
    bt: int                      # burst time (> 0)
    priority: Optional[int] = None   # smaller number = higher priority
    order: int = 0               # original input position (stable tie-break)


@dataclass
class Segment:
    """One contiguous interval on the CPU timeline."""
    pid: str                     # process id, or "Idle"
    start: int
    end: int
    slice_no: int = 1            # Round Robin: n-th slice of this process
    note: str = ""               # "Completed" / "Preempted" / "Quantum expired" / "CPU idle"

    @property
    def duration(self) -> int:
        return self.end - self.start


@dataclass
class ScheduleResult:
    algo: str
    quantum: Optional[int]
    segments: List[Segment]
    rows: List[dict]             # per-process: Process, AT, BT, Priority, CT, TAT, WT, Response
    avg_wt: float
    avg_tat: float
    avg_response: float
    total_time: int              # time 0 -> last completion (idle included)
    busy_time: int
    utilization: float           # percent
    throughput: float            # processes per time unit
    context_switches: int        # changes between different processes (cost assumed 0)
    preemptions: int             # segments that ended before the process finished

    @property
    def label(self) -> str:
        name = SHORT_NAMES[self.algo]
        return f"{name} (q={self.quantum})" if self.algo == "RR" else name
