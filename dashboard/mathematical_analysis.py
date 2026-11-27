"""Page 6 — Mathematical Analysis: model comparison, equations, derivatives, integrals,
critical points, custom model."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from analysis.curve_fitting import DEFAULT_MODELS, MODELS, fit_custom, fit_to_dict
from analysis.data_cleaning import clean_xy
from analysis.integral_analysis import integrals
from analysis.mathematical_analysis import analyze_project, evaluate_fit
from config.constants import FIT_CAVEAT_FA
from dashboard.components import plots, state, ui


def _g(v, d=6):
    try:
        return "—" if v is None or not np.isfinite(v) else f"{v:.{d}g}"
    except TypeError:
        return str(v)


def render():
    if not state.require_project():
        return
    p = state.project()
    st.header("∑ تحلیل ریاضی و استخراج معادلات")
    if not p.calibrated:
        st.warning("ابتدا محورها را در صفحه «پردازش تصویر» کالیبره کنید.")
        return
    from analysis.derivative_analysis import DERIV_METHODS
    from analysis.model_selection import CRITERIA
    with st.container(border=True):
        st.markdown("**روش‌های تحلیل**")
        c1, c2, c3 = st.columns([3, 1, 1])
        models = c1.multiselect("خانواده‌های مدل", DEFAULT_MODELS, DEFAULT_MODELS, format_func=lambda m: MODELS[m]["label"])
        interp = c2.checkbox("شامل نقاط درون‌یابی", True)
        boot = c3.checkbox("Bootstrap پارامترها", False, help="فاصله اطمینان با Block bootstrap (کندتر)")
        d1, d2, d3 = st.columns(3)
        crit = d1.selectbox("معیار انتخاب مدل", list(CRITERIA), format_func=lambda k: CRITERIA[k])
        dm_ = d2.selectbox("روش مشتق‌گیری", list(DERIV_METHODS), format_func=lambda k: DERIV_METHODS[k])
        sw = d3.slider("پنجره هموارسازی", 1, 21, 5, 2)
    if st.button("▶️ اجرای تحلیل ریاضی و آماری", type="primary"):
        bar = st.progress(0.0)
        try:
            analyze_project(p, models, interp, boot, progress=lambda f, m: bar.progress(min(1.0, f), text=m),
                            criterion=crit, deriv_method=dm_, smooth_window=sw)
            state.save("analysis"); bar.progress(1.0, text="پایان"); st.rerun()
        except Exception as e:  # noqa: BLE001
            st.error(f"خطا در تحلیل: {e}")
    m = p.analysis.get("math")
    if not m:
        st.info("تحلیل هنوز اجرا نشده است.")
        return
    st.warning(FIT_CAVEAT_FA)
    S = {sid: r for sid, r in m["series"].items() if "error" not in r}
    if not S:
        st.error("هیچ سری قابل تحلیلی وجود ندارد.")
        return
    sid = st.selectbox("سری", list(S), format_func=lambda i: S[i]["name"])
    r = S[sid]
    s = p.series_by_id(sid)
    if r.get("warning"):
        st.warning(r["warning"])
    ranked = r["fits"]["ranked"]
    tabs = st.tabs(["معادلات و برازش", "مشتق", "انتگرال", "نقاط بحرانی و روند", "مدل سفارشی"])
    with tabs[0]:
        df = pd.DataFrame([{"مدل": f["label"] + (" ★" if f["model"] == r["fits"]["best"] else ""), "k": f["metrics"]["k"],
                            "R²": f["metrics"]["R2"], "adj R²": f["metrics"]["adj_R2"], "RMSE": f["metrics"]["RMSE"],
                            "MAE": f["metrics"]["MAE"], "MAPE%": f["metrics"].get("MAPE_%"), "AIC": f["metrics"]["AIC"],
                            "AICc": f["metrics"]["AICc"], "BIC": f["metrics"]["BIC"], "ΔAICc": f["metrics"].get("delta_AICc"),
                            "CV-RMSE": f["metrics"].get("CV_RMSE"), "DW": f["metrics"].get("Durbin_Watson")} for f in ranked])
        st.dataframe(df, use_container_width=True, hide_index=True)
        if r["fits"].get("failed"):
            st.caption("مدل‌های ناموفق: " + "، ".join(f"{f['label']} ({f['message']})" for f in r["fits"]["failed"]))
        st.info(r["fits"].get("selection_reason") or "")
        sel = st.multiselect("مقایسه مدل‌ها روی نمودار", [f["model"] for f in ranked], [r["fits"]["best"]] if r["fits"]["best"] else [],
                             format_func=lambda k: MODELS[k]["label"])
        d = clean_xy(s, interp)
        xe = np.linspace(d["x"].min(), d["x"].max(), 500)
        palette = ["#000000", "#F04438", "#12B76A", "#7A5AF8", "#F79009"]
        fits = {MODELS[k]["label"]: (xe, evaluate_fit(next(f for f in ranked if f["model"] == k), xe), palette[i % 5]) for i, k in enumerate(sel)}
        st.plotly_chart(plots.data_figure(p, "markers", fits, 460), use_container_width=True)
        for k in sel:
            f = next(f for f in ranked if f["model"] == k)
            with st.expander(f"📐 {f['label']} — R²={_g(f['metrics']['R2'], 6)}", expanded=(k == r["fits"]["best"])):
                st.latex(f["latex"])
                st.code(f["equation"], language=None)
                st.code(f"# Python\nimport numpy as np\nf = {f['python']}", language="python")
                st.code(f"' Excel (x in A2)\n{f['excel']}", language=None)
                st.dataframe(pd.DataFrame([{"پارامتر": n, "مقدار": v, "SE": f["param_se"].get(n),
                                            "CI95 پایین": (f["ci95"].get(n) or [None])[0], "CI95 بالا": (f["ci95"].get(n) or [None, None])[1]}
                                           for n, v in f["params"].items()]), hide_index=True, use_container_width=True)
                st.caption(f"روش: {f['method']} — n={f['n_points']} — محدوده اعتبار x∈[{_g(f['domain'][0])}, {_g(f['domain'][1])}]")
                for w in f["warnings"]:
                    st.warning(w)
                res = d["y"] - evaluate_fit(f, d["x"])
                st.plotly_chart(plots.simple_line(d["x"], res, "residual", s.color, 220, "x", "residual"), use_container_width=True)
        bs = r["fits"].get("bootstrap")
        if bs and "ci95" in bs:
            st.markdown(f"**{bs['method']}**")
            st.json(bs["ci95"])
        pw = r["fits"].get("piecewise") or {}
        if pw.get("equation"):
            st.markdown(f"**مدل چندبخشی خطی:** `{pw['equation']}` — R²={_g(pw['metrics']['R2'])}، نقاط شکست: "
                        + ", ".join(_g(b, 5) for b in pw["breakpoints"]))
        sp = r["fits"].get("spline", {})
        if sp.get("x"):
            st.caption(f"Spline: {sp['method']} — RMSE={_g(sp['metrics']['RMSE'])} — {sp['note']}")
    with tabs[1]:
        der = r["derivatives"]
        if "x" in der:
            c1, c2 = st.columns(2)
            c1.plotly_chart(plots.simple_line(der["x"], der["dy_dx"], "dy/dx", s.color, 320, "x", "dy/dx"), use_container_width=True)
            c2.plotly_chart(plots.simple_line(der["x"], der["d2y_dx2"], "d²y/dx²", s.color, 320, "x", "d²y/dx²"), use_container_width=True)
            k = st.columns(4)
            ui.kpi(k[0], "بیشترین شیب", _g(der["max_slope"]["value"], 4))
            ui.kpi(k[1], "x بیشترین شیب", _g(der["max_slope"]["x"], 4))
            ui.kpi(k[2], "کمترین شیب", _g(der["min_slope"]["value"], 4))
            ui.kpi(k[3], "شیب اولیه", _g(der["initial_slope"], 4))
            st.caption(der["method"] + " — " + der["limitations"])
            st.dataframe(pd.DataFrame(r["slope_segments"]), use_container_width=True, hide_index=True)
    with tabs[2]:
        it = r["integral"]
        k = st.columns(4)
        ui.kpi(k[0], "∫ ذوزنقه‌ای", _g(it.get("trapezoidal"), 6))
        ui.kpi(k[1], "∫ سیمپسون", _g(it.get("simpson"), 6))
        ui.kpi(k[2], "∫|y|", _g(it.get("abs_area"), 6))
        ui.kpi(k[3], "اختلاف دو روش", _g(it.get("method_discrepancy"), 3))
        st.caption(it.get("method", "") + " — " + it.get("units_note", ""))
        d = clean_xy(s, interp)
        a, b = st.slider("بازه انتگرال", float(d["x"].min()), float(d["x"].max()), (float(d["x"].min()), float(d["x"].max())))
        it2 = integrals(d["x"], d["y"], a, b)
        if "error" not in it2:
            st.success(f"∫ از {_g(a, 5)} تا {_g(b, 5)} = {_g(it2['trapezoidal'])} (ذوزنقه‌ای) | {_g(it2['simpson'])} (سیمپسون)")
            st.plotly_chart(plots.simple_line(it2["cumulative_x"], it2["cumulative"], "cumulative", s.color, 280, "x", "∫ y dx"),
                            use_container_width=True)
    with tabs[3]:
        e = r["extrema"]
        rows = [["شروع", e["start"]["x"], e["start"]["y"]], ["پایان", e["end"]["x"], e["end"]["y"]],
                ["بیشینه سراسری", e["global_max"]["x"], e["global_max"]["y"]], ["کمینه سراسری", e["global_min"]["x"], e["global_min"]["y"]]]
        rows += [["بیشینه محلی", q["x"], q["y"]] for q in e["local_maxima"]] + [["کمینه محلی", q["x"], q["y"]] for q in e["local_minima"]]
        rows += [["نقطه عطف (تقریبی)", q["x"], q["y"]] for q in r["derivatives"].get("inflection_points", [])]
        rows += [["عبور از صفر", z, 0.0] for z in r["zero_crossings"]]
        st.dataframe(pd.DataFrame(rows, columns=["نوع", "x", "y"]), use_container_width=True, hide_index=True)
        st.markdown(f"**یکنوایی:** {r['derivatives'].get('monotonicity')} — **سهم محدب:** {r['derivatives'].get('convex_fraction', 0):.0%} — "
                    f"**سهم مقعر:** {r['derivatives'].get('concave_fraction', 0):.0%}")
        if r["plateaus"]:
            st.markdown("**ناحیه‌های تخت (Plateau):**")
            st.dataframe(pd.DataFrame(r["plateaus"]), hide_index=True)
    with tabs[4]:
        st.caption("مدل دلخواه با متغیر x و پارامترهای نام‌گذاری‌شده؛ توابع مجاز: exp, log, log10, sqrt, sin, cos, tan, tanh, abs, arctan")
        expr = st.text_input("عبارت", "a*x**n/(b**n + x**n)")
        pn = st.text_input("نام پارامترها (با کاما)", "a,b,n")
        p0 = st.text_input("مقادیر اولیه (با کاما، اختیاری)", "")
        if st.button("برازش مدل سفارشی"):
            try:
                d = clean_xy(s, interp)
                names = [t.strip() for t in pn.split(",") if t.strip()]
                init = [float(t) for t in p0.split(",")] if p0.strip() else None
                fr = fit_to_dict(fit_custom(expr, names, d["x"], d["y"], init))
                r.setdefault("custom_fits", []).append(fr)
                p.add_log("analysis", f"Custom model fitted to {s.name}: {expr}")
                state.save("custom fit")
                st.success(f"{fr['equation']} — R²={_g(fr['metrics']['R2'])}, RMSE={_g(fr['metrics']['RMSE'])}")
                st.json(fr["params"])
            except Exception as ex:  # noqa: BLE001
                st.error(f"خطا: {ex}")
