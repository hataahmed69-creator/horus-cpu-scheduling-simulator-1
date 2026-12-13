"""Metric calculation (CT, TAT, WT, Response, utilization, throughput) and comparison tables."""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List

import pandas as pd

from .models import IDLE, Process, ScheduleResult, Segment


def annotate_segments(segments: List[Segment], completion: Dict[str, int], algo: str) -> None:
    """Describe why each segment ended (used by the execution log)."""
    for s in segments:
        if s.pid == IDLE:
            s.note = "CPU idle"
        elif s.end == completion[s.pid]:
            s.note = "Completed"
        else:
            s.note = "Quantum expired" if algo == "RR" else "Preempted"


def verify_schedule(procs: List[Process], segments: List[Segment]) -> None:
    """Internal consistency check: the timeline is the single source of truth for Gantt and numbers.

    Raises ValueError if segments overlap, leave gaps, start a process before it arrives,
    or do not give every process exactly its burst time.
    """
    if not segments or segments[0].start != 0:
        raise ValueError("Internal error: the timeline must start at time 0.")
    for a, b in zip(segments, segments[1:]):
        if a.end != b.start:
            raise ValueError("Internal error: gap or overlap in the timeline.")
    arrival = {p.pid: p.at for p in procs}
    executed = {p.pid: 0 for p in procs}
    for s in segments:
        if s.end <= s.start:
            raise ValueError("Internal error: empty segment.")
        if s.pid == IDLE:
            continue
        if s.start < arrival[s.pid]:
            raise ValueError(f"Internal error: {s.pid} ran before it arrived.")
        executed[s.pid] += s.duration
    for p in procs:
        if executed[p.pid] != p.bt:
            raise ValueError(f"Internal error: {p.pid} ran {executed[p.pid]} units instead of {p.bt}.")


def compute_metrics(procs: List[Process], segments: List[Segment], algo: str,
                    quantum=None) -> ScheduleResult:
    verify_schedule(procs, segments)
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}
    for s in segments:
        if s.pid == IDLE:
            continue
        first_start.setdefault(s.pid, s.start)
        completion[s.pid] = s.end            # CT = end of the last piece the process executed
    annotate_segments(segments, completion, algo)

    rows = []
    for p in procs:
        ct = completion[p.pid]
        tat = ct - p.at                  # TAT = CT - AT
        wt = tat - p.bt                  # WT  = TAT - BT
        rows.append({"Process": p.pid, "AT": p.at, "BT": p.bt, "Priority": p.priority,
                     "CT": ct, "TAT": tat, "WT": wt, "Response": first_start[p.pid] - p.at})
    n = len(rows)
    total = max(completion.values())     # time 0 -> last completion, idle included
    busy_segs = [s for s in segments if s.pid != IDLE]
    busy = sum(s.duration for s in busy_segs)   # busy time comes from the same timeline
    exact = lambda key: Fraction(sum(r[key] for r in rows), n)
    switches = sum(1 for a, b in zip(busy_segs, busy_segs[1:]) if a.pid != b.pid)
    return ScheduleResult(
        algo=algo, quantum=quantum if algo == "RR" else None, segments=segments, rows=rows,
        avg_wt=float(exact("WT")), avg_tat=float(exact("TAT")), avg_response=float(exact("Response")),
        total_time=total, busy_time=busy,
        utilization=busy / total * 100, throughput=n / total,
        context_switches=switches,
        preemptions=sum(1 for s in busy_segs if s.note != "Completed"),
        avg_wt_exact=exact("WT"), avg_tat_exact=exact("TAT"), avg_response_exact=exact("Response"),
    )


def results_table(result: ScheduleResult) -> pd.DataFrame:
    return pd.DataFrame(result.rows).rename(columns={"Process": "Process ID"})


def execution_log(result: ScheduleResult) -> pd.DataFrame:
    return pd.DataFrame([{"#": i + 1, "Process": s.pid, "Start": s.start, "End": s.end,
                          "Duration": s.duration, "Event at end": s.note}
                         for i, s in enumerate(result.segments)])


def comparison_table(results: Dict[str, ScheduleResult]) -> pd.DataFrame:
    return pd.DataFrame([{
        "Algorithm": r.label, "Avg WT": r.avg_wt, "Avg TAT": r.avg_tat,
        "Avg Response": r.avg_response, "CPU Utilization %": r.utilization,
        "Throughput (proc/unit)": r.throughput, "Context switches": r.context_switches,
        "Preemptions": r.preemptions} for r in results.values()])


def per_process_table(results: Dict[str, ScheduleResult], metric: str) -> pd.DataFrame:
    return pd.DataFrame([{"Algorithm": r.label, "Process": row["Process"], metric: row[metric]}
                         for r in results.values() for row in r.rows])


def average_chart_data(results: Dict[str, ScheduleResult], metric: str) -> List[dict]:
    """Bar-chart points ('WT' or 'TAT') taken straight from the simulation results.

    Nothing is recomputed here: avg_wt / avg_tat are the exact sums of the per-process rows
    divided by the number of processes (see compute_metrics), the same numbers shown in the tables.
    """
    if metric not in ("WT", "TAT"):
        raise ValueError("metric must be 'WT' or 'TAT'")
    out = []
    for r in results.values():
        exact = r.avg_wt_exact if metric == "WT" else r.avg_tat_exact
        out.append({"algo": r.algo, "label": r.label, "value": float(exact),
                    "exact": str(exact), "quantum": r.quantum})
    return out
