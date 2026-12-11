"""Algorithm Guide tab: concise explanations, formulas and lecture reference values."""
import pandas as pd
import streamlit as st

from scheduler.presets import PRESETS, REFERENCE

from .styles import section


def render_guide() -> None:
    section("Algorithm guide", "دليل الخوارزميات")
    rows = [
        ("FCFS", "No", "Arrival time, then input order", "Convoy effect: short jobs wait behind a long one."),
        ("SJF / SJN", "No", "Smallest burst among arrived processes; ties → FCFS", "Long jobs may wait; needs burst times."),
        ("SRTF", "Yes", "Smallest remaining time; preempts only if strictly shorter", "Preemptive form of SJF; more switches."),
        ("Priority (NP)", "No", "Smallest priority number among arrived processes", "Starvation of low-priority jobs."),
        ("Priority (P)", "Yes", "Preempts only for a strictly smaller priority number", "Starvation; aging is a remedy."),
        ("Round Robin", "Yes (quantum)", "Each ready process runs up to one quantum", "Small quantum → many context switches."),
    ]
    st.dataframe(pd.DataFrame(rows, columns=["Algorithm", "Preemptive", "Selection rule", "Note"]),
                 use_container_width=True, hide_index=True)
    st.info("**SRTF is the preemptive version of SJF.** Non-preemptive SJF/SJN lets a running process finish; "
            "SRTF switches as soon as a newly arrived process has a strictly shorter remaining time.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Formulas")
        st.markdown("- **Turnaround time** TAT = CT − AT\n- **Waiting time** WT = TAT − BT\n"
                    "- **Response time** = first CPU start − AT\n"
                    "- **CPU utilization** = busy time ÷ elapsed time × 100\n"
                    "- **Throughput** = completed processes ÷ elapsed time\n"
                    "- Elapsed time runs from 0 to the last completion, including idle intervals.")
        st.markdown("#### Conventions")
        st.markdown("- Priority: **smaller number = higher priority**.\n"
                    "- Ties: arrival order, then input order.\n"
                    "- Round Robin: arrivals during a slice join the queue before the preempted process.\n"
                    "- Context-switch cost is 0 by default so lecture results match.")
    with c2:
        st.markdown("#### Why it matters")
        st.info("**Starvation and aging.** In Priority scheduling a steady stream of high-priority processes can "
                "starve a low-priority one. Aging gradually improves a waiting process's priority so it eventually runs. "
                "This simulator explains aging only; it does not change the results.")
        st.markdown("- **Convoy effect (FCFS):** short processes wait behind one long process (see example E).\n"
                    "- **Round Robin quantum:** smaller quanta mean more context switches; real switch overhead can "
                    "increase completion time.")

    with st.expander("Lecture reference values (for review)"):
        for (name, algo, q), ref in REFERENCE.items():
            label = f"{name} · {algo}" + (f" (q={q})" if q else "")
            st.markdown(f"**{label}** — WT {ref['wt']} · TAT {ref['tat']} · "
                        f"avg WT {ref['avg_wt']:.2f} · avg TAT {ref['avg_tat']:.2f}")
        st.caption("Examples D1 and D2 are practice exercises without published answers. "
                   "The lecture prints 5.66 for Round Robin q=4 average WT; the exact value 17/3 rounds to 5.67.")
