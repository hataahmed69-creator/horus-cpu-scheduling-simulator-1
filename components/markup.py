"""Pure HTML builders (no Streamlit import). All user-supplied text is escaped."""
from html import escape as esc
from typing import Dict, List, Optional, Sequence, Tuple

from scheduler import IDLE, ScheduleResult

from .i18n import NOTE_AR
from .theme import IDLE_COLOR, PROCESS_COLORS


def ltr(text) -> str:
    return f'<span class="ltr">{esc(str(text))}</span>'


def process_colors(rows: Sequence[dict]) -> Dict[str, str]:
    colors = {r["Process"]: PROCESS_COLORS[i % len(PROCESS_COLORS)] for i, r in enumerate(rows)}
    colors[IDLE] = IDLE_COLOR
    return colors


def header_html(logo_data_uri: Optional[str]) -> str:
    if logo_data_uri:
        logo = f'<img class="nx-logo" src="{logo_data_uri}" alt="شعار جامعة حورس – مصر">'
    else:  # clearly marked slot for the official file; nothing is drawn in its place
        logo = ('<div class="nx-logo-slot" role="img" aria-label="مكان شعار الجامعة">'
                'ضع الشعار الرسمي في<br><span class="ltr">assets/horus_university_logo.png</span></div>')
    return (f'<header class="nx-header">{logo}<div class="nx-brand"><h1>محاكي جدولة المعالج</h1>'
            f'<div class="sub">{ltr("Process Scheduling Simulator")} · جامعة حورس – مصر</div></div>'
            f'<span class="nx-badge">مشروع نظم التشغيل · {ltr("Project 2")}</span></header>')


def section_head(eyebrow: str, title: str, sub: str = "") -> str:
    p = f"<p>{sub}</p>" if sub else ""
    return f'<div class="nx-head"><div class="nx-eyebrow">{eyebrow}</div><h2>{title}</h2>{p}</div>'


def field(label: str) -> str:
    return f'<div class="nx-field">{label}</div>'


def hint(text: str) -> str:
    return f'<p class="nx-hint">{text}</p>'


def errors_html(messages: List[str]) -> str:
    return "".join(f'<div class="nx-err" role="alert"><span>{esc(m)}</span></div>' for m in messages)


def note(kind: str, text: str) -> str:
    return f'<div class="nx-note {kind}" role="status">{text}</div>'


def empty_state(title: str = "لا توجد نتائج بعد",
                text: str = "أدخل العمليات أو اختر مثالاً من المحاضرات، ثم شغّل المحاكاة لعرض متوسط الانتظار والدوران ومخطط جانت.",
                steps: Sequence[str] = ("اختر مثالاً أو أدخل العمليات", "اختر الخوارزمية", "اضغط «تشغيل المحاكاة»")) -> str:
    items = "".join(f"<li><b>{i + 1}</b>{esc(t)}</li>" for i, t in enumerate(steps))
    return f'<div class="nx-empty"><h3>{esc(title)}</h3><p>{esc(text)}</p><ol class="nx-steps">{items}</ol></div>'


def invalid_state(count: int) -> str:
    return note("bad", f"لا يمكن تشغيل المحاكاة بعد: يوجد {count} من الأخطاء في المدخلات. صحّحها أعلاه ثم أعد المحاولة.")


def stats_html(r: ScheduleResult, n_processes: int) -> str:
    def big(lab_ar: str, abbr: str, value: float) -> str:
        return (f'<div class="nx-stat"><div class="lab">{lab_ar} · {ltr(abbr)}</div>'
                f'<div class="num ltr">{value:.2f}</div><div class="unit">وحدة زمنية</div></div>')
    meta = [("استغلال المعالج", f"{r.utilization:.1f}%"), ("الإنتاجية", f"{r.throughput:.3f}"),
            ("متوسط الاستجابة", f"{r.avg_response:.2f}"), ("زمن التنفيذ الكلي", str(r.total_time)),
            ("تبديلات السياق", str(r.context_switches)), ("عدد العمليات", str(n_processes))]
    items = "".join(f'<li><span class="k">{k}</span><span class="v ltr">{esc(v)}</span></li>' for k, v in meta)
    return (f'<div class="nx-stats">{big("متوسط زمن الانتظار", "Avg WT", r.avg_wt)}'
            f'{big("متوسط زمن الدوران", "Avg TAT", r.avg_tat)}</div><ul class="nx-meta">{items}</ul>')


def _ticks(res: ScheduleResult, width_px: float, shared: bool = False) -> str:
    horizon = res.total_time
    if shared:  # several lanes: regular ticks that fit the width
        step = next(k for k in (1, 2, 5, 10, 20, 50, 100, 200, 500) if k / horizon * width_px >= 30)
        points = sorted(set(range(0, horizon + 1, step)) | {horizon})
    else:
        points = sorted({s.start for s in res.segments} | {horizon})
    keep, last_px = [], -999.0
    for t in points:                                   # drop labels that would overlap
        px = t / horizon * width_px
        if px - last_px >= 26 or t == horizon:
            if t == horizon and keep and px - last_px < 26:
                keep.pop()
            keep.append(t)
            last_px = px
    out = []
    for t in keep:
        cls = "g-tick last" if t == horizon and t != 0 else "g-tick"
        out.append(f'<span class="{cls}" style="left:{t / horizon * 100:.4f}%">{t}</span>')
    return "".join(out)


