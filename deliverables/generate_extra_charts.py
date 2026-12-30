"""Generate extra real data-driven charts (RELIANCE.NS NSE case study, DL loss, feature importance, residuals, ER diagram)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "deliverables" / "assets"

from src.config import ALL_BASE_MODELS
from src.data_collector import fetch_historical_data, fetch_stock_info
from src.models.ml_models import HAS_LGBM, HAS_XGB
from src.pipeline import run_full_forecast_pipeline
from src.preprocessing import clean_ohlcv_data
from src.stock_identifier import identify_stock

NAVY, INDIGO, CYAN, EMERALD, AMBER, ROSE, PURPLE, GRAY, BORDER = (
    "#0F172A", "#4F46E5", "#0284C7", "#059669", "#D97706", "#E11D48", "#7C3AED", "#64748B", "#CBD5E1"
)


def make_er_diagram():
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=220)
    ax.set_xlim(0, 100); ax.set_ylim(0, 46); ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.text(50, 43, "SQLite Database Entity-Relationship (ER) Schema", ha="center", fontsize=13.5, fontweight="bold", color=NAVY)

    tables = [
        (3, 6, 26, 32, "predictions", [
            "PK  id (INTEGER)",
            "FK  run_id (TEXT)",
            "    prediction_date",
            "    target_date",
            "    yf_symbol",
            "    horizon_days",
            "    model_name",
            "    base_close",
            "    predicted_price",
            "    lower_bound / upper_bound",
            "    actual_price (VERIFIED)",
            "    abs_error / pct_error",
            "    direction_correct",
            "    status (PENDING|VERIFIED)",
        ], INDIGO),
        (36, 16, 26, 22, "analysis_runs", [
            "PK  run_id (TEXT)",
            "    created_at",
            "    yf_symbol",
            "    exchange / currency",
            "    period / preset",
            "    ensemble_method",
            "    best_model",
            "    metrics_json",
            "    analyst_summary",
        ], CYAN),
        (69, 22, 27, 16, "watchlist", [
            "PK  yf_symbol (TEXT)",
            "    company_name",
            "    symbol / exchange",
            "    sector / region",
            "    added_at",
            "    notes",
        ], EMERALD),
        (69, 5, 27, 13, "search_history", [
            "PK  id (INTEGER)",
            "    yf_symbol",
            "    company_name",
            "    exchange",
            "    searched_at",
        ], AMBER),
    ]
    for x, y, w, h, title, fields, col in tables:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8", facecolor="#F8FAFC", edgecolor=col, lw=1.6))
        ax.add_patch(FancyBboxPatch((x, y + h - 4.2), w, 4.2, boxstyle="round,pad=0.05,rounding_size=0.6", facecolor=col, edgecolor=col, lw=0.8))
        ax.text(x + w / 2, y + h - 2.1, title, ha="center", va="center", color="white", fontsize=9.2, fontweight="bold")
        for idx, f in enumerate(fields):
            ax.text(x + 1.0, y + h - 6.2 - idx * 1.9, f, fontsize=6.6, color=NAVY, family="DejaVu Sans Mono")

    # FK arrow predictions.run_id -> analysis_runs.run_id
    ax.add_patch(FancyArrowPatch((29, 32), (36, 32), arrowstyle="-|>,head_length=5,head_width=3.5", color=INDIGO, lw=1.6))
    ax.text(32.5, 33.4, "N : 1", ha="center", fontsize=7.5, color=INDIGO, fontweight="bold")

    ax.text(50, 1.8, "Local SQLite3 Database (data/stock_ai.db) — Auto-created on startup with default watchlist seeding", ha="center", fontsize=7.6, color=GRAY, style="italic")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig_er_schema.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_indian_case_study_and_diagnostics():
    print("Running Indian market case study: RELIANCE.NS (3Y)...")
    rel_meta = identify_stock("RELIANCE", exchange="NSE", use_online_fallback=False)
    info = fetch_stock_info("RELIANCE.NS")
    rel_meta["name"] = info.get("name", "Reliance Industries Limited")
    rel_meta["currency"] = "INR"

    df_rel = fetch_historical_data("RELIANCE.NS", period="3y")
    avail = [m for m in ALL_BASE_MODELS if not (m == "XGBoost" and not HAS_XGB) and not (m == "LightGBM" and not HAS_LGBM)]
    ro = run_full_forecast_pipeline(df_rel, rel_meta, selected_models=avail, preset="Fast", primary_ensemble="Ensemble (Weighted)", period="3y")

    # 1. RELIANCE.NS Indicators (Price + SMA20/50/200 + RSI)
    sub = ro["df_ind"].tail(252)
    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(10.5, 5.4), dpi=220, sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0], "hspace": 0.12})
    ax0.plot(sub.index, sub["Close"], color=NAVY, lw=1.6, label="Close (INR)")
    ax0.plot(sub.index, sub["SMA_20"], color=CYAN, lw=1.2, label="SMA 20")
    ax0.plot(sub.index, sub["SMA_50"], color=AMBER, lw=1.2, label="SMA 50")
    ax0.plot(sub.index, sub["SMA_200"], color=ROSE, lw=1.2, ls="--", label="SMA 200")
    ax0.fill_between(sub.index, sub["BB_Lower"], sub["BB_Upper"], color=EMERALD, alpha=0.09, label="Bollinger Bands")
    ax0.set_title("Indian Market Case Study — Reliance Industries (RELIANCE.NS, Last 252 Sessions)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax0.set_ylabel("Price (₹)")
    ax0.legend(loc="upper left", fontsize=7.5, ncol=5)
    ax0.grid(alpha=0.32, ls="--")
    ax1.plot(sub.index, sub["RSI_14"], color=EMERALD, lw=1.3, label="RSI (14)")
    ax1.axhline(70, color=ROSE, ls="--", lw=0.9)
    ax1.axhline(30, color=EMERALD, ls="--", lw=0.9)
    ax1.set_ylim(10, 90); ax1.set_ylabel("RSI"); ax1.grid(alpha=0.32, ls="--"); ax1.legend(loc="upper left", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(OUT / "fig_reliance_eda.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 2. RELIANCE.NS Actual vs Predicted (5D)
    all_res = ro["all_results"]
    p_models = [m for m in ["Ensemble (Weighted)", "Transformer", "LSTM", "ARIMA"] if m in all_res]
    mlen = min(len(all_res[m]["test_actual"][5]) for m in p_models)
    dates_t = all_res[p_models[0]]["test_dates"][5][-mlen:]
    act_t = all_res[p_models[0]]["test_actual"][5][-mlen:]
    fig, ax = plt.subplots(figsize=(10.5, 4.3), dpi=220)
    ax.plot(dates_t, act_t, color=NAVY, lw=2.2, label="Actual Close (₹)")
    pal = {"Ensemble (Weighted)": ROSE, "Transformer": AMBER, "LSTM": INDIGO, "ARIMA": CYAN}
    for m in p_models:
        ax.plot(dates_t, all_res[m]["test_preds"][5][-mlen:], color=pal[m], lw=1.5, ls="-" if m == "Ensemble (Weighted)" else "--", label=m)
    ax.set_title("Actual vs Predicted — RELIANCE.NS Unseen Test Set (5-Trading-Day Horizon)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax.set_ylabel("Price (₹)"); ax.set_xlabel("Target Trading Date"); ax.legend(ncol=3, fontsize=8.3); ax.grid(alpha=0.35, ls="--")
    fig.tight_layout()
    fig.savefig(OUT / "fig_reliance_actual_vs_pred.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 3. Deep Learning Validation Loss Convergence (from real RELIANCE.NS run)
    fig, ax = plt.subplots(figsize=(9.5, 4.0), dpi=220)
    dl_pal = {"LSTM": INDIGO, "GRU": PURPLE, "BiLSTM": CYAN, "CNN-LSTM": ROSE, "Transformer": AMBER}
    for name, res in all_res.items():
        if res["family"] == "Deep Learning":
            vl = res["extra"].get("val_losses", [])
            if vl:
                ax.plot(range(1, len(vl) + 1), vl, lw=2.0, color=dl_pal.get(name, GRAY), label=f"{name} (best={res['extra']['best_val_loss']:.5f})")
    ax.set_title("Deep Learning Validation Loss Convergence (Huber Loss, RELIANCE.NS)", fontsize=11.2, fontweight="bold", color=NAVY)
    ax.set_xlabel("Epoch"); ax.set_ylabel("Validation Huber Loss"); ax.legend(fontsize=8); ax.grid(alpha=0.35, ls="--")
    fig.tight_layout()
    fig.savefig(OUT / "fig_dl_loss_real.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 4. Feature Importance (Random Forest) & Ensemble Weights
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=220)
    imps = all_res["Random Forest"]["extra"].get("feature_importances", {})
    top_f = sorted(imps.items(), key=lambda kv: kv[1], reverse=True)[:12]
    ax_l.barh([k for k, _ in top_f], [v * 100 for _, v in top_f], color=CYAN, alpha=0.88)
    ax_l.invert_yaxis()
    ax_l.set_title("Top 12 Features (Random Forest, 5D)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_l.set_xlabel("Relative Importance (%)"); ax_l.grid(axis="x", alpha=0.3, ls="--")

    wts = all_res["Ensemble (Weighted)"]["extra"]["weights_by_horizon"][5]
    top_w = sorted(wts.items(), key=lambda kv: kv[1], reverse=True)
    ax_r.barh([k for k, _ in top_w], [v * 100 for _, v in top_w], color=ROSE, alpha=0.85)
    ax_r.invert_yaxis()
    ax_r.set_title("Inverse-RMSE Ensemble Weights (5D)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_r.set_xlabel("Weight (%)"); ax_r.grid(axis="x", alpha=0.3, ls="--")
    fig.suptitle("Model Interpretability & Ensemble Weighting — RELIANCE.NS (NSE)", fontsize=11.6, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(OUT / "fig_feature_and_weights.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 5. Residual Error Distribution (Ensemble 5D)
    ens_res = all_res["Ensemble (Weighted)"]
    resid = np.asarray(ens_res["test_preds"][5]) - np.asarray(ens_res["test_actual"][5])
    fig, ax = plt.subplots(figsize=(8.8, 3.8), dpi=220)
    ax.hist(resid, bins=24, color=INDIGO, alpha=0.8, edgecolor="white")
    ax.axvline(0, color=EMERALD, ls="--", lw=1.6, label="Zero Error")
    ax.axvline(float(np.mean(resid)), color=ROSE, ls="-", lw=1.6, label=f"Mean Bias: ₹{np.mean(resid):+.2f}")
    ax.set_title("Out-of-Sample Residual Error Distribution — RELIANCE.NS Ensemble (5D)", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_xlabel("Prediction Error: Predicted − Actual (₹)"); ax.set_ylabel("Frequency"); ax.legend(fontsize=8.5); ax.grid(alpha=0.3, ls="--")
    fig.tight_layout()
    fig.savefig(OUT / "fig_residuals_real.png", dpi=220, facecolor="white")
    plt.close(fig)

    # Save RELIANCE.NS real results JSON
    ens_unc = ens_res["extra"]["uncertainty"]
    rel_payload = {
        "symbol": "RELIANCE.NS",
        "company_name": rel_meta["name"],
        "exchange": "NSE",
        "currency": "INR",
        "date_range": f"{ro['df_clean'].index[0].strftime('%Y-%m-%d')} to {ro['df_clean'].index[-1].strftime('%Y-%m-%d')}",
        "clean_rows": ro["clean_report"]["clean_rows"],
        "last_date": ro["last_date"],
        "last_close": round(ro["last_close"], 2),
        "split_sizes": ro["split_sizes"],
        "tech_summary": {
            "bias": ro["tech_summary"]["overall_bias"],
            "score": ro["tech_summary"]["score"],
            "rsi": round(ro["tech_summary"]["rsi"], 2),
            "vol_ann_pct": round(ro["tech_summary"]["volatility_annualized_pct"], 2),
        },
        "eval_5d": ro["evaluation"]["metrics_by_horizon"][5].round(3).to_dict(orient="records"),
        "forecasts": {
            str(h): {
                "target_date": ro["horizon_dates"][h],
                "price": round(ens_res["future_prices"][h], 2),
                "ret_pct": round(ens_res["future_returns_pct"][h], 2),
                "lower_90": round(ens_unc[h]["lower_90"], 2),
                "upper_90": round(ens_unc[h]["upper_90"], 2),
            }
            for h in ro["horizons"]
        },
        "analyst_stance": ro["analyst_report"]["stance"],
        "analyst_summary": ro["analyst_report"]["executive_summary"].replace("**", ""),
    }
    (OUT / "real_results_reliance.json").write_text(json.dumps(rel_payload, indent=2), encoding="utf-8")
    print("EXTRA_CHARTS_AND_RELIANCE_JSON_OK")


if __name__ == "__main__":
    make_er_diagram()
    make_indian_case_study_and_diagnostics()
