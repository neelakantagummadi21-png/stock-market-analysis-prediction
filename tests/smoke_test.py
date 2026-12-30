"""End-to-end smoke test for Universal AI Stock Analysis & Prediction System."""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import ALL_BASE_MODELS
from src.data_collector import fetch_historical_data, fetch_stock_info
from src.database import get_predictions_df, init_db
from src.pipeline import log_run_predictions_to_db, run_full_forecast_pipeline
from src.stock_identifier import identify_stock
from src.charts import (
    plot_backtest_comparison,
    plot_candlestick_chart,
    plot_dl_loss_curves,
    plot_ensemble_weights,
    plot_forecast_fan_chart,
    plot_horizon_model_bars,
    plot_metric_bars,
    plot_residuals_histogram,
    plot_rsi_macd,
)

def main():
    init_db()
    print("1. Identifying NVDA & RELIANCE...")
    nvda = identify_stock("NVIDIA", exchange="AUTO", use_online_fallback=False)
    rel = identify_stock("Reliance", exchange="NSE", use_online_fallback=False)
    print("   NVDA ->", nvda["yf_symbol"], nvda["exchange"])
    print("   REL  ->", rel["yf_symbol"], rel["exchange"])

    print("2. Fetching live OHLCV for NVDA (3y)...")
    t0 = time.time()
    df_nvda = fetch_historical_data("NVDA", period="3y")
    info_nvda = fetch_stock_info("NVDA")
    nvda["currency"] = info_nvda.get("currency", "USD")
    nvda["name"] = info_nvda.get("name", "NVIDIA")
    print(f"   Fetched {len(df_nvda)} rows in {time.time() - t0:.1f}s (latest: {df_nvda.index[-1].date()}, close={df_nvda['Close'].iloc[-1]:.2f})")

    print("3. Fetching live OHLCV for RELIANCE.NS (2y)...")
    df_rel = fetch_historical_data("RELIANCE.NS", period="2y")
    print(f"   Fetched {len(df_rel)} rows (latest: {df_rel.index[-1].date()}, close={df_rel['Close'].iloc[-1]:.2f})")

    print("4. Running full AI pipeline on NVDA (Fast preset)...")
    t1 = time.time()
    run_out = run_full_forecast_pipeline(
        df_raw=df_nvda,
        stock_meta=nvda,
        selected_models=ALL_BASE_MODELS,
        preset="Fast",
        primary_ensemble="Ensemble (Weighted)",
        period="3y",
        progress_cb=lambda frac, msg: print(f"   [{int(frac*100):3d}%] {msg}"),
    )
    print(f"   Pipeline completed in {time.time() - t1:.1f}s")
    print(f"   Base models succeeded: {len(run_out['base_model_names'])} -> {run_out['base_model_names']}")
    if run_out["failed_models"]:
        print(f"   Failed/Skipped models: {run_out['failed_models']}")

    print("\n5. Ensemble Forecasts:")
    ens = run_out["all_results"][run_out["primary_ensemble"]]
    for h in run_out["horizons"]:
        u = ens["extra"]["uncertainty"][h]
        print(
            f"   {h:2d}D ({run_out['horizon_dates'][h]}): ${ens['future_prices'][h]:,.2f} "
            f"({ens['future_returns_pct'][h]:+.2f}%) | 90% CI: [${u['lower_90']:,.2f}, ${u['upper_90']:,.2f}]"
        )

    print("\n6. Top Models (5D Evaluation):")
    print(run_out["evaluation"]["metrics_by_horizon"][5][["Rank", "Model", "MAE", "RMSE", "MAPE (%)", "Dir. Acc. (%)"]].to_string(index=False))

    print("\n7. AI Financial Analyst Headline:", run_out["analyst_report"]["stance"])
    print("   Summary:", run_out["analyst_report"]["executive_summary"][:220], "...")

    print("\n8. Testing all Plotly charts build without errors...")
    _ = plot_candlestick_chart(run_out["df_ind"].tail(120), "NVDA", "USD")
    _ = plot_rsi_macd(run_out["df_ind"].tail(120))
    _ = plot_forecast_fan_chart(run_out["df_clean"], run_out, selected_models=["ARIMA", "LSTM"])
    _ = plot_backtest_comparison(run_out["all_results"], [run_out["primary_ensemble"], "LSTM"], 5, "USD")
    _ = plot_horizon_model_bars(run_out["all_results"], 5, run_out["last_close"], "USD")
    _ = plot_metric_bars(run_out["evaluation"]["metrics_by_horizon"][5], "RMSE", "RMSE")
    _ = plot_ensemble_weights(ens["extra"]["weights_by_horizon"][5], 5)
    _ = plot_dl_loss_curves(run_out["all_results"])
    _ = plot_residuals_histogram(ens["test_actual"][5], ens["test_preds"][5], run_out["primary_ensemble"], "USD")
    print("   All 9 Plotly chart functions OK!")

    print("\n9. Testing SQLite save/query (without polluting prod DB? Actually logs cleanly — check count):")
    n_saved = log_run_predictions_to_db(run_out, models_to_save=[run_out["primary_ensemble"]])
    df_db = get_predictions_df(limit=10)
    print(f"   Saved {n_saved} rows; latest DB rows={len(df_db)}")

    print("\nALL SMOKE TESTS PASSED!")


if __name__ == "__main__":
    main()
