"""Input validation and DataFrame/CSV conversion helpers."""
from __future__ import annotations

import io
from typing import List, Optional, Tuple

import pandas as pd

from .models import PRIORITY_ALGOS, Process

COLUMNS = ["Process ID", "AT", "BT", "Priority"]
_ALIASES = {
    "process id": "Process ID", "process": "Process ID", "pid": "Process ID", "id": "Process ID",
    "at": "AT", "arrival": "AT", "arrival time": "AT",
    "bt": "BT", "burst": "BT", "burst time": "BT",
    "priority": "Priority", "prio": "Priority",
}


def validate_processes(procs: List[Process], algo: Optional[str] = None,
                       quantum: Optional[int] = None) -> List[str]:
    """Return human-readable errors. Priority is only required for Priority algorithms."""
    if not procs:
        return ["Add at least one process."]
    errors: List[str] = []
    seen = set()
    for p in procs:
        if not p.pid:
            errors.append("Every process needs a Process ID.")
        elif p.pid in seen:
            errors.append(f"Duplicate Process ID: {p.pid}.")
        seen.add(p.pid)
        if p.at < 0:
            errors.append(f"{p.pid or '?'}: Arrival Time must be 0 or greater.")
        if p.bt <= 0:
            errors.append(f"{p.pid or '?'}: Burst Time must be a positive integer.")
    if algo in PRIORITY_ALGOS:
        missing = [p.pid for p in procs if p.priority is None]
        if missing:
            errors.append("Priority scheduling needs a Priority for: " + ", ".join(missing) +
                          " (smaller number = higher priority).")
    if algo == "RR" and (quantum is None or int(quantum) < 1):
        errors.append("Round Robin needs a time quantum of at least 1.")
    return errors


def has_all_priorities(procs: List[Process]) -> bool:
    return bool(procs) and all(p.priority is not None for p in procs)


def processes_to_dataframe(procs: List[Process]) -> pd.DataFrame:
    return pd.DataFrame({
        "Process ID": [p.pid for p in procs],
        "AT": pd.array([p.at for p in procs], dtype="Int64"),
        "BT": pd.array([p.bt for p in procs], dtype="Int64"),
        "Priority": pd.array([p.priority for p in procs], dtype="Int64"),
    })


def _whole(value) -> Optional[int]:
    """Convert a cell to int if it is a whole number, else raise ValueError."""
    if pd.isna(value) or str(value).strip() == "":
        raise ValueError
    f = float(value)
    if f != int(f):
        raise ValueError
    return int(f)


def dataframe_to_processes(df: pd.DataFrame) -> Tuple[List[Process], List[str]]:
    """Convert the editor table into Process objects; report cell-level problems."""
    procs: List[Process] = []
    errors: List[str] = []
    for i, row in df.reset_index(drop=True).iterrows():
        raw = row.get("Process ID")
        pid = "" if pd.isna(raw) else str(raw).strip()
        try:
            at, bt = _whole(row.get("AT")), _whole(row.get("BT"))
        except (ValueError, TypeError):
            errors.append(f"Row {i + 1}: AT and BT must be whole numbers.")
            continue
        prio = None
        raw_p = row.get("Priority")
        if not pd.isna(raw_p) and str(raw_p).strip() != "":
            try:
                prio = _whole(raw_p)
            except (ValueError, TypeError):
                errors.append(f"Row {i + 1}: Priority must be a whole number (or left empty).")
                continue
        procs.append(Process(pid, at, bt, prio, i))
    return procs, errors


def read_csv_text(text: str) -> Tuple[Optional[pd.DataFrame], List[str]]:
    """Parse CSV text with columns Process ID/AT/BT/(Priority). Header names are case-insensitive."""
    try:
        raw = pd.read_csv(io.StringIO(text))
    except Exception as exc:  # malformed CSV
        return None, [f"Could not read the CSV file: {exc}"]
    raw.columns = [_ALIASES.get(str(c).strip().lower(), str(c)) for c in raw.columns]
    missing = [c for c in ("Process ID", "AT", "BT") if c not in raw.columns]
    if missing:
        return None, [f"CSV is missing column(s): {', '.join(missing)}. "
                      "Expected headers: Process ID, AT, BT, Priority (optional)."]
    if "Priority" not in raw.columns:
        raw["Priority"] = pd.NA
    df = raw[COLUMNS].copy()
    procs, errors = dataframe_to_processes(df)
    if errors:
        return None, errors
    return processes_to_dataframe(procs), []


CSV_TEMPLATE = "Process ID,AT,BT,Priority\nP1,0,5,3\nP2,2,6,1\nP3,5,4,2\n"
