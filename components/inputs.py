"""Input area: sample selector, process editor, CSV import and algorithm controls."""
from typing import List, Optional, Tuple

import pandas as pd
import streamlit as st

from scheduler import ALGORITHMS, PRIORITY_ALGOS, Process
from scheduler.presets import PRESETS
from scheduler.validation import (CSV_TEMPLATE, dataframe_to_processes, has_all_priorities,
                                  processes_to_dataframe, read_csv_text)

from .compat import stretch
from .styles import field_label

CUSTOM = "Custom (manual entry)"


def init_state() -> None:
    if "df" not in st.session_state:
        first = list(PRESETS)[0]
        st.session_state.df = processes_to_dataframe(PRESETS[first])
        st.session_state.loaded_preset = first   # preset last loaded into the table (None = custom/CSV)
        st.session_state.active_preset = first   # loaded preset, only while the table is unedited
        st.session_state.editor_ver = 0
        st.session_state.single = None
        st.session_state.compare = None


def _load_preset() -> None:
    name = st.session_state.preset_pick
    if name != CUSTOM:
        st.session_state.df = processes_to_dataframe(PRESETS[name])
        st.session_state.loaded_preset = name
        st.session_state.editor_ver += 1


def sample_selector() -> None:
    field_label("Lecture examples", "أمثلة المحاضرات")
    names = [CUSTOM] + list(PRESETS)
    current = st.session_state.loaded_preset if st.session_state.loaded_preset in PRESETS else CUSTOM
    st.selectbox("Lecture examples", names, index=names.index(current), key="preset_pick",
                 on_change=_load_preset, label_visibility="collapsed")


def process_editor() -> Tuple[List[Process], List[str]]:
    field_label("Processes (add, edit or delete rows)", "العمليات")
    edited = st.data_editor(
        st.session_state.df, num_rows="dynamic", **stretch(st.data_editor), hide_index=True,
        key=f"editor_{st.session_state.editor_ver}",
        column_config={
            "Process ID": st.column_config.TextColumn("Process ID", required=True),
            "AT": st.column_config.NumberColumn("Arrival (AT)", min_value=0, step=1, format="%d", required=True),
            "BT": st.column_config.NumberColumn("Burst (BT)", min_value=1, step=1, format="%d", required=True),
            "Priority": st.column_config.NumberColumn("Priority", step=1, format="%d",
                                                      help="Smaller number = higher priority. Optional unless a Priority algorithm is selected."),
        })
    st.caption("Priority: **smaller number = higher priority**. Leave it empty unless you run a Priority algorithm. "
               "All times are integer time units.")
    procs, errors = dataframe_to_processes(edited)
    loaded = st.session_state.loaded_preset
    unedited = loaded in PRESETS and _same(procs, PRESETS[loaded])
    st.session_state.active_preset = loaded if unedited else None
    if loaded in PRESETS and not unedited:
        st.caption("Table edited: it no longer matches the lecture example, so the lecture reference review is off.")
    return procs, errors


def _same(a: List[Process], b: List[Process]) -> bool:
    key = lambda ps: [(p.pid, p.at, p.bt, p.priority) for p in ps]
    return key(a) == key(b)


def csv_import() -> None:
    with st.expander("Import / export CSV"):
        st.caption("Columns: Process ID, AT, BT, Priority (optional).")
        st.download_button("Download CSV template", CSV_TEMPLATE, "processes_template.csv", "text/csv")
        up = st.file_uploader("CSV file", type="csv", label_visibility="collapsed")
        if up is not None:
            df, errors = read_csv_text(up.getvalue().decode("utf-8-sig", errors="replace"))
            for e in errors:
                st.error(e)
            if df is not None:
                st.success(f"Read {len(df)} processes.")
                if st.button("Replace table with this CSV"):
                    st.session_state.df = df
                    st.session_state.loaded_preset = None
                    st.session_state.editor_ver += 1
                    st.rerun()


def algorithm_controls(procs: List[Process]) -> Tuple[str, int]:
    """Algorithm + quantum. Priority algorithms are listed but guarded until priorities exist."""
    ready = has_all_priorities(procs)
    field_label("Algorithm", "الخوارزمية")
    algo = st.selectbox("Algorithm", list(ALGORITHMS), format_func=lambda k: ALGORITHMS[k],
                        label_visibility="collapsed", key="algo")
    field_label("Time quantum (Round Robin)", "الكوانتم الزمني")
    quantum = st.number_input("Time quantum", min_value=1, value=4, step=1, key="quantum",
                              disabled=(algo != "RR"), label_visibility="collapsed")
    if algo == "SRTF":
        st.caption("SRTF is the **preemptive** version of SJF.")
    if algo in PRIORITY_ALGOS and not ready:
        st.info("Enter a Priority for every process to enable Priority scheduling "
                "(smaller number = higher priority).")
    elif not ready:
        st.caption("Priority algorithms need priorities; this sample has none, so they are skipped in comparisons.")
    return algo, int(quantum)
