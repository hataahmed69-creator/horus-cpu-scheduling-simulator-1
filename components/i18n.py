"""Arabic UI text helpers (no Streamlit import). Algorithm names and identifiers stay in English."""
import re
from typing import List

NOTE_AR = {"Completed": "اكتملت", "Preempted": "قوطعت", "Quantum expired": "انتهى الكوانتم", "CPU idle": "المعالج خامل"}

_RULES = [
    (r"^Add at least one process\.$", "أضف عملية واحدة على الأقل."),
    (r"^Every process needs a Process ID\.$", "لكل عملية معرّف (Process ID)."),
    (r"^Duplicate Process ID: (.+)\.$", r"معرّف العملية مكرّر: \1"),
    (r"^(.+): Arrival Time must be 0 or greater\.$", r"\1: زمن الوصول AT يجب أن يكون 0 أو أكبر."),
    (r"^(.+): Burst Time must be a positive integer\.$", r"\1: زمن التنفيذ BT يجب أن يكون عددًا صحيحًا موجبًا."),
    (r"^Priority scheduling needs a Priority for: (.+?) \(.*$", r"أدخل أولوية لكل من: \1 (الرقم الأصغر = أولوية أعلى)."),
    (r"^Round Robin needs.*$", "الكوانتم الزمني يجب أن يكون عددًا صحيحًا لا يقل عن 1."),
    (r"^Row (\d+): AT and BT must be whole numbers\.$", r"الصف \1: يجب أن يكون AT و BT أعدادًا صحيحة."),
    (r"^Row (\d+): Priority must be a whole number.*$", r"الصف \1: الأولوية عدد صحيح أو اتركها فارغة."),
]


def ar_error(message: str) -> str:
    for pattern, repl in _RULES:
        if re.match(pattern, message):
            return re.sub(pattern, repl, message)
    return message


def split_errors(errors: List[str]) -> dict:
    """Route validation messages to the control they belong to."""
    out = {"table": [], "algo": [], "quantum": []}
    for e in errors:
        if e.startswith("Priority scheduling"):
            out["algo"].append(ar_error(e))
        elif e.startswith("Round Robin needs"):
            out["quantum"].append(ar_error(e))
        else:
            out["table"].append(ar_error(e))
    return out
