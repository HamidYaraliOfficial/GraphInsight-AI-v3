"""Page 10 — Project History: list, search, open, copy, delete, ZIP export/import, log."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components import state


def render():
    st.header("🕘 تاریخچه پروژه‌ها")
    mgr = state.manager()
    q = st.text_input("🔍 جست‌وجوی پروژه")
    rows = mgr.list(q)
    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df[["name", "chart_type", "n_series", "n_points", "n_fits", "status", "created_at", "modified_at", "id"]],
                     use_container_width=True, hide_index=True)
        pid = st.selectbox("پروژه", [r["id"] for r in rows], format_func=lambda i: next(f"{r['name']} — {r['modified_at']}" for r in rows if r["id"] == i))
        c = st.columns(5)
        if c[0].button("📂 باز کردن", use_container_width=True):
            p = mgr.open(pid); state.set_project(p, {}); state.ensure_images()
            state.flash(f"پروژه «{p.name}» باز شد."); st.session_state.page = "digitization"; st.rerun()
        if c[1].button("📄 کپی", use_container_width=True):
            q2 = mgr.copy(pid); st.success(f"کپی ساخته شد: {q2.name}"); st.rerun()
        if c[2].button("🗜️ ساخت ZIP پروژه", use_container_width=True):
            st.session_state.proj_zip = (pid, mgr.export_zip(pid))
        if st.session_state.get("proj_zip") and st.session_state.proj_zip[0] == pid:
            c[3].download_button("⬇️ دانلود ZIP", st.session_state.proj_zip[1], f"project_{pid}.zip", "application/zip", use_container_width=True)
        with c[4].popover("🗑️ حذف"):
            st.warning("این عملیات برگشت‌پذیر نیست.")
            if st.button("تأیید حذف"):
                mgr.delete(pid)
                if state.project() and state.project().id == pid:
                    state.set_project(None, {})
                st.rerun()
        p = mgr.open(pid)
        if p:
            with st.expander("Processing Log"):
                st.dataframe(pd.DataFrame(p.log), use_container_width=True, hide_index=True)
            with st.expander("نسخه‌های ذخیره‌شده (Undo history)"):
                st.dataframe(pd.DataFrame(mgr.db.list_history(pid)), use_container_width=True, hide_index=True)
    else:
        st.info("پروژه‌ای یافت نشد.")
    st.divider()
    st.subheader("بازیابی پروژه از ZIP (انتقال از سیستم دیگر)")
    up = st.file_uploader("فایل ZIP پروژه", type=["zip"])
    if up and st.button("بازیابی"):
        try:
            p = mgr.import_zip(up.getvalue())
            state.set_project(p, {}); state.ensure_images()
            st.success(f"پروژه «{p.name}» بازیابی شد.")
        except Exception as e:  # noqa: BLE001
            st.error(f"خطا: {e}")
