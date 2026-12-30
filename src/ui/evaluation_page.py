"""Page 6: Performance Evaluation — MAE, RMSE, MAPE, Directional Accuracy, R², Residual Analysis & Leaderboard."""

import streamlit as st

from src.charts import plot_metric_bars, plot_residuals_histogram
from src.config import HORIZON_LABELS
from src.stock_identifier import format_price
from src.ui.styles import render_section_header


def render_evaluation_page() -> None:
    run_out = st.session_state.get("last_run")
    if not run_out:
        st.info("No evaluation metrics yet. Run a forecast on **AI Prediction** to benchmark all models on unseen test data.")
        if st.button("Go to AI Prediction →", type="primary"):
            st.session_state["active_page"] = "AI Prediction"
            st.rerun()
        return

    evaluation = run_out["evaluation"]
    all_results = run_out["all_results"]
    horizons = run_out["horizons"]
    curr = run_out["currency"]
    sym = run_out["stock_meta"]["yf_symbol"]

    render_section_header(
        f"{sym} — Statistical Performance Evaluation",
        "All metrics computed strictly on the held-out chronological test split (real price scale), benchmarked against a Naive Random Walk baseline.",
    )

    h = st.radio(
        "Evaluation Horizon",
        options=horizons,
        format_func=lambda x: HORIZON_LABELS[x],
        horizontal=True,
    )

    df_h = evaluation["metrics_by_horizon"][h]
    best_model = evaluation["best_model_by_horizon"][h]
    best_row = df_h[df_h["Model"] == best_model].iloc[0]
    naive_row = df_h[df_h["Model"] == "Naive Baseline"].iloc[0] if "Naive Baseline" in df_h["Model"].values else None

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric(f"Best AI Model ({h}D)", best_model)
    k2.metric("Best MAE", format_price(best_row["MAE"], curr))
    k3.metric("Best RMSE", format_price(best_row["RMSE"], curr))
    k4.metric("Best MAPE", f"{best_row['MAPE (%)']:.2f}%")
    k5.metric("Dir. Accuracy", f"{best_row['Dir. Acc. (%)']:.1f}%", f"vs {naive_row['RMSE']:,.2f} naive RMSE" if naive_row is not None else "")

    st.markdown("#### Full Metrics Table (Sorted by RMSE)")
    st.dataframe(
        df_h.style.format(
            {
                "MAE": "{:,.2f}",
                "RMSE": "{:,.2f}",
                "MAPE (%)": "{:.2f}%",
                "Dir. Acc. (%)": "{:.1f}%",
                "R²": "{:.4f}",
                "Mean Bias": "{:+,.2f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    # Interactive metric comparison charts
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            plot_metric_bars(df_h, "RMSE", f"RMSE Comparison ({h}D — Lower is Better)", lower_is_better=True),
            width="stretch",
        )
    with c2:
        st.plotly_chart(
            plot_metric_bars(df_h, "MAPE (%)", f"MAPE % Comparison ({h}D — Lower is Better)", lower_is_better=True),
            width="stretch",
        )

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(
            plot_metric_bars(df_h, "Dir. Acc. (%)", f"Directional Accuracy ({h}D — Higher is Better)", lower_is_better=False),
            width="stretch",
        )
    with c4:
        st.plotly_chart(
            plot_metric_bars(df_h, "MAE", f"MAE Comparison ({h}D — Lower is Better)", lower_is_better=True),
            width="stretch",
        )

    st.markdown("---")

    # Residual diagnostics + overall leaderboard
    r_col, l_col = st.columns([1.2, 1.0])
    with r_col:
        sel_m = st.selectbox(
            "Inspect Error Residuals for Model",
            options=list(all_results.keys()),
            index=list(all_results.keys()).index(run_out["primary_ensemble"])
            if run_out["primary_ensemble"] in all_results else 0,
        )
        res = all_results[sel_m]
        st.plotly_chart(
            plot_residuals_histogram(res["test_actual"][h], res["test_preds"][h], sel_m, currency=curr),
            width="stretch",
        )
    with l_col:
        st.markdown("#### Overall Multi-Horizon Leaderboard")
        st.caption("Ranked by mean RMSE position across all horizons (1D, 5D, 10D, 30D).")
        lb = evaluation["overall_leaderboard"]
        st.dataframe(
            lb.style.format(
                {
                    "Avg Rank": "{:.2f}",
                    "Avg MAPE (%)": "{:.2f}%",
                    "Avg Dir. Acc. (%)": "{:.1f}%",
                }
            ),
            width="stretch",
            hide_index=True,
        )
