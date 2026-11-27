"""Design system: RTL Persian UI, light/dark themes, cards, KPIs, badges, stepper."""
from __future__ import annotations

import streamlit as st

LIGHT = {"bg": "#F4F6FB", "card": "#FFFFFF", "text": "#101828", "muted": "#667085", "accent": "#3056D3",
         "accent2": "#7A5AF8", "border": "#E4E7EC", "side": "#0F1B3D", "sidetext": "#E6ECFF"}
DARK = {"bg": "#0B1020", "card": "#141B2E", "text": "#E7ECF5", "muted": "#98A2B3", "accent": "#6E8BFF",
        "accent2": "#9E77ED", "border": "#253047", "side": "#070B16", "sidetext": "#E6ECFF"}


def inject_css(theme: str = "light"):
    c = DARK if theme == "dark" else LIGHT
    st.markdown(f"""
<style>
@import url('https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css');
html, body, .stApp, .stMarkdown, p, label, li, h1, h2, h3, h4, button, input, textarea, .stSelectbox, .stTabs {{
  font-family: Vazirmatn, Tahoma, 'Segoe UI', sans-serif !important; }}
.stApp {{ background: {c['bg']}; color: {c['text']}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.main .block-container, [data-testid="stMainBlockContainer"] {{ direction: rtl; text-align: right; padding-top: 1rem; max-width: 1480px; }}
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {c['side']} 0%, #18285A 100%); }}
section[data-testid="stSidebar"] > div {{ direction: rtl; text-align: right; }}
section[data-testid="stSidebar"] * {{ color: {c['sidetext']} !important; }}
section[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 8px 12px; border-radius: 10px; margin: 2px 0; width: 100%; }}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(255,255,255,.08); }}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background: rgba(110,139,255,.28); }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp li {{ color: {c['text']}; }}
[data-testid="stDataFrame"], .js-plotly-plot, code, pre, .ltr, .katex {{ direction: ltr; text-align: left; }}
.gi-hero {{ background: linear-gradient(120deg, #0F1B3D 0%, {c['accent']} 55%, {c['accent2']} 100%); color: white;
  border-radius: 20px; padding: 24px 28px; margin-bottom: 16px; box-shadow: 0 10px 30px rgba(48,86,211,.25); }}
.gi-hero h1 {{ color: white !important; margin: 0; font-size: 2.05rem; font-weight: 800; }}
.gi-hero p {{ color: #E6EEFF !important; margin: 6px 0 0 0; font-size: 1rem; }}
.gi-card {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: 16px; padding: 16px 18px;
  box-shadow: 0 1px 3px rgba(16,24,40,.06); margin-bottom: 12px; transition: .2s; }}
.gi-card:hover {{ box-shadow: 0 8px 24px rgba(16,24,40,.10); transform: translateY(-1px); }}
.gi-kpi {{ font-size: 1.85rem; font-weight: 800; color: {c['accent']}; direction: ltr; text-align: right; line-height: 1.2; }}
.gi-kpi-label {{ color: {c['muted']}; font-size: .86rem; }}
.gi-badge {{ display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .78rem; margin-left: 6px;
  background: {c['border']}; color: {c['text']}; }}
.gi-ok {{ background: #D1FADF; color: #05603A; }} .gi-warn {{ background: #FEF0C7; color: #93370D; }} .gi-bad {{ background: #FEE4E2; color: #912018; }}
.gi-steps {{ display:flex; gap:8px; direction: rtl; margin: 0 0 14px 0; flex-wrap: wrap; }}
.gi-step {{ flex:1; min-width:110px; background:{c['card']}; border:1px solid {c['border']}; border-radius:12px; padding:8px 10px;
  font-size:.85rem; color:{c['muted']}; display:flex; align-items:center; gap:8px; }}
.gi-step span {{ width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center;
  background:{c['border']}; font-weight:700; }}
.gi-step.done {{ border-color:#12B76A; color:{c['text']}; }} .gi-step.done span {{ background:#12B76A; color:white; }}
.stTabs [data-baseweb="tab-list"] {{ direction: rtl; gap: 6px; }}
.stTabs [data-baseweb="tab"] {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: 10px 10px 0 0; padding: 6px 14px; }}
.stButton button, .stDownloadButton button {{ border-radius: 10px; font-weight: 600; }}
.stButton button[kind="primary"] {{ background: linear-gradient(90deg, {c['accent']}, {c['accent2']}); border: none; }}
div[data-testid="stExpander"] {{ border-radius: 14px; border: 1px solid {c['border']}; background: {c['card']}; }}
</style>""", unsafe_allow_html=True)


def hero(title: str, subtitle: str):
    st.markdown(f'<div class="gi-hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def kpi(col, label: str, value, icon: str = ""):
    col.markdown(f'<div class="gi-card"><div class="gi-kpi-label">{icon} {label}</div><div class="gi-kpi">{value}</div></div>',
                 unsafe_allow_html=True)


def badge(text: str, level: str = "") -> str:
    cls = {"ok": "gi-ok", "warn": "gi-warn", "bad": "gi-bad"}.get(level, "")
    return f'<span class="gi-badge {cls}">{text}</span>'


def conf_badge(v: float) -> str:
    v = v or 0.0
    return badge(f"{v * 100:.0f}%", "ok" if v >= 0.75 else "warn" if v >= 0.5 else "bad")


def card(html: str):
    st.markdown(f'<div class="gi-card">{html}</div>', unsafe_allow_html=True)


def workflow(project):
    if project is None:
        return
    steps = [("بارگذاری", True), ("تشخیص منحنیها", bool(project.series)), ("کالیبراسیون", project.calibrated),
             ("استخراج نقاط", project.calibrated and project.total_points() > 0),
             ("تحلیل", bool(project.analysis.get("math"))), ("گزارش", any(l["step"] == "export" for l in project.log))]
    html = '<div class="gi-steps">'
    for i, (name, done) in enumerate(steps, 1):
        html += f'<div class="gi-step {"done" if done else ""}"><span>{"✓" if done else i}</span>{name}</div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)
