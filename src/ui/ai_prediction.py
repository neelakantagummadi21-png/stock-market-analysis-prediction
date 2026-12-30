"""Page 4: AI Prediction — Multi-Model Training, Ensemble Forecast, Uncertainty Ranges & AI Financial Analyst."""

import pandas as pd
import streamlit as st

from src.charts import plot_forecast_fan_chart, plot_horizon_model_bars
from src.config import ALL_BASE_MODELS, HORIZON_LABELS, HORIZON_SHORT, MODEL_FAMILIES, TRAINING_PRESETS
from src.models.ml_models import HAS_LGBM, HAS_XGB
from src.pipeline import log_run_predictions_to_db, run_full_forecast_pipeline
from src.stock_identifier import format_price
from src.ui.state import load_stock_into_session
from src.ui.styles import render_section_header


def render_ai_prediction_page() -> None:
    active = st.session_state.get("active_stock")
    df_raw = st.session_state.get("df_raw")

    if not active or df_raw is None or df_raw.empty:
        st.info("No stock loaded yet. Choose a stock below or visit **Stock Search**.")
        c1, c2, c3 = st.columns(3)
        if c1.button("Load NVIDIA (NVDA)", type="primary", width="stretch"):
            load_stock_into_session("NVDA", exchange="NASDAQ", period="5y")
            st.rerun()
        if c2.button("Load Reliance Industries (NSE)", width="stretch"):
            load_stock_into_session("RELIANCE", exchange="NSE", period="5y")
            st.rerun()
        if c3.button("Load Infosys (NSE)", width="stretch"):
            load_stock_into_session("INFY", exchange="NSE", period="5y")
            st.rerun()
        return

    sym = active["yf_symbol"]
    curr = active.get("currency", "USD")

    render_section_header(
        f"{active['name']} ({sym} · {active['exchange']}) — AI Multi-Model Price Prediction",
        "Train Statistical (ARIMA), Machine Learning, and Deep Learning models with leak-free chronological splits & Ensemble combination.",
    )

    # Configuration panel
    with st.expander("Model Suite & Training Configuration", expanded=st.session_state.get("last_run") is None):
        cfg1, cfg2, cfg3 = st.columns([2.4, 1.1, 1.3])
        with cfg1:
            missing_pkgs = []
            available_models = []
            for m in ALL_BASE_MODELS:
                if m == "XGBoost" and not HAS_XGB:
                    missing_pkgs.append(("XGBoost", "xgboost"))
                elif m == "LightGBM" and not HAS_LGBM:
                    missing_pkgs.append(("LightGBM", "lightgbm"))
                else:
                    available_models.append(m)

            selected_models = st.multiselect(
                "Select Base Models to Train",
                options=available_models,
                default=available_models,
                help="Models span Statistical, ML, and Deep Learning families. Both Weighted & Meta-Model Ensembles are computed automatically.",
            )
            st.caption(
                " | ".join(
                    f"**{fam}:** {', '.join(ms)}" for fam, ms in MODEL_FAMILIES.items()
                )
            )
            if missing_pkgs:
                hints = ", ".join(f"`pip install {pkg}` ({name})" for name, pkg in missing_pkgs)
                st.caption(f"Optional model(s) not yet installed — run {hints} to enable.")
        with cfg2:
            preset = st.selectbox(
                "Training Depth",
                options=list(TRAINING_PRESETS.keys()),
                index=0,
                help="Fast (15 DL epochs) runs quickly on CPU; Balanced (25) & Deep (45) train longer sequences.",
            )
            p_cfg = TRAINING_PRESETS[preset]
            st.caption(f"{p_cfg['epochs']} epochs · lookback {p_cfg['lookback']}d · hidden {p_cfg['hidden_size']}")
        with cfg3:
            primary_ens = st.selectbox(
                "Primary Ensemble Method",
                options=["Ensemble (Weighted)", "Ensemble (Meta-Model)"],
                index=0,
            )
            auto_save = st.checkbox("Auto-save to History DB", value=True, help="Save forecasts to SQLite for future historical accuracy verification.")

        run_btn = st.button("🚀 Train Models & Generate AI Forecast", type="primary", width="stretch")

    if run_btn:
        if not selected_models:
            st.warning("Please select at least one model.")
            return

        progress_bar = st.progress(0.0, text="Initializing forecasting pipeline...")
        status_placeholder = st.empty()

        def _update(frac: float, msg: str) -> None:
            progress_bar.progress(frac, text=msg)
            status_placeholder.caption(msg)

        try:
            run_out = run_full_forecast_pipeline(
                df_raw=df_raw,
                stock_meta=active,
                selected_models=selected_models,
                preset=preset,
                primary_ensemble=primary_ens,
                period=st.session_state.get("active_period", "5y"),
                progress_cb=_update,
            )
            st.session_state["last_run"] = run_out
            progress_bar.empty()
            status_placeholder.empty()

            if run_out["failed_models"]:
                st.warning(f"Some models were skipped: {run_out['failed_models']}")

            if auto_save:
                saved_n = log_run_predictions_to_db(run_out)
                st.success(f"Completed **{len(run_out['base_model_names'])} base models + 2 ensembles**! Logged **{saved_n}** predictions to SQLite History for future verification.")
            else:
                st.success(f"Completed **{len(run_out['base_model_names'])} base models + 2 ensembles**!")
        except Exception as exc:
            progress_bar.empty()
            st.error(f"Pipeline error: {exc}")
            return

    run_out = st.session_state.get("last_run")
    if not run_out or run_out["stock_meta"]["yf_symbol"] != sym:
        st.info("Click **Train Models & Generate AI Forecast** above to run the full multi-model pipeline.")
        return

    # Display Forecast Results
    ens_name = run_out["primary_ensemble"]
    ens = run_out["all_results"][ens_name]
    uncertainty = ens["extra"].get("uncertainty", {})
    horizons = run_out["horizons"]
    last_close = run_out["last_close"]

    st.markdown(
        f"**Forecast Origin:** `{run_out['last_date']}` · **Last Close:** `{format_price(last_close, curr)}` · "
        f"**Primary Ensemble:** `{ens_name}` · **Split:** Train `{run_out['split_sizes']['train']}` / "
        f"Val `{run_out['split_sizes']['val']}` / Test `{run_out['split_sizes']['test']}` rows"
    )

    # 4 Horizon Forecast Cards
    h_cols = st.columns(len(horizons))
    for col, h in zip(h_cols, horizons):
        pred_p = ens["future_prices"][h]
        pred_r = ens["future_returns_pct"][h]
        u = uncertainty.get(h, {})
        low90 = u.get("lower_90", pred_p * 0.95)
        high90 = u.get("upper_90", pred_p * 1.05)
        with col:
            st.metric(
                HORIZON_LABELS[h],
                format_price(pred_p, curr),
                f"{pred_r:+.2f}%  (target {run_out['horizon_dates'][h]})",
            )
            st.caption(f"90% Range: {format_price(low90, curr)} – {format_price(high90, curr)}")

    # AI Financial Market Analyst Card
    report = run_out["analyst_report"]
    tone_badge = {
        "positive": "badge-green",
        "negative": "badge-red",
        "neutral": "badge-amber",
    }.get(report["stance_tone"], "badge-blue")

    st.markdown(
        f"""
        <div class="analyst-card">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">
                <div style="font-size:1.12rem;font-weight:700;color:#F8FAFC;">🧠 AI Financial Market Analyst</div>
                <div>
                    <span class="badge {tone_badge}">{report['stance'].upper()}</span>
                    <span class="badge badge-blue">VOLATILITY: {report['volatility_level'].upper()}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(report["executive_summary"])
    a_c1, a_c2 = st.columns(2)
    with a_c1:
        st.markdown("**Key Evidence from Models & Technicals**")
        for obs in report["key_observations"]:
            st.markdown(f"- {obs}")
        if report.get("family_notes"):
            st.markdown(f"- **Family Averages (5D):** {' · '.join(report['family_notes'])}")
    with a_c2:
        st.markdown("**Risk Factors & Uncertainty**")
        for rf in report["risk_factors"]:
            st.markdown(f"- {rf}")

    st.markdown(f"<div class='disclaimer-box'>⚠️ {report['disclaimer']}</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Forecast Fan Chart
    fc_c1, fc_c2 = st.columns([3.0, 1.4])
    with fc_c1:
        overlay_models = st.multiselect(
            "Overlay Individual Models on Fan Chart",
            options=[m for m in run_out["all_results"].keys() if m != ens_name],
            default=[m for m in ["ARIMA", "XGBoost", "LSTM", "Transformer"] if m in run_out["all_results"]],
        )
    with fc_c2:
        hist_days = st.slider("Historical Context (Trading Days)", min_value=30, max_value=250, value=90, step=10)

    st.plotly_chart(
        plot_forecast_fan_chart(run_out["df_clean"], run_out, selected_models=overlay_models, lookback_days=hist_days),
        width="stretch",
    )

    # Side-by-side predictions table + bar chart for selected horizon
    selected_h = st.radio(
        "Inspect Individual Model Predictions for Horizon",
        options=horizons,
        format_func=lambda x: HORIZON_LABELS[x],
        horizontal=True,
    )
    st.plotly_chart(
        plot_horizon_model_bars(run_out["all_results"], selected_h, last_close, currency=curr),
        width="stretch",
    )

    # Full predictions matrix table
    st.markdown("#### Complete Multi-Horizon Forecast Matrix")
    table_rows = []
    for m_name, res in run_out["all_results"].items():
        row = {"Model": m_name, "Family": res["family"]}
        for h in horizons:
            p = res["future_prices"][h]
            r = res["future_returns_pct"][h]
            row[HORIZON_SHORT[h]] = f"{format_price(p, curr)} ({r:+.2f}%)"
        table_rows.append(row)
    st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)

    # Save manually button & quick nav
    b1, b2, b3 = st.columns([1.6, 1.4, 1.4])
    with b1:
        if st.button("💾 Save Run to Prediction History DB", width="stretch"):
            n = log_run_predictions_to_db(run_out)
            st.success(f"Saved {n} predictions to SQLite database!")
    with b2:
        if st.button("Compare Models →", width="stretch"):
            st.session_state["active_page"] = "Model Comparison"
            st.rerun()
    with b3:
        if st.button("View Evaluation Metrics →", width="stretch"):
            st.session_state["active_page"] = "Performance Evaluation"
            st.rerun()
