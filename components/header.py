"""Render the Arabic-first application header and optional official logo."""
import base64
import mimetypes
from pathlib import Path
from typing import Optional

import streamlit as st

from .markup import header_html

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def find_logo() -> Optional[Path]:
    for ext in ("png", "jpg", "jpeg", "webp", "svg"):
        path = ASSETS / f"horus_university_logo.{ext}"
        if path.exists():
            return path
    return None


def render_header() -> None:
    logo = find_logo()
    data_uri = None
    if logo:
        mime = mimetypes.guess_type(logo.name)[0] or "image/png"
        data_uri = f"data:{mime};base64,{base64.b64encode(logo.read_bytes()).decode()}"
    st.markdown(header_html(data_uri), unsafe_allow_html=True)
