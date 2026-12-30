"""End-to-end AI Forecasting Pipeline orchestrating all 8 modules + Ensemble + AI Analyst."""

import uuid
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

import pandas as pd
from pandas.tseries.offsets import BDay

from src.ai_analyst import generate_analyst_report
from src.config import ALL_BASE_MODELS, HORIZONS, MODEL_FAMILIES, TRAINING_PRESETS
from src.database import save_predictions_batch
from src.evaluation import evaluate_all_models
from src.models.dl_models import run_dl_model
from src.models.ensemble import build_meta_ensemble, build_weighted_ensemble
from src.models.ml_models import run_ml_model
from src.models.statistical_models import run_arima_model
from src.preprocessing import clean_ohlcv_data, prepare_ml_dl_dataset
from src.technical_analysis import add_technical_indicators, analyze_technical_signals


def compute_future_trading_dates(last_date: pd.Timestamp, max_days: int) -> List[pd.Timestamp]:
    """Generate approximate future trading dates (business days) after last_date."""
    return [last_date + BDay(i) for i in range(1, max_days + 1)]


def run_full_forecast_pipeline(
    df_raw: pd.DataFrame,
    stock_meta: Dict[str, Any],
    selected_models: Optional[List[str]] = None,
    preset: str = "Balanced",
    horizons: Optional[List[int]] = None,
    primary_ensemble: str = "Ensemble (Weighted)",
    period: str = "5y",
    progress_cb: Optional[Callable[[float, str], None]] = None,
) -> Dict[str, Any]:
    """Run cleaning, indicators, selected ML/DL/statistical models, ensembles, evaluation, and AI analyst."""
    if horizons is None:
        horizons = list(HORIZONS)
    if not selected_models:
        selected_models = list(ALL_BASE_MODELS)

    preset_cfg = TRAINING_PRESETS.get(preset, TRAINING_PRESETS["Balanced"])
    currency = stock_meta.get("currency", "USD")

    def _emit(frac: float, msg: str) -> None:
        if progress_cb:
            progress_cb(min(1.0, max(0.0, frac)), msg)

    # Step 1: Clean data & compute technical indicators
    _emit(0.05, "Cleaning historical OHLCV data & engineering features...")
    df_clean, clean_report = clean_ohlcv_data(df_raw)
    df_ind = add_technical_indicators(df_clean)
    tech_summary = analyze_technical_signals(df_ind)

    # Step 2: Prepare leak-free splits
    dataset = prepare_ml_dl_dataset(
        df_clean=df_clean,
        horizons=horizons,
        lookback=preset_cfg["lookback"],
    )

    # Step 3: Run selected base models
    base_results: Dict[str, Dict[str, Any]] = {}
    failed_models: Dict[str, str] = {}
    total_models = len(selected_models)

    for idx, model_name in enumerate(selected_models):
        base_frac = 0.12 + 0.72 * (idx / max(1, total_models))
        try:
            if model_name in MODEL_FAMILIES["Statistical"]:
                _emit(base_frac, f"[{idx + 1}/{total_models}] Fitting {model_name}...")
                res = run_arima_model(dataset)
            elif model_name in MODEL_FAMILIES["Machine Learning"]:
                _emit(base_frac, f"[{idx + 1}/{total_models}] Training {model_name}...")
                res = run_ml_model(model_name, dataset)
            elif model_name in MODEL_FAMILIES["Deep Learning"]:
                _emit(base_frac, f"[{idx + 1}/{total_models}] Training {model_name} ({preset_cfg['epochs']} epochs)...")
                res = run_dl_model(
                    model_name,
                    dataset,
                    epochs=preset_cfg["epochs"],
                    hidden_size=preset_cfg["hidden_size"],
                    batch_size=preset_cfg["batch_size"],
                )
            else:
                continue
            base_results[model_name] = res
        except Exception as exc:
            failed_models[model_name] = str(exc)

    if not base_results:
        raise RuntimeError(f"All selected models failed to run: {failed_models}")

    # Step 4: Build Ensembles (both Weighted & Stacked Ridge Meta-Model)
    _emit(0.87, "Combining forecasts with Ensemble & Meta-Model...")
    ens_weighted = build_weighted_ensemble(base_results, horizons, dataset.last_close)
    ens_meta = build_meta_ensemble(base_results, horizons, dataset.last_close)

    all_results: Dict[str, Dict[str, Any]] = dict(base_results)
    all_results[ens_weighted["model_name"]] = ens_weighted
    all_results[ens_meta["model_name"]] = ens_meta

    active_ensemble_name = (
        primary_ensemble if primary_ensemble in all_results else ens_weighted["model_name"]
    )

    # Step 5: Evaluation
    _emit(0.93, "Evaluating MAE, RMSE, MAPE, Directional Accuracy & R²...")
    evaluation = evaluate_all_models(all_results, horizons)

    # Step 6: Deterministic AI Financial Market Analyst
    _emit(0.97, "Generating AI Financial Market Analyst brief...")
    analyst_report = generate_analyst_report(
        stock_meta=stock_meta,
        tech_summary=tech_summary,
        all_results=all_results,
        primary_ensemble_name=active_ensemble_name,
        evaluation=evaluation,
        last_close=dataset.last_close,
        currency=currency,
        horizons=horizons,
    )

    # Step 7: Build future trading date map
    future_dates = compute_future_trading_dates(dataset.last_date, max(horizons))
    horizon_dates = {h: future_dates[h - 1].strftime("%Y-%m-%d") for h in horizons}

    run_id = f"{stock_meta['yf_symbol']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    _emit(1.0, "Complete!")

    return {
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "stock_meta": stock_meta,
        "currency": currency,
        "period": period,
        "preset": preset,
        "horizons": horizons,
        "last_date": dataset.last_date.strftime("%Y-%m-%d"),
        "last_close": dataset.last_close,
        "horizon_dates": horizon_dates,
        "future_dates": future_dates,
        "clean_report": clean_report,
        "df_clean": df_clean,
        "df_ind": df_ind,
        "tech_summary": tech_summary,
        "feature_cols": dataset.feature_cols,
        "all_results": all_results,
        "base_model_names": list(base_results.keys()),
        "failed_models": failed_models,
        "primary_ensemble": active_ensemble_name,
        "evaluation": evaluation,
        "analyst_report": analyst_report,
        "split_sizes": {
            "train": dataset.val_start_pos,
            "val": dataset.test_start_pos - dataset.val_start_pos,
            "test": len(dataset.df_feat) - max(horizons) - dataset.test_start_pos,
            "lookback": dataset.lookback,
        },
    }


