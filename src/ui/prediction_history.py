"""Page 7: Prediction History & Live Historical Accuracy Verification."""

import pandas as pd
import streamlit as st

from src.charts import plot_verified_accuracy_timeline
from src.database import clear_all_predictions, get_analysis_runs_df, get_predictions_df
from src.ui.styles import render_section_header
from src.verification import verify_pending_predictions


def render_prediction_history_page() -> None:
    render_section_header(
        "Prediction History & Historical Verification",
        "Every forecast saved to SQLite can be verified automatically against actual market closing prices once the target date arrives.",
    )

    df_all = get_predictions_df(limit=2000)

    # Top Action Bar
    a1, a2, a3 = st.columns([1.8, 1.4, 1.0])
    with a1:
        if st.button("🔄 Verify Pending Predictions vs Actual Prices", type="primary", width="stretch"):
            with st.spinner("Checking due predictions against live Yahoo Finance closing prices..."):
                res = verify_pending_predictions()
            if res["verified"] > 0:
                st.success(f"Verified **{res['verified']}** predictions! ({res['still_pending']} still awaiting future market close.)")
                st.rerun()
            elif res["checked"] == 0:
                st.info("No pending predictions found in the database yet.")
            else:
                st.info(f"Checked **{res['checked']}** pending predictions — all target dates are still in the future or market data is not yet settled.")
    with a2:
        if not df_all.empty:
            st.download_button(
                "📥 Export History (CSV)",
                data=df_all.to_csv(index=False).encode("utf-8"),
                file_name="stockai_prediction_history.csv",
                mime="text/csv",
                width="stretch",
            )
    with a3:
        if not df_all.empty:
            with st.popover("🗑 Clear DB"):
                st.warning("This deletes all logged predictions permanently.")
                if st.button("Confirm Delete All", type="primary"):
                    clear_all_predictions()
                    st.rerun()

    if df_all.empty:
        st.info(
            "No predictions logged yet. Run a forecast on **AI Prediction** (with *Auto-save to History DB* enabled) "
            "to begin tracking real-world accuracy over time."
        )
        return

    # KPI Summary
    df_verified = df_all[df_all["status"] == "VERIFIED"].copy()
    pending_cnt = int((df_all["status"] == "PENDING").sum())
    verified_cnt = len(df_verified)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Logged", f"{len(df_all):,}")
    k2.metric("Pending Future Close", f"{pending_cnt:,}")
    k3.metric("Verified vs Actual", f"{verified_cnt:,}")
    if verified_cnt > 0:
        avg_mape = float(df_verified["pct_error"].mean())
        dir_acc = float(df_verified["direction_correct"].mean() * 100.0)
        k4.metric("Realized MAPE / DA", f"{avg_mape:.2f}%", f"{dir_acc:.1f}% directional accuracy")
    else:
        k4.metric("Realized MAPE", "Pending", "Awaiting target dates")

    # Filters
    f1, f2, f3 = st.columns([1.4, 1.2, 1.4])
    symbols = ["ALL"] + sorted(df_all["yf_symbol"].dropna().unique().tolist())
    models = ["ALL"] + sorted(df_all["model_name"].dropna().unique().tolist())
    with f1:
        sel_sym = st.selectbox("Filter Symbol", options=symbols)
    with f2:
        sel_status = st.selectbox("Filter Status", options=["ALL", "PENDING", "VERIFIED"])
    with f3:
        sel_model = st.selectbox("Filter Model", options=models)

    df_view = df_all.copy()
    if sel_sym != "ALL":
        df_view = df_view[df_view["yf_symbol"] == sel_sym]
    if sel_status != "ALL":
        df_view = df_view[df_view["status"] == sel_status]
    if sel_model != "ALL":
        df_view = df_view[df_view["model_name"] == sel_model]

    tab_log, tab_ver, tab_runs = st.tabs([
        "📋 Logged Predictions",
        "📈 Verified Accuracy Over Time",
        "🗂 Analysis Runs",
    ])

    with tab_log:
        cols_show = [
            "prediction_date", "target_date", "yf_symbol", "exchange", "horizon_days",
            "model_name", "base_close", "predicted_price", "predicted_return_pct",
            "actual_price", "abs_error", "pct_error", "direction_correct", "status",
        ]
        cols_show = [c for c in cols_show if c in df_view.columns]
        st.dataframe(df_view[cols_show].head(300), width="stretch", hide_index=True)

    with tab_ver:
        if df_verified.empty:
            st.info(
                "No predictions have reached their target date and been verified yet. "
                "Once target trading dates close, click **Verify Pending Predictions vs Actual Prices** above."
            )
        else:
            st.plotly_chart(plot_verified_accuracy_timeline(df_verified), width="stretch")
            st.markdown("#### Model-by-Model Realized Accuracy")
            agg = (
                df_verified.groupby("model_name")
                .agg(
                    Verified_Count=("id", "count"),
                    Avg_Abs_Error=("abs_error", "mean"),
                    Avg_MAPE_Pct=("pct_error", "mean"),
                    Dir_Accuracy_Pct=("direction_correct", lambda s: float(s.mean() * 100.0)),
                )
                .sort_values("Avg_MAPE_Pct")
                .reset_index()
            )
            st.dataframe(agg, width="stretch", hide_index=True)

    with tab_runs:
        runs_df = get_analysis_runs_df(limit=50)
        if runs_df.empty:
            st.info("No saved analysis runs.")
        else:
            st.dataframe(runs_df, width="stretch", hide_index=True)
