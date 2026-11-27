"""GraphInsight AI — Streamlit entry point.
Run:  streamlit run app.py --server.address 127.0.0.1 --server.port 8501
Author: Hamid Yarali (حمید یارعلی)"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from config.logging_config import get_logger  # noqa: E402
from config.settings import APP_NAME, AUTHOR_EN, AUTHOR_FA, VERSION  # noqa: E402

st.set_page_config(page_title=APP_NAME, page_icon="📈", layout="wide", initial_sidebar_state="expanded")

from dashboard import (data_explorer, digitization, history, home, image_processing, mathematical_analysis,  # noqa: E402
                       reports, series_analysis, statistical_analysis, upload, visualization)
from dashboard.components import state, ui  # noqa: E402

log = get_logger("app")

PAGES = {
    "overview": ("🏠 نمای کلی", home.render),
    "new": ("🆕 تحلیل جدید", upload.render),
    "processing": ("🖼️ پردازش تصویر", image_processing.render),
    "digitization": ("〰️ دیجیتالی‌سازی", digitization.render),
    "explorer": ("🗂️ کاوش داده‌ها", data_explorer.render),
    "series": ("🔬 تحلیل هر منحنی", series_analysis.render),
    "math": ("∑ تحلیل ریاضی", mathematical_analysis.render),
    "stats": ("📊 تحلیل آماری", statistical_analysis.render),
    "viz": ("🎨 مصورسازی", visualization.render),
    "reports": ("📑 گزارش‌ها", reports.render),
    "history": ("🕘 تاریخچه پروژه‌ها", history.render),
}


def main():
    state.init()
    ui.inject_css(st.session_state.theme)
    with st.sidebar:
        st.markdown(f"## 📈 {APP_NAME}")
        st.caption(f"v{VERSION} — {AUTHOR_FA} | {AUTHOR_EN}")
        keys = list(PAGES)
        cur = st.session_state.page if st.session_state.page in keys else "overview"
        choice = st.radio("منو", keys, index=keys.index(cur), format_func=lambda k: PAGES[k][0], label_visibility="collapsed")
        st.session_state.page = choice
        st.divider()
        dark = st.toggle("🌙 حالت تیره", st.session_state.theme == "dark")
        new_theme = "dark" if dark else "light"
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()
        p = state.project()
        if p:
            st.markdown(f"**پروژه فعال:** {p.name}")
            st.caption(f"سری‌ها: {len(p.series)} | نقاط: {p.total_points()} | "
                       f"{'✅ کالیبره' if p.calibrated else '⚠️ کالیبره نشده'}")
            if p.quality:
                st.progress(min(1.0, p.quality.get("overall", 0)), text=f"کیفیت استخراج: {p.quality.get('overall', 0) * 100:.0f}%")
    ui.workflow(state.project())
    state.show_flash()
    try:
        PAGES[st.session_state.page][1]()
    except Exception as e:  # noqa: BLE001
        log.exception("Page error")
        st.error(f"خطای غیرمنتظره: {e}")
        st.caption("جزئیات فنی در فایل logs/graphinsight.log ثبت شد.")


main()
