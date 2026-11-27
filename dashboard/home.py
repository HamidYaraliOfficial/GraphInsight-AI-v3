"""Page 1 — Overview: KPIs, active-project snapshot, recent projects, system status."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config.settings import APP_NAME, AUTHOR_EN, AUTHOR_FA, VERSION
from core.axis_detector import ocr_available
from dashboard.components import plots, state, ui


def _gauge(v, title):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=round(v * 100), number={"suffix": "%"},
                                 title={"text": title, "font": {"size": 14}},
                                 gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#2E6BE6"},
                                        "steps": [{"range": [0, 50], "color": "#FEE4E2"}, {"range": [50, 75], "color": "#FEF0C7"},
                                                  {"range": [75, 100], "color": "#D1FADF"}]}))
    fig.update_layout(height=210, margin=dict(l=20, r=20, t=40, b=0))
    return fig


def render():
    ui.hero(APP_NAME, "تبدیل تصویر نمودار علمی به داده عددی، معادله، تحلیل آماری و گزارش پژوهشی — "
                      f"نسخه {VERSION} | سازنده: {AUTHOR_FA} ({AUTHOR_EN})")
    s = state.manager().db.stats()
    c = st.columns(6)
    ui.kpi(c[0], "پروژهها", s["projects"], "📁")
    ui.kpi(c[1], "تصاویر پردازششده", s["images"], "🖼️")
    ui.kpi(c[2], "نمودارهای شناساییشده", s["charts"], "📈")
    ui.kpi(c[3], "سریهای داده", s["series"], "〰️")
    ui.kpi(c[4], "نقاط استخراجشده", f"{s['points']:,}", "📍")
    ui.kpi(c[5], "معادلات برازششده", s["fits"], "∑")
    p = state.project()
    if p:
        st.subheader(f"پروژه فعال: {p.name}")
        a, b, cc = st.columns([2, 1, 1])
        with a:
            if p.calibrated and p.total_points():
                st.plotly_chart(plots.data_figure(p, "lines", height=330), use_container_width=True)
            else:
                st.info("برای نمایش نمودار، کالیبراسیون را در «پردازش تصویر» کامل کنید.")
        with b:
            if p.quality:
                st.plotly_chart(_gauge(p.quality.get("overall", 0), "کیفیت کلی استخراج"), use_container_width=True)
                st.caption(f"درجه: {p.quality.get('grade')}")
        with cc:
            ch = p.chart
            ui.card(f"<b>نوع نمودار:</b> {ch.chart_type}<br><b>محور X:</b> {ch.x_label or 'نامشخص'} {f'({ch.x_unit})' if ch.x_unit else ''}"
                    f"<br><b>محور Y:</b> {ch.y_label or 'نامشخص'} {f'({ch.y_unit})' if ch.y_unit else ''}"
                    f"<br><b>کالیبراسیون:</b> {'✅' if p.calibrated else '⚠️ ناقص'}"
                    f"<br><b>منحنیها:</b> " + "، ".join(f"<span style='color:{x.color}'>■</span> {x.name}" for x in p.series))
            q1, q2 = st.columns(2)
            if q1.button("🔬 تحلیل منحنیها", use_container_width=True):
                st.session_state.page = "series"; st.rerun()
            if q2.button("📑 گزارشها", use_container_width=True):
                st.session_state.page = "reports"; st.rerun()
    left, right = st.columns([2, 1])
    with left:
        st.subheader("پروژههای اخیر")
        rows = state.manager().list()[:10]
        if rows:
            df = pd.DataFrame(rows)[["name", "chart_type", "n_series", "n_points", "n_fits", "status", "modified_at"]]
            df.columns = ["نام", "نوع نمودار", "سریها", "نقاط", "مدلها", "وضعیت", "آخرین تغییر"]
            st.dataframe(df, use_container_width=True, hide_index=True)
            pick = st.selectbox("باز کردن پروژه", [r["id"] for r in rows], format_func=lambda i: next(r["name"] for r in rows if r["id"] == i))
            if st.button("📂 باز کردن", key="open_recent"):
                q = state.manager().open(pick)
                state.set_project(q, {})
                state.ensure_images()
                state.flash(f"پروژه «{q.name}» باز شد.")
                st.session_state.page = "series" if q.calibrated else "processing"
                st.rerun()
        else:
            st.info("هنوز پروژهای وجود ندارد. از منوی «تحلیل جدید» شروع کنید.")
    with right:
        st.subheader("وضعیت سیستم")
        o = ocr_available()
        ui.card(("✅ Tesseract OCR فعال — نسخه " + str(o.get("version"))) if o["available"] else
                "✅ خواننده داخلی اعداد و برچسبها فعال است (بدون نیاز به Tesseract).<br>"
                "<small>برای متنهای پیچیدهتر میتوانید Tesseract را نصب کنید.</small>")
        try:
            import cv2  # noqa: F401
            ui.card("✅ OpenCV فعال است")
        except Exception:  # noqa: BLE001
            ui.card("ℹ️ OpenCV یافت نشد — الگوریتمهای داخلی NumPy استفاده میشوند.")
        try:
            import fitz  # noqa: F401
            ui.card("✅ پشتیبانی PDF (PyMuPDF) فعال است")
        except Exception:  # noqa: BLE001
            ui.card("⚠️ PyMuPDF نصب نیست — ورود PDF غیرفعال است.")
