"""Bridge the shared theme and markup helpers into the existing UI modules."""
from html import escape

import streamlit as st

from . import markup
from .theme import (
    ACCENT as GOLD,
    ALGO_COLORS,
    CSS as THEME_CSS,
    FONT_STACK,
    IDLE_COLOR,
    LINE,
    MUTED,
    PROCESS_COLORS,
    TEXT,
)

NAVY = TEXT
INK = TEXT
CSS = THEME_CSS


def inject_css() -> None:
    st.markdown(f"<style>{THEME_CSS}</style>", unsafe_allow_html=True)


def section(title_en: str, title_ar: str) -> None:
    st.markdown(markup.section_head(title_en, title_ar), unsafe_allow_html=True)


def field_label(en: str, ar: str) -> None:
    content = (
        f'<span>{escape(en)}</span><span class="ar" dir="rtl">{escape(ar)}</span>'
    )
    st.markdown(f'<div class="nx-field nx-field-pair">{content}</div>', unsafe_allow_html=True)
