"""Small compatibility helpers so the app runs on both older and newer Streamlit releases."""
import inspect
from typing import Callable, Dict


def stretch(fn: Callable) -> Dict[str, object]:
    """Keyword that makes an element fill its container (newer: width='stretch', older: use_container_width)."""
    try:
        param = inspect.signature(fn).parameters.get("width")
        if param is not None and "stretch" in str(param.annotation):
            return {"width": "stretch"}
    except (TypeError, ValueError):
        pass
    return {"use_container_width": True}
