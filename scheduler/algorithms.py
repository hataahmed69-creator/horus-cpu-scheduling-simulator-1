"""Scheduling algorithms. Each builds a chronological list of Segment objects.

Time is discrete (integer units) and context-switch cost is zero.
Priority convention: a SMALLER number means HIGHER priority.
"""
from __future__ import annotations

from typing import Callable, Dict, List, Optional

from .models import IDLE, Process, Segment


def _merge(segments: List[Segment]) -> List[Segment]:
    """Join back-to-back segments of the same process (used for non-RR algorithms)."""
    merged: List[Segment] = []
    for s in segments:
        if merged and merged[-1].pid == s.pid and merged[-1].end == s.start:
            merged[-1].end = s.end
        else:
            merged.append(Segment(s.pid, s.start, s.end))
    return merged


def _non_preemptive(procs: List[Process], key: Callable[[Process], tuple]) -> List[Segment]:
    """Generic non-preemptive scheduler: pick min(key) among arrived processes, run to completion."""
    pending = list(procs)
    t = 0
    segments: List[Segment] = []
    while pending:
        ready = [p for p in pending if p.at <= t]
        if not ready:                                   # CPU idle until the next arrival
            nxt = min(p.at for p in pending)
            segments.append(Segment(IDLE, t, nxt))
            t = nxt
            continue
        p = min(ready, key=key)
        segments.append(Segment(p.pid, t, t + p.bt))
        t += p.bt
        pending.remove(p)
    return _merge(segments)


def fcfs(procs: List[Process]) -> List[Segment]:
    return _non_preemptive(procs, lambda p: (p.at, p.order))


def sjf(procs: List[Process]) -> List[Segment]:
    """Non-preemptive SJF/SJN. Equal bursts -> FCFS (arrival, then input order)."""
    return _non_preemptive(procs, lambda p: (p.bt, p.at, p.order))


def priority_non_preemptive(procs: List[Process]) -> List[Segment]:
    return _non_preemptive(procs, lambda p: (p.priority, p.at, p.order))


def _preemptive(procs: List[Process], metric: str) -> List[Segment]:
    """Unit-step preemptive scheduler for SRTF ('remaining') and preemptive Priority ('priority').

    The running process is replaced ONLY when a waiting process is strictly better;
    on a tie the current process keeps the CPU.
    """
    remaining = {p.pid: p.bt for p in procs}
    value = (lambda p: remaining[p.pid]) if metric == "remaining" else (lambda p: p.priority)
    key = lambda p: (value(p), p.at, p.order)
    t = 0
    running: Optional[Process] = None
    finished = 0
    segments: List[Segment] = []
    while finished < len(procs):
        ready = [p for p in procs if p.at <= t and remaining[p.pid] > 0]
        if not ready:
            nxt = min(p.at for p in procs if remaining[p.pid] > 0)
            segments.append(Segment(IDLE, t, nxt))
            t, running = nxt, None
            continue
        best = min(ready, key=key)
        if running is None or remaining[running.pid] == 0:
            running = best
        elif value(best) < value(running):              # strictly better -> preempt
            running = best
        segments.append(Segment(running.pid, t, t + 1))
        remaining[running.pid] -= 1
        t += 1
        if remaining[running.pid] == 0:
            finished += 1
    return _merge(segments)


def srtf(procs: List[Process]) -> List[Segment]:
    return _preemptive(procs, "remaining")


def priority_preemptive(procs: List[Process]) -> List[Segment]:
    return _preemptive(procs, "priority")


def round_robin(procs: List[Process], quantum: int) -> List[Segment]:
    """Round Robin. Arrivals up to the end of a slice join the queue BEFORE the preempted process
    is put back at the tail. Slice boundaries are preserved (never merged)."""
    arrivals = sorted(procs, key=lambda p: (p.at, p.order))
    remaining = {p.pid: p.bt for p in procs}
    slices = {p.pid: 0 for p in procs}
    queue: List[Process] = []
    nxt, t, finished = 0, 0, 0
    segments: List[Segment] = []

    def admit(upto: int) -> None:
        nonlocal nxt
        while nxt < len(arrivals) and arrivals[nxt].at <= upto:
            queue.append(arrivals[nxt])
            nxt += 1

    admit(t)
    while finished < len(procs):
        if not queue:                                    # idle until the next arrival
            target = arrivals[nxt].at
            segments.append(Segment(IDLE, t, target))
            t = target
            admit(t)
            continue
        p = queue.pop(0)
        run = min(quantum, remaining[p.pid])
        slices[p.pid] += 1
        segments.append(Segment(p.pid, t, t + run, slice_no=slices[p.pid]))
        t += run
        remaining[p.pid] -= run
        admit(t)
        if remaining[p.pid] > 0:
            queue.append(p)
        else:
            finished += 1
    return segments


def build_schedule(procs: List[Process], algo: str, quantum: Optional[int] = None) -> List[Segment]:
    """Dispatch to the requested algorithm."""
    table: Dict[str, Callable[[], List[Segment]]] = {
        "FCFS": lambda: fcfs(procs),
        "SJF": lambda: sjf(procs),
        "SRTF": lambda: srtf(procs),
        "PRIO_NP": lambda: priority_non_preemptive(procs),
        "PRIO_P": lambda: priority_preemptive(procs),
        "RR": lambda: round_robin(procs, int(quantum or 0)),
    }
    if algo not in table:
        raise ValueError(f"Unknown algorithm: {algo}")
    return table[algo]()
