"""Design tokens and page CSS (no Streamlit import, so the same CSS can be previewed statically).

Visual direction (from the NEXUS reference): deep navy background, soft lavender accent, quiet
muted text, thin dividers, generous spacing, eyebrow label + large heading per section,
one radial glow. Arabic-first (RTL); technical identifiers stay LTR via the .ltr class.
"""

BG = "#0B1020"
PANEL = "#111833"
PANEL_2 = "#161F40"
LINE = "rgba(244,245,251,.12)"
TEXT = "#F4F5FB"
MUTED = "#A4ABC0"
ACCENT = "#A898FF"
ACCENT_INK = "#0B1020"
GOOD = "#6FC3B2"
BAD = "#F29A9A"
WARN = "#E7C98A"

FONT_STACK = "'IBM Plex Sans Arabic', Cairo, 'Noto Sans Arabic', 'Segoe UI', Tahoma, Arial, sans-serif"

# Process colours: light, distinct, all readable with dark ink on top.
PROCESS_COLORS = ["#A898FF", "#6FC3B2", "#E7C98A", "#F29A9A", "#7FB2E5",
                  "#D49BD8", "#9BD07A", "#F0A66B", "#78D0E0", "#C4B5A0"]
IDLE_COLOR = "#2A3358"
ALGO_COLORS = ["#A898FF", "#E7C98A", "#6FC3B2", "#F29A9A", "#7FB2E5", "#A4ABC0"]

CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
:root {{
  --bg:{BG}; --panel:{PANEL}; --panel2:{PANEL_2}; --line:{LINE}; --text:{TEXT}; --muted:{MUTED};
  --accent:{ACCENT}; --accent-ink:{ACCENT_INK}; --good:{GOOD}; --bad:{BAD}; --warn:{WARN};
  --r-lg:16px; --r-md:10px; --font:{FONT_STACK};
}}
/* ---------- base / RTL ---------- */
.stApp {{ background: radial-gradient(900px 420px at 12% -8%, rgba(168,152,255,.16), transparent 62%), var(--bg);
  color:var(--text); direction:rtl; text-align:right; font-family:var(--font); }}
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp button, .stApp input,
.stApp textarea, .stApp td, .stApp th, .stApp div[data-baseweb] {{ font-family:var(--font); }}
header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ max-width:1120px; padding:5rem 1.25rem 4rem; }}
.ltr {{ direction:ltr; unicode-bidi:isolate; display:inline-block; text-align:left;
  font-variant-numeric:tabular-nums; }}
