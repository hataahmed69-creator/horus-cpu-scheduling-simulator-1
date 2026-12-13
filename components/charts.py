"""Plotly figures. The time axis is always chronological, left to right."""
from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from scheduler import IDLE, ScheduleResult
from scheduler.metrics import average_chart_data, comparison_table, per_process_table

from .theme import ACCENT, ALGO_COLORS, FONT_STACK, GOOD, IDLE_COLOR, LINE, MUTED, PROCESS_COLORS, TEXT, WARN

NAVY, GOLD, INK = TEXT, ACCENT, TEXT   # dark theme: legacy names kept for the older figures below


def _base_layout(fig: go.Figure, height: int, title: str = "") -> go.Figure:
    fig.update_layout(
        height=height, title=dict(text=title, x=0, font=dict(size=15, color=NAVY)),
        font=dict(family=FONT_STACK, size=13, color=INK), plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=48 if title else 16, b=10),
        legend=dict(orientation="h", y=-0.25, x=0))
    fig.update_xaxes(gridcolor=LINE, zeroline=False, linecolor=LINE)
    fig.update_yaxes(gridcolor=LINE, zeroline=False, linecolor=LINE)
    return fig


def process_colors(results: Dict[str, ScheduleResult]) -> Dict[str, str]:
    first = next(iter(results.values()))
    colors = {r["Process"]: PROCESS_COLORS[i % len(PROCESS_COLORS)] for i, r in enumerate(first.rows)}
    colors[IDLE] = IDLE_COLOR
    return colors


def gantt_figure(lanes: Dict[str, ScheduleResult], title: str = "Gantt chart") -> go.Figure:
    """One lane per result. Preemptions and Round Robin slices stay as separate blocks."""
    colors = process_colors(lanes)
    fig = go.Figure()
    for lane, res in lanes.items():
        for s in res.segments:
            idle = s.pid == IDLE
            extra = f"<br>Slice #{s.slice_no}" if res.algo == "RR" and not idle else ""
            fig.add_trace(go.Bar(
                x=[s.duration], base=[s.start], y=[lane], orientation="h", showlegend=False,
                marker=dict(color=colors[s.pid], line=dict(color="white", width=2),
                            pattern=dict(shape="/" if idle else "")),
                text="Idle" if idle else s.pid, textposition="inside", insidetextanchor="middle",
                textfont=dict(color=INK if idle else "white", size=12),
                hovertemplate=(f"<b>{s.pid}</b><br>{s.start} → {s.end} "
                               f"(duration {s.duration}){extra}<br>{s.note}<extra></extra>")))
    seen = {s.pid for r in lanes.values() for s in r.segments}
    for pid, color in colors.items():
        if pid in seen:
            fig.add_trace(go.Bar(x=[None], y=[None], name=pid, marker_color=color))
    horizon = max(r.total_time for r in lanes.values())
    fig.update_layout(barmode="overlay")
    single = len(lanes) == 1
    ticks = sorted({s.start for s in next(iter(lanes.values())).segments} | {horizon}) if single else None
    fig.update_xaxes(title="Time (units)", range=[0, horizon], autorange=False,
                     **(dict(tickmode="array", tickvals=ticks) if single else dict(dtick=1 if horizon <= 40 else None)))
    fig.update_yaxes(autorange="reversed", showgrid=False, title="")
    return _base_layout(fig, 150 + 52 * len(lanes), title)


METRIC_TITLES = {"WT": "متوسط زمن الانتظار (Average WT)", "TAT": "متوسط زمن الدوران (Average TAT)"}
METRIC_COLORS = {"WT": ACCENT, "TAT": WARN}


def average_bar_chart(results: Dict[str, ScheduleResult], metric: str) -> go.Figure:
    """One bar per algorithm for 'WT' or 'TAT'. Values come from average_chart_data (the simulation results).

    The lowest bar is drawn in green. The Round Robin label carries its quantum, e.g. 'Round Robin (q=4)'.
    """
    data = average_chart_data(results, metric)
    labels = [d["label"] for d in data]
    values = [d["value"] for d in data]
    lowest = min(values)
    colors = [GOOD if abs(v - lowest) < 1e-9 else METRIC_COLORS[metric] for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values, marker=dict(color=colors), text=[f"{v:.2f}" for v in values],
        textposition="outside", cliponaxis=False, textfont=dict(size=13, color=TEXT),
        customdata=[[d["exact"]] for d in data],
        hovertemplate=f"<b>%{{x}}</b><br>{metric} = %{{y:.2f}} (%{{customdata[0]}})<extra></extra>"))
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=36, b=10), bargap=0.35, showlegend=False,
                      font=dict(family=FONT_STACK, size=12, color=TEXT), plot_bgcolor="rgba(0,0,0,0)",
                      paper_bgcolor="rgba(0,0,0,0)",
                      title=dict(text=f"{metric} · وحدات زمنية (time units)", x=0.5, xanchor="center",
                                 font=dict(size=13, color=MUTED)))
    fig.update_xaxes(title="الخوارزمية (Algorithm)", categoryorder="array", categoryarray=labels, automargin=True,
                     gridcolor=LINE, linecolor=LINE)
    fig.update_yaxes(title="وحدات زمنية (time units)", rangemode="tozero", gridcolor=LINE, zeroline=False,
                     automargin=True)
    return fig


def average_chart(results: Dict[str, ScheduleResult]) -> go.Figure:
    df = comparison_table(results).melt(id_vars="Algorithm", value_vars=["Avg WT", "Avg TAT"],
                                        var_name="Metric", value_name="Time units")
    fig = px.bar(df, x="Algorithm", y="Time units", color="Metric", barmode="group", text_auto=".2f",
                 color_discrete_map={"Avg WT": NAVY, "Avg TAT": GOLD})
    fig.update_traces(textposition="outside", cliponaxis=False)
    return _base_layout(fig, 380, "Average waiting time (WT) and turnaround time (TAT)")


def per_process_chart(results: Dict[str, ScheduleResult], metric: str) -> go.Figure:
    df = per_process_table(results, metric)
    order = [r.label for r in results.values()]
    fig = px.bar(df, x="Process", y=metric, color="Algorithm", barmode="group",
                 category_orders={"Algorithm": order}, color_discrete_sequence=ALGO_COLORS)
    fig.update_yaxes(title=f"{metric} (time units)")
    return _base_layout(fig, 360, f"Per-process {'waiting' if metric == 'WT' else 'turnaround'} time ({metric})")


def single_wt_tat_chart(result: ScheduleResult) -> go.Figure:
    rows = [{"Process": r["Process"], "Metric": m, "Time units": r[m]} for r in result.rows for m in ("WT", "TAT")]

    fig = px.bar(pd.DataFrame(rows), x="Process", y="Time units", color="Metric", barmode="group",
                 color_discrete_map={"WT": NAVY, "TAT": GOLD})
    return _base_layout(fig, 320, f"{result.label}: WT and TAT per process")
