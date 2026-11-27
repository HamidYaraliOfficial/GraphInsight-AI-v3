"""Page 7 — Statistical Analysis."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analysis.correlation_analysis import common_grid
from analysis.data_cleaning import clean_xy
from config.constants import DIGITIZED_DATA_CAVEAT_FA
from dashboard.components import plots, state


def render():
    if not state.require_project():
        return
    p = state.project()
    st.header("📊 تحلیل آماری")
    m = p.analysis.get("math")
    if not m:
        st.info("ابتدا در صفحه «تحلیل ریاضی» تحلیل را اجرا کنید.")
        return
    S = {sid: r for sid, r in m["series"].items() if "error" not in r}
    st.warning(DIGITIZED_DATA_CAVEAT_FA)
    rows = []
    for r in S.values():
        y = r["statistics"]["y"]; xy = r["statistics"]["xy"]
        rows.append({"سری": r["name"], "n": y["n"], "میانگین": y["mean"], "میانه": y["median"], "مد": y["mode"], "انحراف معیار": y["std"],
                     "واریانس": y["variance"], "کمینه": y["min"], "بیشینه": y["max"], "دامنه": y["range"], "Q1": y["q1"], "Q3": y["q3"],
                     "چولگی": y["skewness"], "کشیدگی": y["excess_kurtosis"], "Pearson r": (xy["pearson"] or {}).get("r"),
                     "Spearman ρ": (xy["spearman"] or {}).get("rho"), "Kendall τ": (xy["kendall"] or {}).get("tau_b"),
                     "کوواریانس": xy["covariance"]})
    st.subheader("آمار توصیفی متغیر Y و همبستگی X–Y")
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        for sid, r in S.items():
            s = p.series_by_id(sid)
            fig.add_trace(go.Box(y=[q.y for q in s.points if q.y is not None], name=r["name"], marker_color=s.color))
        fig.update_layout(height=380, title="توزیع مقادیر Y", template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = go.Figure()
        for sid, r in S.items():
            s = p.series_by_id(sid)
            fig.add_trace(go.Histogram(x=[q.y for q in s.points if q.y is not None], name=r["name"], marker_color=s.color, opacity=.6))
        fig.update_layout(barmode="overlay", height=380, title="هیستوگرام Y", template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    if len(S) >= 2:
        st.subheader("مقایسه منحنی‌ها")
        curves = {}
        for sid, r in S.items():
            d = clean_xy(p.series_by_id(sid))
            curves[r["name"]] = (d["x"], d["y"])
        xu, g = common_grid(curves)
        if xu is not None:
            names = list(g)
            mat = np.corrcoef(np.array([g[n] for n in names]))
            st.plotly_chart(plots.heat(mat, names, f"همبستگی Pearson در محدوده مشترک x ∈ [{xu[0]:.4g}, {xu[-1]:.4g}]"), use_container_width=True)
        comp = m["comparisons"]
        st.dataframe(pd.DataFrame([c for c in comp.get("pairwise", []) if "error" not in c]), use_container_width=True, hide_index=True)
        st.markdown("**مساحت بین منحنی‌ها**")
        st.dataframe(pd.DataFrame(comp.get("area_between", [])), use_container_width=True, hide_index=True)
        st.markdown("**نقاط تقاطع**")
        st.dataframe(pd.DataFrame([{"A": i["a"], "B": i["b"], "x": q["x"], "y": q["y"]} for i in comp.get("intersections", []) for q in i["points"]]),
                     use_container_width=True, hide_index=True)
        st.markdown("**رتبه‌بندی بر اساس معیارهای قابل اندازه‌گیری**")
        rk = comp.get("ranking", {})
        lab = {"y_max": "بیشینه Y", "y_at_end": "Y انتهایی", "auc": "مساحت زیر منحنی", "max_slope": "بیشترین شیب",
               "x_at_y_max": "x در بیشینه", "x_end": "x انتهایی"}
        st.dataframe(pd.DataFrame({lab.get(k, k): pd.Series(v) for k, v in rk.items()}), use_container_width=True)
        summ = m.get("summary", {})
        cols = {s.name: s.color for s in p.series}
        k = st.columns(3)
        for col, key, t in zip(k, ["y_max", "auc", "max_slope"], ["بیشینه Y", "مساحت زیر منحنی", "بیشترین شیب"]):
            col.plotly_chart(plots.bar(list(summ), [summ[n].get(key) or 0 for n in summ], [cols.get(n) for n in summ], t), use_container_width=True)
    st.subheader("ارزیابی کیفیت استخراج")
    q = p.quality
    if q:
        st.dataframe(pd.DataFrame([{"مؤلفه": k, "امتیاز": v} for k, v in q["components"].items()] +
                                  [{"مؤلفه": "کلی", "امتیاز": q["overall"]}]), hide_index=True)
