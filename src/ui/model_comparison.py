"""Page 5: Model Comparison — Head-to-head matchups, Ensemble weights, DL convergence & feature importances."""

import pandas as pd
import streamlit as st

from src.charts import (
    plot_backtest_comparison,
    plot_dl_loss_curves,
    plot_ensemble_weights,
    plot_feature_importances,
    plot_horizon_model_bars,
)
from src.config import HORIZON_LABELS
from src.stock_identifier import format_price
from src.ui.styles import render_section_header


def render_model_comparison_page() -> None:
    run_out = st.session_state.get("last_run")
    if not run_out:
        st.info("No AI forecast run available yet. Open **AI Prediction** and click **Train Models & Generate AI Forecast**.")
        if st.button("Go to AI Prediction →", type="primary"):
            st.session_state["active_page"] = "AI Prediction"
            st.rerun()
        return

    all_results = run_out["all_results"]
    evaluation = run_out["evaluation"]
    horizons = run_out["horizons"]
    curr = run_out["currency"]
    sym = run_out["stock_meta"]["yf_symbol"]
    last_close = run_out["last_close"]

    render_section_header(
        f"{sym} — Multi-Model Comparison Lab",
        "Compare Statistical, Machine Learning, Deep Learning, and Ensemble architectures side-by-side on unseen test data.",
    )

    h = st.radio(
        "Comparison Horizon",
        options=horizons,
        format_func=lambda x: HORIZON_LABELS[x],
        horizontal=True,
    )

    # Preset head-to-head matchups requested in project spec
    matchups = {
        "ARIMA vs XGBoost": ["ARIMA", "XGBoost"],
        "Random Forest vs LSTM": ["Random Forest", "LSTM"],
        "GRU vs Transformer": ["GRU", "Transformer"],
        "Ensemble vs Top Base Models": [run_out["primary_ensemble"], "XGBoost", "LSTM", "Transformer", "ARIMA"],
        "Custom Selection": list(all_results.keys()),
    }

    m_col1, m_col2 = st.columns([1.8, 2.2])
    with m_col1:
        preset_matchup = st.selectbox("Quick Matchup", options=list(matchups.keys()), index=3)
    default_models = [m for m in matchups[preset_matchup] if m in all_results]
    if not default_models:
        default_models = list(all_results.keys())[:4]

    with m_col2:
        chosen = st.multiselect(
            "Models to Overlay",
            options=list(all_results.keys()),
            default=default_models,
        )

    if chosen:
        st.plotly_chart(
            plot_backtest_comparison(all_results, chosen, h, currency=curr),
            width="stretch",
        )

        # Head-to-head scorecard table for chosen models
        df_h = evaluation["metrics_by_horizon"][h]
        sub_df = df_h[df_h["Model"].isin(chosen)].copy()
        sub_df["Future Prediction"] = sub_df["Model"].apply(
            lambda m: f"{format_price(all_results[m]['future_prices'][h], curr)} ({all_results[m]['future_returns_pct'][h]:+.2f}%)"
        )
        st.dataframe(sub_df, width="stretch", hide_index=True)

    st.markdown("---")

    # Future forecast bar chart across ALL models
    st.plotly_chart(
        plot_horizon_model_bars(all_results, h, last_close, currency=curr),
        width="stretch",
    )

    # Tabs for deep architecture diagnostics
    t_ens, t_dl, t_feat, t_arima = st.tabs([
        "⚖️ Ensemble Weights",
        "🧠 Deep Learning Convergence",
        "🌲 ML Feature Importances",
        "📐 ARIMA Diagnostics",
    ])

    with t_ens:
        e1, e2 = st.columns(2)
        for col, ens_name in [(e1, "Ensemble (Weighted)"), (e2, "Ensemble (Meta-Model)")]:
            with col:
                if ens_name in all_results:
                    weights = all_results[ens_name]["extra"].get("weights_by_horizon", {}).get(h, {})
                    if weights:
                        st.plotly_chart(plot_ensemble_weights(weights, h), width="stretch")
                        st.caption(f"Method: {all_results[ens_name]['extra'].get('method', '')}")

    with t_dl:
        has_dl = any(r["family"] == "Deep Learning" for r in all_results.values())
        if has_dl:
            st.plotly_chart(plot_dl_loss_curves(all_results), width="stretch")
            dl_rows = []
            for name, res in all_results.items():
                if res["family"] == "Deep Learning":
                    dl_rows.append(
                        {
                            "Model": name,
                            "Epochs Run": res["extra"].get("epochs_run"),
                            "Best Val Huber Loss": round(res["extra"].get("best_val_loss", 0.0), 6),
                            "Device": res["extra"].get("device", "CPU"),
                        }
                    )
            st.dataframe(pd.DataFrame(dl_rows), width="stretch", hide_index=True)
        else:
            st.info("No Deep Learning models were included in the last run.")

    with t_feat:
        imp_models = [
            name for name, res in all_results.items()
            if res["family"] == "Machine Learning" and res["extra"].get("feature_importances")
        ]
        if imp_models:
            sel_m = st.selectbox("Select ML Model", options=imp_models, index=0)
            imps = all_results[sel_m]["extra"]["feature_importances"]
            st.plotly_chart(plot_feature_importances(imps, sel_m, top_n=15), width="stretch")
        else:
            st.info("Feature importances are available for tree-based and linear ML models (Random Forest, XGBoost, LightGBM, Linear Regression).")

    with t_arima:
        if "ARIMA" in all_results:
            ex = all_results["ARIMA"]["extra"]
            a1, a2, a3 = st.columns(3)
            a1.metric("Selected Order (p,d,q)", str(ex.get("order")))
            a2.metric("AIC Score", f"{ex['aic']:.1f}" if ex.get("aic") is not None else "N/A")
            a3.metric("30D Point Forecast", format_price(all_results["ARIMA"]["future_prices"].get(30), curr))
            st.caption("ARIMA order is selected automatically via AIC strictly on the training split to prevent data leakage.")
        else:
            st.info("ARIMA was not included in the last run.")