a {{ color:var(--accent); }}
:focus-visible {{ outline:2px solid var(--accent) !important; outline-offset:2px; }}
/* ---------- header ---------- */
.nx-header {{ display:flex; align-items:center; gap:1.1rem; padding:.35rem 0 1rem; border-bottom:1px solid var(--line); }}
.nx-logo {{ height:54px; width:auto; background:#F4F5FB; border-radius:var(--r-md); padding:6px 10px; }}
.nx-logo-slot {{ min-width:140px; height:54px; border:1px dashed var(--line); border-radius:var(--r-md); display:flex;
  align-items:center; justify-content:center; padding:0 .8rem; font-size:.72rem; color:var(--muted); text-align:center; line-height:1.4; }}
.nx-brand h1 {{ margin:0; padding:0; font-size:1.35rem; font-weight:700; line-height:1.25; color:var(--text); }}
.nx-brand .sub {{ font-size:.82rem; color:var(--muted); margin-top:.15rem; }}
.nx-badge {{ margin-inline-start:auto; font-size:.78rem; color:var(--accent); border:1px solid var(--line);
  border-radius:999px; padding:.25rem .8rem; white-space:nowrap; }}
/* ---------- section heads ---------- */
.nx-head {{ margin:2rem 0 1rem; }}
.nx-eyebrow {{ font-size:.78rem; letter-spacing:.04em; color:var(--accent); font-weight:600; margin-bottom:.3rem; }}
.nx-head h2 {{ margin:0; padding:0; font-size:1.7rem; font-weight:700; line-height:1.3; }}
.nx-head p {{ margin:.4rem 0 0; color:var(--muted); font-size:.95rem; max-width:62ch; }}
/* ---------- panels ---------- */
.nx-panel {{ background:var(--panel); border:1px solid var(--line); border-radius:var(--r-lg); padding:1.1rem 1.2rem; }}
.nx-field {{ font-size:.85rem; font-weight:600; margin:.2rem 0 .35rem; color:var(--text); }}
.nx-field-pair {{ display:flex; justify-content:space-between; gap:1rem; }}
.nx-field-pair .ar {{ color:var(--muted); font-weight:400; }}
.nx-hint {{ font-size:.8rem; color:var(--muted); margin:.3rem 0 0; line-height:1.6; }}
.nx-err {{ font-size:.82rem; color:var(--bad); margin:.35rem 0 0; line-height:1.6; display:flex; gap:.4rem; }}
.nx-err::before {{ content:"!"; flex:none; width:1.1rem; height:1.1rem; border-radius:50%; border:1px solid var(--bad);
  font-size:.7rem; display:flex; align-items:center; justify-content:center; margin-top:.2rem; }}
.nx-note {{ border:1px solid var(--line); border-radius:var(--r-md); padding:.7rem .9rem; font-size:.88rem; color:var(--muted);
  background:rgba(244,245,251,.03); margin:.8rem 0; }}
.nx-note.warn {{ border-color:rgba(231,201,138,.45); color:var(--warn); }}
.nx-note.bad {{ border-color:rgba(242,154,154,.45); color:var(--bad); }}
.nx-note.good {{ border-color:rgba(111,195,178,.45); color:var(--good); }}
/* ---------- empty state ---------- */
.nx-empty {{ border:1px dashed var(--line); border-radius:var(--r-lg); padding:2rem 1.4rem; text-align:center; margin:1rem 0; }}
.nx-empty h3 {{ margin:0 0 .4rem; font-size:1.2rem; }}
.nx-empty p {{ color:var(--muted); margin:0 auto 1rem; max-width:48ch; font-size:.92rem; }}
.nx-steps {{ display:flex; justify-content:center; gap:.8rem; flex-wrap:wrap; padding:0; margin:0; list-style:none; }}
.nx-steps li {{ border:1px solid var(--line); border-radius:var(--r-md); padding:.45rem .8rem; font-size:.85rem; color:var(--text); }}
.nx-steps li b {{ color:var(--accent); margin-inline-end:.4rem; }}
/* ---------- stats ---------- */
.nx-stats {{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; }}
.nx-stat {{ background:var(--panel); border:1px solid var(--line); border-radius:var(--r-lg); padding:1.1rem 1.3rem; }}
.nx-stat .lab {{ font-size:.85rem; color:var(--muted); }}
.nx-stat .num {{ font-size:3rem; font-weight:700; line-height:1.15; color:var(--accent); margin-top:.15rem; }}
.nx-stat .unit {{ font-size:.8rem; color:var(--muted); }}
.nx-meta {{ display:flex; flex-wrap:wrap; margin:.9rem 0 0; padding:0; list-style:none; border-top:1px solid var(--line); }}
.nx-meta li {{ flex:1 1 150px; padding:.75rem .2rem .2rem; }}
.nx-meta .k {{ display:block; font-size:.78rem; color:var(--muted); }}
.nx-meta .v {{ font-size:1.1rem; font-weight:600; }}
/* ---------- gantt (always LTR: time flows left to right) ---------- */
.nx-gantt {{ direction:ltr; text-align:left; background:var(--panel); border:1px solid var(--line); border-radius:var(--r-lg); padding:.4rem 1rem 1rem; }}
.nx-gantt-scroll {{ overflow-x:auto; padding-top:3rem; }}
.g-lane {{ display:flex; align-items:center; gap:.8rem; margin-bottom:.5rem; }}
.g-label {{ flex:none; width:104px; font-size:.78rem; color:var(--muted); position:sticky; left:0; background:var(--panel); z-index:2; }}
.g-track {{ display:flex; flex:1 0 auto; height:44px; gap:2px; }}
.g-blk {{ position:relative; flex:1 1 0; min-width:0; border-radius:6px; display:flex; align-items:center; justify-content:center;
  font-size:.8rem; font-weight:700; color:{ACCENT_INK}; cursor:default; overflow:visible; white-space:nowrap; }}
.g-blk.idle {{ background:repeating-linear-gradient(135deg,#2A3358 0 6px,#222B4D 6px 12px) !important; color:var(--muted); font-weight:500; }}
.g-blk::after {{ content:attr(data-tip); position:absolute; bottom:calc(100% + 8px); left:50%; transform:translateX(-50%);
  background:#05070f; color:var(--text); border:1px solid var(--line); border-radius:8px; padding:.35rem .6rem; font-size:.75rem;
  font-weight:500; white-space:nowrap; opacity:0; pointer-events:none; z-index:5; transition:opacity .12s; }}
.g-blk:first-child::after {{ left:0; transform:none; }}
.g-blk:last-child::after {{ left:auto; right:0; transform:none; }}
.g-blk:hover::after, .g-blk:focus-visible::after {{ opacity:1; }}
.g-axis {{ position:relative; flex:1 0 auto; height:1.4rem; }}
.g-tick {{ position:absolute; top:0; transform:translateX(-50%); font-size:.72rem; color:var(--muted); font-variant-numeric:tabular-nums; }}
.g-tick:first-child {{ transform:none; }}
.g-tick.last {{ transform:translateX(-100%); }}
.nx-legend {{ direction:ltr; display:flex; flex-wrap:wrap; gap:.5rem .9rem; margin-top:.6rem; font-size:.78rem; color:var(--muted); }}
.nx-legend i {{ display:inline-block; width:.7rem; height:.7rem; border-radius:3px; margin-inline-end:.35rem; vertical-align:-1px; }}
/* ---------- tables (scroll on small screens, first column sticky) ---------- */
.nx-tablewrap {{ overflow-x:auto; border:1px solid var(--line); border-radius:var(--r-lg); background:var(--panel); }}
.nx-table {{ width:100%; border-collapse:collapse; font-size:.92rem; min-width:560px; direction:ltr; text-align:center; }}
.nx-table th {{ font-size:.78rem; font-weight:600; color:var(--muted); padding:.75rem .8rem; border-bottom:1px solid var(--line); white-space:nowrap; }}
.nx-table td {{ padding:.65rem .8rem; border-bottom:1px solid rgba(244,245,251,.06); font-variant-numeric:tabular-nums; }}
.nx-table tr:last-child td {{ border-bottom:0; }}
.nx-table th:first-child, .nx-table td:first-child {{ position:sticky; left:0; background:var(--panel); text-align:left; font-weight:600; }}
.nx-table td.best {{ color:var(--accent); font-weight:700; }}
.nx-table td.em {{ color:var(--text); font-weight:600; }}
.nx-tablewrap + .nx-gantt, .nx-tablewrap + .nx-tablewrap {{ margin-top:1rem; }}
.nx-caption {{ font-size:.8rem; color:var(--muted); margin:.5rem 0 0; line-height:1.7; }}
/* ---------- Streamlit controls ---------- */
.stButton > button, .stDownloadButton > button {{ border-radius:var(--r-md); border:1px solid var(--line); background:transparent;
  color:var(--text); min-height:2.75rem; font-weight:600; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ border-color:var(--accent); color:var(--accent); }}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {{ background:var(--accent); color:var(--accent-ink); border-color:var(--accent); }}
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover {{ filter:brightness(1.08); color:var(--accent-ink); }}
.stButton > button:disabled {{ opacity:.45; }}
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, div[data-baseweb="base-input"] {{ border-radius:var(--r-md) !important;
  background:var(--panel) !important; border-color:var(--line) !important; }}
div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {{ border:1px solid var(--line); border-radius:var(--r-md); overflow:hidden; direction:ltr; }}
div[data-testid="stExpander"] {{ border:1px solid var(--line); border-radius:var(--r-md); background:transparent; }}
/* navigation (st.segmented_control) */
div[data-testid="stSegmentedControl"] {{ margin:1rem 0 .2rem; }}
div[data-testid="stSegmentedControl"] button {{ font-weight:600; }}
/* ---------- responsive ---------- */
@media (max-width: 760px) {{
  .block-container {{ padding:4rem .8rem 3rem; }}
  .nx-header {{ flex-wrap:wrap; }}
  .nx-badge {{ margin-inline-start:0; }}
  .nx-head h2 {{ font-size:1.4rem; }}
  .nx-stats {{ grid-template-columns:1fr; }}
  .nx-stat .num {{ font-size:2.4rem; }}
  .g-label {{ width:72px; }}
}}
@media (prefers-reduced-motion: reduce) {{ .g-blk::after {{ transition:none; }} }}
"""
