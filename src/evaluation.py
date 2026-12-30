"""Module 8: Performance Evaluation — MAE, RMSE, MAPE, Directional Accuracy, R², and Naive Baseline."""

from typing import Any, Dict, List

import numpy as np
import pandas as pd


def compute_regression_metrics(
    actual: np.ndarray,
    predicted: np.ndarray,
    base: np.ndarray = None,
) -> Dict[str, float]:
    """Compute statistical forecasting metrics on real price scale."""
    y_true = np.asarray(actual, dtype=np.float64)
    y_pred = np.asarray(predicted, dtype=np.float64)

    mask = np.isfinite(y_true) & np.isfinite(y_pred)
    y_true = y_true[mask]
    y_pred = y_pred[mask]

    if len(y_true) == 0:
        return {"MAE": np.nan, "RMSE": np.nan, "MAPE": np.nan, "DA": np.nan, "R2": np.nan, "Bias": np.nan, "N": 0}

    err = y_pred - y_true
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mape = float(np.mean(np.abs(err) / np.clip(np.abs(y_true), 1e-6, None)) * 100.0)
    bias = float(np.mean(err))

    ss_res = float(np.sum(err ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = float(1.0 - ss_res / ss_tot) if ss_tot > 1e-12 else 0.0

    # Directional Accuracy relative to base close price at prediction time t
    if base is not None:
        b = np.asarray(base, dtype=np.float64)[mask]
        actual_dir = np.sign(y_true - b)
        pred_dir = np.sign(y_pred - b)
        valid_dir = actual_dir != 0
        if np.any(valid_dir):
            da = float(np.mean(actual_dir[valid_dir] == pred_dir[valid_dir]) * 100.0)
        else:
            da = float(np.mean(actual_dir == pred_dir) * 100.0)
    else:
        if len(y_true) >= 2:
            da = float(np.mean(np.sign(np.diff(y_true)) == np.sign(np.diff(y_pred))) * 100.0)
        else:
            da = np.nan

    return {
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "DA": da,
        "R2": r2,
        "Bias": bias,
        "N": int(len(y_true)),
    }


def evaluate_all_models(
    all_results: Dict[str, Dict[str, Any]],
    horizons: List[int],
) -> Dict[str, Any]:
    """Build full evaluation matrix across all models and horizons, plus Naive Random Walk baseline."""
    metrics_by_horizon: Dict[int, pd.DataFrame] = {}
    metrics_dict: Dict[str, Dict[int, Dict[str, float]]] = {}
    best_model_by_horizon: Dict[int, str] = {}

    for h in horizons:
        rows = []
        # Add Naive persistence baseline (predicts P_{t+h} = P_t) for honest benchmarking
        first_res = next(iter(all_results.values()))
        ref_actual = first_res["test_actual"][h]
        ref_base = first_res["test_base"][h]
        naive_metrics = compute_regression_metrics(ref_actual, ref_base, ref_base)
        rows.append(
            {
                "Model": "Naive Baseline",
                "Family": "Baseline",
                "MAE": naive_metrics["MAE"],
                "RMSE": naive_metrics["RMSE"],
                "MAPE (%)": naive_metrics["MAPE"],
                "Dir. Acc. (%)": naive_metrics["DA"],
                "R²": naive_metrics["R2"],
                "Mean Bias": naive_metrics["Bias"],
                "Samples": naive_metrics["N"],
            }
        )

        for name, res in all_results.items():
            m = compute_regression_metrics(
                res["test_actual"][h],
                res["test_preds"][h],
                res["test_base"][h],
            )
            metrics_dict.setdefault(name, {})[h] = m
            rows.append(
                {
                    "Model": name,
                    "Family": res["family"],
                    "MAE": m["MAE"],
                    "RMSE": m["RMSE"],
                    "MAPE (%)": m["MAPE"],
                    "Dir. Acc. (%)": m["DA"],
                    "R²": m["R2"],
                    "Mean Bias": m["Bias"],
                    "Samples": m["N"],
                }
            )

        df_h = pd.DataFrame(rows).sort_values("RMSE", ascending=True).reset_index(drop=True)
        df_h.insert(0, "Rank", range(1, len(df_h) + 1))
        metrics_by_horizon[h] = df_h

        # Best AI model (excluding naive baseline)
        non_baseline = df_h[df_h["Model"] != "Naive Baseline"]
        best_model_by_horizon[h] = str(non_baseline.iloc[0]["Model"]) if not non_baseline.empty else str(df_h.iloc[0]["Model"])

    # Compute overall average rank across all horizons (excluding naive baseline)
    avg_scores = []
    for name, res in all_results.items():
        rmse_ranks = []
        mapes = []
        das = []
        for h in horizons:
            df_h = metrics_by_horizon[h]
            sub = df_h[df_h["Model"] == name]
            if not sub.empty:
                rmse_ranks.append(float(sub["Rank"].iloc[0]))
                mapes.append(float(sub["MAPE (%)"].iloc[0]))
                das.append(float(sub["Dir. Acc. (%)"].iloc[0]))
        avg_scores.append(
            {
                "Model": name,
                "Family": res["family"],
                "Avg Rank": float(np.mean(rmse_ranks)) if rmse_ranks else 99.0,
                "Avg MAPE (%)": float(np.mean(mapes)) if mapes else np.nan,
                "Avg Dir. Acc. (%)": float(np.mean(das)) if das else np.nan,
            }
        )
    overall_leaderboard = pd.DataFrame(avg_scores).sort_values("Avg Rank").reset_index(drop=True)
    overall_best = str(overall_leaderboard.iloc[0]["Model"]) if not overall_leaderboard.empty else ""

    return {
        "metrics_by_horizon": metrics_by_horizon,
        "metrics_dict": metrics_dict,
        "best_model_by_horizon": best_model_by_horizon,
        "overall_leaderboard": overall_leaderboard,
        "overall_best": overall_best,
    }
