"""Render schedules and comparisons using the shared Arabic-first HTML components."""
from html import escape
from typing import Dict, Optional

import streamlit as st

from scheduler import ScheduleResult
from scheduler.presets import PRACTICE_PRESETS, get_reference, review_against_reference

from . import charts, markup
from .compat import stretch
from .styles import section


def render_overview(slot, result: Optional[ScheduleResult], process_count: int, note: str) -> None:
    if result is None:
        html = markup.empty_state(text=note)
    else:
        html = markup.stats_html(result, process_count)
        html += f'<p class="nx-caption">{escape(note)}</p>'
    slot.markdown(html, unsafe_allow_html=True)


def render_single_result(res: ScheduleResult, preset: Optional[str]) -> None:
    section("النتائج", "مخطط جانت")
    st.markdown(markup.gantt_html([(res.label, res)]), unsafe_allow_html=True)
    st.markdown(
        f'<p class="nx-caption">زمن التنفيذ الكلي {res.total_time} وحدة '
        f'(من 0 حتى آخر عملية، مع احتساب فترات الخمول) · زمن عمل المعالج {res.busy_time} · '
        f'تبديلات السياق {res.context_switches} · تكلفة التبديل مفترضة بصفر.</p>',
        unsafe_allow_html=True,
    )

    section("تفاصيل العمليات", "النتائج لكل عملية")
    st.markdown(markup.results_table_html(res), unsafe_allow_html=True)
    with st.expander("سجل التنفيذ الكامل"):
        st.markdown(markup.execution_log_html(res), unsafe_allow_html=True)
    _render_reference(res, preset)


def _render_reference(res: ScheduleResult, preset: Optional[str]) -> None:
    if preset is None:
        return
    ref = get_reference(preset, res.algo, res.quantum)
    if ref is None:
        if preset in PRACTICE_PRESETS:
            st.markdown(markup.note("warn", "مثال تدريبي: لا توجد إجابات نهائية منشورة، فالنتائج محسوبة من المحاكي."),
                        unsafe_allow_html=True)
        return

    checks = review_against_reference(ref, res)
    passed = all(checks.values())
    message = ("النتيجة المحسوبة تطابق مرجع المحاضرة." if passed
               else "النتيجة تختلف عن مرجع المحاضرة: " +
               "، ".join(k for k, ok in checks.items() if not ok))
    st.markdown(markup.note("good" if passed else "bad", message), unsafe_allow_html=True)

    body = []
    for i, row in enumerate(res.rows):
        cells = [
            row["Process"], ref["wt"][i], row["WT"], ref["tat"][i], row["TAT"],
        ]
        body.append([f"<td>{escape(str(value))}</td>" for value in cells])
    table = markup._table(
        ["Process", "WT · lecture", "WT · calculated", "TAT · lecture", "TAT · calculated"],
        body, "مقارنة النتائج بمرجع المحاضرة",
    )
    st.markdown(table, unsafe_allow_html=True)
    st.markdown(
        f'<p class="nx-caption">متوسط WT: {ref["avg_wt"]:.2f} بالمحاضرة، '
        f'{res.avg_wt:.2f} محسوبًا · متوسط TAT: {ref["avg_tat"]:.2f} بالمحاضرة، '
        f'{res.avg_tat:.2f} محسوبًا.</p>',
        unsafe_allow_html=True,
    )


def render_comparison(results: Dict[str, ScheduleResult], skipped: Dict[str, str], quantum: int) -> None:
    if not results:
        st.markdown(markup.note("warn", "لا توجد خوارزميات متاحة للمقارنة بهذه المدخلات."),
                    unsafe_allow_html=True)
        return

    best = min(results.values(), key=lambda result: result.avg_wt)
    st.markdown(
        markup.note("good", f"أقل متوسط انتظار: <b>{escape(best.label)}</b> "
                            f"({best.avg_wt:.2f} وحدة زمنية)."),
        unsafe_allow_html=True,
    )
    for name, why in skipped.items():
        st.markdown(markup.note("warn", f"تم تجاوز {escape(name)}: {escape(why)}."),
                    unsafe_allow_html=True)

    section("المقارنة", "ملخص الخوارزميات")
    st.markdown(markup.comparison_table_html(results), unsafe_allow_html=True)
    for metric, eyebrow in (("WT", "مقارنة الانتظار"), ("TAT", "مقارنة الدوران")):
        section(eyebrow, charts.METRIC_TITLES[metric])
        st.plotly_chart(charts.average_bar_chart(results, metric), config={"displaylogo": False, "responsive": True},
                        **stretch(st.plotly_chart))
    st.markdown('<p class="nx-caption">العمود الأخضر هو الأقل قيمة (الأفضل). كل الخوارزميات تعمل على العمليات '
                'نفسها، وتظهر قيمة الكوانتم بجانب اسم Round Robin. '
                '<span class="ltr">TAT = CT − AT</span> · <span class="ltr">WT = TAT − BT</span> · '
                'المتوسط = المجموع ÷ عدد العمليات.</p>', unsafe_allow_html=True)
    section("المقارنة الزمنية", "مخططات جانت على نفس المقياس")
    st.markdown(markup.gantt_html([(result.label, result) for result in results.values()]),
                unsafe_allow_html=True)
    st.markdown(f'<p class="nx-caption">تستخدم Round Robin كوانتم مقداره {quantum}. '
                'تكلفة تبديل السياق مفترضة بصفر.</p>', unsafe_allow_html=True)
