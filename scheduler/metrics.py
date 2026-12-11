"""Metric calculation (CT, TAT, WT, Response, utilization, throughput) and comparison tables."""
from __future__ import annotations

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


def compute_metrics(procs: List[Process], segments: List[Segment], algo: str,
                    quantum=None) -> ScheduleResult:
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}
    for s in segments:
        if s.pid == IDLE:
            continue
        first_start.setdefault(s.pid, s.start)
        completion[s.pid] = s.end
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
    busy = sum(p.bt for p in procs)
    busy_segs = [s for s in segments if s.pid != IDLE]
    switches = sum(1 for a, b in zip(busy_segs, busy_segs[1:]) if a.pid != b.pid)
    return ScheduleResult(
        algo=algo, quantum=quantum if algo == "RR" else None, segments=segments, rows=rows,
        avg_wt=sum(r["WT"] for r in rows) / n, avg_tat=sum(r["TAT"] for r in rows) / n,
        avg_response=sum(r["Response"] for r in rows) / n,
        total_time=total, busy_time=busy,
        utilization=busy / total * 100, throughput=n / total,
        context_switches=switches,
        preemptions=sum(1 for s in busy_segs if s.note != "Completed"),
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