def log_run_predictions_to_db(
    run_output: Dict[str, Any],
    models_to_save: Optional[List[str]] = None,
) -> int:
    """Persist predictions from a forecast run into SQLite for future historical verification."""
    stock_meta = run_output["stock_meta"]
    all_results = run_output["all_results"]
    horizons = run_output["horizons"]
    horizon_dates = run_output["horizon_dates"]
    last_close = run_output["last_close"]
    pred_date = run_output["last_date"]
    primary_ens = run_output["primary_ensemble"]
    uncertainty = all_results[primary_ens]["extra"].get("uncertainty", {})

    if not models_to_save:
        models_to_save = list(all_results.keys())

    rows = []
    for m_name in models_to_save:
        if m_name not in all_results:
            continue
        res = all_results[m_name]
        m_unc = res["extra"].get("uncertainty", uncertainty)
        for h in horizons:
            u = m_unc.get(h, {})
            rows.append(
                {
                    "prediction_date": pred_date,
                    "target_date": horizon_dates[h],
                    "yf_symbol": stock_meta["yf_symbol"],
                    "company_name": stock_meta.get("name", ""),
                    "exchange": stock_meta.get("exchange", ""),
                    "currency": run_output["currency"],
                    "horizon_days": h,
                    "model_name": m_name,
                    "base_close": last_close,
                    "predicted_price": res["future_prices"][h],
                    "lower_bound": u.get("lower_90"),
                    "upper_bound": u.get("upper_90"),
                    "predicted_return_pct": res["future_returns_pct"][h],
                    "status": "PENDING",
                    "run_id": run_output["run_id"],
                }
            )

    best_model = run_output["evaluation"]["overall_best"]
    metrics_snapshot = {}
    for h in horizons:
        df_h = run_output["evaluation"]["metrics_by_horizon"][h]
        metrics_snapshot[str(h)] = df_h.head(5).to_dict(orient="records")

    run_meta = {
        "run_id": run_output["run_id"],
        "yf_symbol": stock_meta["yf_symbol"],
        "company_name": stock_meta.get("name", ""),
        "exchange": stock_meta.get("exchange", ""),
        "currency": run_output["currency"],
        "period": run_output["period"],
        "preset": run_output["preset"],
        "ensemble_method": primary_ens,
        "best_model": best_model,
        "metrics": metrics_snapshot,
        "analyst_summary": run_output["analyst_report"]["executive_summary"],
    }

    return save_predictions_batch(rows, run_meta=run_meta)