def gantt_html(lanes: List[Tuple[str, ScheduleResult]], unit_px: int = 30) -> str:
    """One lane per result on a shared time scale. The timeline is always left to right."""
    horizon = max(r.total_time for _, r in lanes)
    width = max(horizon * unit_px, 320)
    colors = process_colors(lanes[0][1].rows)
    rows = []
    for label, res in lanes:
        blocks = []
        for s in res.segments:
            idle = s.pid == IDLE
            name = "خامل" if idle else s.pid
            tip = f"{name} · {s.start} → {s.end} · المدة {s.duration} · {NOTE_AR.get(s.note, s.note)}"
            if res.algo == "RR" and not idle:
                tip += f" · الشريحة {s.slice_no}"
            blocks.append(f'<div class="g-blk{" idle" if idle else ""}" tabindex="0" role="img" '
                          f'aria-label="{esc(tip)}" data-tip="{esc(tip)}" '
                          f'style="flex:{s.duration} 1 0;background:{colors[s.pid]}">'
                          f'{"" if idle and s.duration < 2 else esc(name)}</div>')
        rows.append(f'<div class="g-lane"><div class="g-label">{esc(label)}</div>'
                    f'<div class="g-track" style="min-width:{width}px">{"".join(blocks)}</div></div>')
    axis = (f'<div class="g-lane"><div class="g-label"></div>'
            f'<div class="g-axis" style="min-width:{width}px">{_ticks(max((r for _, r in lanes), key=lambda r: r.total_time), width, len(lanes) > 1)}</div></div>')
    legend_ids = [r["Process"] for r in lanes[0][1].rows]
    has_idle = any(s.pid == IDLE for _, r in lanes for s in r.segments)
    chips = "".join(f'<span><i style="background:{colors[p]}"></i>{esc(p)}</span>' for p in legend_ids)
    if has_idle:
        chips += f'<span><i style="background:{IDLE_COLOR}"></i>Idle</span>'
    return (f'<div class="nx-gantt" role="group" aria-label="مخطط جانت"><div class="nx-gantt-scroll">'
            f'{"".join(rows)}{axis}</div><div class="nx-legend">{chips}</div></div>')


def _table(headers: List[str], body: List[List[str]], aria: str) -> str:
    th = "".join(f"<th scope=\"col\">{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(row) + "</tr>" for row in body)
    return (f'<div class="nx-tablewrap" role="region" aria-label="{aria}" tabindex="0">'
            f'<table class="nx-table"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')


def results_table_html(r: ScheduleResult) -> str:
    heads = ["Process", "AT", "BT", "Priority", "CT", "TAT", "WT", "Response"]
    body = []
    for row in r.rows:
        prio = "—" if row["Priority"] is None else row["Priority"]
        cells = [row["Process"], row["AT"], row["BT"], prio, row["CT"], row["TAT"], row["WT"], row["Response"]]
        body.append([f'<td class="{"em" if i in (5, 6) else ""}">{esc(str(c))}</td>' for i, c in enumerate(cells)])
    return _table(heads, body, "جدول نتائج العمليات")


def execution_log_html(r: ScheduleResult) -> str:
    body = [[f"<td>{i + 1}</td>", f"<td>{esc(s.pid)}</td>", f"<td>{s.start}</td>", f"<td>{s.end}</td>",
             f"<td>{s.duration}</td>", f"<td>{esc(NOTE_AR.get(s.note, s.note))}</td>"]
            for i, s in enumerate(r.segments)]
    return _table(["#", "Process", "Start", "End", "Duration", "الحدث"], body, "سجل التنفيذ")


def comparison_table_html(results: Dict[str, ScheduleResult]) -> str:
    best_wt = min(r.avg_wt for r in results.values())
    best_tat = min(r.avg_tat for r in results.values())
    heads = ["Algorithm", "Avg WT", "Avg TAT", "Avg Response", "CPU %", "Throughput", "Switches"]
    body = []
    for r in results.values():
        body.append([f"<td>{esc(r.label)}</td>",
                     f'<td class="{"best" if abs(r.avg_wt - best_wt) < 1e-9 else ""}">{r.avg_wt:.2f}</td>',
                     f'<td class="{"best" if abs(r.avg_tat - best_tat) < 1e-9 else ""}">{r.avg_tat:.2f}</td>',
                     f"<td>{r.avg_response:.2f}</td>", f"<td>{r.utilization:.1f}</td>",
                     f"<td>{r.throughput:.3f}</td>", f"<td>{r.context_switches}</td>"])
    return _table(heads, body, "جدول مقارنة الخوارزميات")
