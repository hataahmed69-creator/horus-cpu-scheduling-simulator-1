"""Horus University CPU scheduling simulator. Run with: python -m streamlit run app.py"""
import streamlit as st

st.set_page_config(
    page_title="Process Scheduling Simulator — HUE",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from components import inputs, markup, results  # noqa: E402
from components.guide import render_guide  # noqa: E402
from components.header import render_header  # noqa: E402
from components.i18n import split_errors  # noqa: E402
from components.styles import inject_css, section  # noqa: E402
from scheduler import ALGORITHMS, PRIORITY_ALGOS, simulate  # noqa: E402
from scheduler.validation import has_all_priorities, validate_processes  # noqa: E402


def signature(procs, algo=None, quantum=None):
    return (
        tuple((p.pid, p.at, p.bt, p.priority) for p in procs),
        algo,
        quantum if algo == "RR" else None,
    )


def show_errors(errors):
    grouped = split_errors(errors)
    messages = grouped["table"] + grouped["algo"] + grouped["quantum"]
    if messages:
        st.markdown(markup.errors_html(messages), unsafe_allow_html=True)


inject_css()
render_header()
inputs.init_state()

section("نظرة عامة", "ملخص الأداء")
overview_slot = st.empty()

tab_sim, tab_cmp, tab_guide = st.tabs(["المحاكاة", "المقارنة", "دليل الخوارزميات"])

with tab_sim:
    section("مساحة العمل", "إدخال العمليات")
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        inputs.sample_selector()
        procs, parse_errors = inputs.process_editor()
        inputs.csv_import()
    with right:
        algo, quantum = inputs.algorithm_controls(procs)
        errors = parse_errors or validate_processes(procs, algo, quantum)
        show_errors(errors)
        run_clicked = st.button(
            "تشغيل المحاكاة",
            type="primary",
            use_container_width=True,
            disabled=bool(errors),
        )
        with st.expander("الافتراضات"):
            st.markdown(
                "- تكلفة تبديل السياق = صفر.\n"
                "- الرقم الأصغر يعني أولوية أعلى.\n"
                "- الزمن الكلي يبدأ من 0 وينتهي عند اكتمال آخر عملية، مع احتساب الخمول."
            )

    if run_clicked:
        st.session_state.single = {
            "res": simulate(procs, algo, quantum),
            "sig": signature(procs, algo, quantum),
            "preset": st.session_state.active_preset,
        }

    single = st.session_state.single
    if single and single["sig"] == signature(procs, algo, quantum):
        results.render_single_result(single["res"], single["preset"])
    elif single:
        st.markdown(
            markup.note("warn", "تغيّرت المدخلات أو الخوارزمية بعد آخر تشغيل. شغّل المحاكاة لتحديث النتائج."),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            markup.empty_state(
                text="اختر مثالاً من المحاضرات أو أدخل العمليات، ثم شغّل المحاكاة لعرض الجدول الزمني والنتائج."
            ),
            unsafe_allow_html=True,
        )

with tab_cmp:
    section("مقارنة الأداء", "مقارنة الخوارزميات")
    base_errors = parse_errors or validate_processes(procs)
    show_errors(base_errors)
    st.markdown(
        '<p class="nx-caption">تُقارن كل الخوارزميات الممكنة حسب المدخلات. '
        f'تستخدم Round Robin كوانتم مقداره {quantum} من تبويب المحاكاة.</p>',
        unsafe_allow_html=True,
    )
    compare_clicked = st.button(
        "قارن الخوارزميات المتاحة",
        type="primary",
        disabled=bool(base_errors) or quantum < 1,
    )
    if compare_clicked:
        runnable, skipped = {}, {}
        for key, name in ALGORITHMS.items():
            if key in PRIORITY_ALGOS and not has_all_priorities(procs):
                skipped[name] = "الأولويات غير مكتملة"
                continue
            runnable[key] = simulate(procs, key, quantum)
        st.session_state.compare = {
            "results": runnable,
            "skipped": skipped,
            "quantum": quantum,
            "sig": signature(procs, "RR", quantum),
        }

    comparison = st.session_state.compare
    current_cmp_sig = signature(procs, "RR", quantum)
    if comparison and comparison["sig"] == current_cmp_sig:
        results.render_comparison(comparison["results"], comparison["skipped"], comparison["quantum"])
    elif comparison:
        st.markdown(
            markup.note("warn", "تغيّرت المدخلات أو الكوانتم بعد آخر مقارنة. أعد المقارنة لتحديث النتائج."),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            markup.empty_state(
                title="المقارنة جاهزة",
                text="اضغط زر المقارنة لعرض أزمنة الانتظار والدوران ومخططات جانت للخوارزميات المتاحة."
            ),
            unsafe_allow_html=True,
        )

with tab_guide:
    render_guide()

single = st.session_state.single
if single and single["sig"] == signature(procs, algo, quantum):
    note = f"النتائج الحالية: {single['res'].label}."
elif single:
    note = "المدخلات تغيّرت بعد آخر تشغيل؛ أعد تشغيل المحاكاة لتحديث الملخص."
else:
    note = "شغّل خوارزمية لعرض ملخص الأداء هنا."
shown = single["res"] if single and single["sig"] == signature(procs, algo, quantum) else None
results.render_overview(overview_slot, shown, len(procs), note)
