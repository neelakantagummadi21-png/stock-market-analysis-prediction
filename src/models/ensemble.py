"""Module 7: Ensemble Prediction — Inverse-RMSE Weighted Average & Ridge Meta-Model + Uncertainty Ranges."""

from typing import Any, Dict, List, Tuple

import numpy as np
from sklearn.linear_model import Ridge

from src.evaluation import compute_regression_metrics


def _align_arrays(results: Dict[str, Dict[str, Any]], split_key: str, h: int) -> Tuple[List[str], np.ndarray, np.ndarray, np.ndarray]:
    """Align model prediction arrays on the minimum common tail length (identical dates)."""
    names = list(results.keys())
    lengths = [len(results[n][f"{split_key}_preds"][h]) for n in names]
    min_len = min(lengths)

    ref_name = names[0]
    actual = np.asarray(results[ref_name][f"{split_key}_actual"][h][-min_len:], dtype=np.float64)
    base = np.asarray(results[ref_name][f"{split_key}_base"][h][-min_len:], dtype=np.float64)
    matrix = np.column_stack([
        np.asarray(results[n][f"{split_key}_preds"][h][-min_len:], dtype=np.float64)
        for n in names
    ])
    return names, matrix, actual, base


def build_weighted_ensemble(
    base_results: Dict[str, Dict[str, Any]],
    horizons: List[int],
    last_close: float,
    sharpness: float = 2.0,
) -> Dict[str, Any]:
    """Combine base models using inverse validation-RMSE weights (strictly no test leakage!)."""
    names = list(base_results.keys())
    if not names:
        raise ValueError("Cannot build ensemble from empty model results.")

    weights_by_horizon: Dict[int, Dict[str, float]] = {}
    val_preds: Dict[int, np.ndarray] = {}
    test_preds: Dict[int, np.ndarray] = {}
    val_actual: Dict[int, np.ndarray] = {}
    val_base: Dict[int, np.ndarray] = {}
    test_actual: Dict[int, np.ndarray] = {}
    test_base: Dict[int, np.ndarray] = {}
    test_dates: Dict[int, Any] = {}
    future_prices: Dict[int, float] = {}
    future_returns: Dict[int, float] = {}
    uncertainty: Dict[int, Dict[str, float]] = {}

    for h in horizons:
        aligned_names, V_mat, v_act, v_base = _align_arrays(base_results, "val", h)
        _, T_mat, t_act, t_base = _align_arrays(base_results, "test", h)
        min_test_len = T_mat.shape[0]

        # Compute validation RMSE per model
        inv_scores = []
        for idx, name in enumerate(aligned_names):
            m = compute_regression_metrics(v_act, V_mat[:, idx], v_base)
            rmse = max(m["RMSE"], 1e-6)
            inv_scores.append((1.0 / rmse) ** sharpness)
        inv_arr = np.array(inv_scores, dtype=np.float64)
        w = inv_arr / inv_arr.sum()

        weights_by_horizon[h] = {n: float(wt) for n, wt in zip(aligned_names, w)}

        v_ens = V_mat @ w
        t_ens = T_mat @ w
        val_preds[h] = v_ens
        test_preds[h] = t_ens
        val_actual[h] = v_act
        val_base[h] = v_base
        test_actual[h] = t_act
        test_base[h] = t_base
        test_dates[h] = base_results[aligned_names[0]]["test_dates"][h][-min_test_len:]

        fut_vec = np.array([base_results[n]["future_prices"][h] for n in aligned_names], dtype=np.float64)
        ens_price = float(fut_vec @ w)
        future_prices[h] = ens_price
        future_returns[h] = ((ens_price - last_close) / last_close) * 100.0

        # Empirical 90% uncertainty interval from out-of-sample residual std + inter-model spread
        residuals = t_act - t_ens
        resid_std = float(np.std(residuals, ddof=1)) if len(residuals) > 2 else float(last_close * 0.02 * np.sqrt(h))
        model_spread = float(np.std(fut_vec, ddof=0)) if len(fut_vec) > 1 else 0.0
        combined_sigma = float(np.sqrt(resid_std ** 2 + (0.5 * model_spread) ** 2))
        z90 = 1.645
        lower_90 = max(0.01, ens_price - z90 * combined_sigma)
        upper_90 = ens_price + z90 * combined_sigma

        uncertainty[h] = {
            "residual_std": resid_std,
            "model_spread": model_spread,
            "lower_90": float(lower_90),
            "upper_90": float(upper_90),
            "lower_68": float(max(0.01, ens_price - combined_sigma)),
            "upper_68": float(ens_price + combined_sigma),
            "band_pct": float(((upper_90 - lower_90) / (2.0 * max(ens_price, 1e-6))) * 100.0),
        }

    return {
        "model_name": "Ensemble (Weighted)",
        "family": "Ensemble",
        "future_prices": future_prices,
        "future_returns_pct": future_returns,
        "val_preds": val_preds,
        "test_preds": test_preds,
        "val_actual": val_actual,
        "val_base": val_base,
        "test_actual": test_actual,
        "test_base": test_base,
        "test_dates": test_dates,
        "extra": {
            "method": "Inverse-RMSE Weighted Average",
            "weights_by_horizon": weights_by_horizon,
            "uncertainty": uncertainty,
        },
    }


def build_meta_ensemble(
    base_results: Dict[str, Dict[str, Any]],
    horizons: List[int],
    last_close: float,
) -> Dict[str, Any]:
    """Stacked Ridge meta-model trained on validation-split base model predicted RETURNS (zero test leakage)."""
    names = list(base_results.keys())
    if len(names) < 2:
        return build_weighted_ensemble(base_results, horizons, last_close)

    coeffs_by_horizon: Dict[int, Dict[str, float]] = {}
    val_preds: Dict[int, np.ndarray] = {}
    test_preds: Dict[int, np.ndarray] = {}
    val_actual: Dict[int, np.ndarray] = {}
    val_base: Dict[int, np.ndarray] = {}
    test_actual: Dict[int, np.ndarray] = {}
    test_base: Dict[int, np.ndarray] = {}
    test_dates: Dict[int, Any] = {}
    future_prices: Dict[int, float] = {}
    future_returns: Dict[int, float] = {}
    uncertainty: Dict[int, Dict[str, float]] = {}

    for h in horizons:
        aligned_names, V_mat, v_act, v_base = _align_arrays(base_results, "val", h)
        _, T_mat, t_act, t_base = _align_arrays(base_results, "test", h)
        min_test_len = T_mat.shape[0]

        # Train meta-learner in return space (scale-invariant & non-negative constrained behavior via Ridge)
        V_ret = (V_mat - v_base[:, None]) / np.clip(v_base[:, None], 1e-6, None)
        v_y_ret = (v_act - v_base) / np.clip(v_base, 1e-6, None)
        T_ret = (T_mat - t_base[:, None]) / np.clip(t_base[:, None], 1e-6, None)
        fut_ret = np.array(
            [(base_results[n]["future_prices"][h] - last_close) / last_close for n in aligned_names],
            dtype=np.float64,
        )

        meta = Ridge(alpha=5.0, fit_intercept=False, positive=True)
        try:
            meta.fit(V_ret, v_y_ret)
            coef = np.asarray(meta.coef_, dtype=np.float64)
            if coef.sum() <= 1e-6:
                raise ValueError("Zero meta weights")
            # Normalize to convex combination so predictions stay grounded inside model ensemble envelope
            w = coef / coef.sum()
        except Exception:
            w = np.ones(len(aligned_names), dtype=np.float64) / len(aligned_names)

        coeffs_by_horizon[h] = {n: float(wt) for n, wt in zip(aligned_names, w)}

        v_ens = v_base * (1.0 + V_ret @ w)
        t_ens = t_base * (1.0 + T_ret @ w)
        ens_ret_fut = float(fut_ret @ w)
        ens_price = float(last_close * (1.0 + ens_ret_fut))

        val_preds[h] = v_ens
        test_preds[h] = t_ens
        val_actual[h] = v_act
        val_base[h] = v_base
        test_actual[h] = t_act
        test_base[h] = t_base
        test_dates[h] = base_results[aligned_names[0]]["test_dates"][h][-min_test_len:]
        future_prices[h] = ens_price
        future_returns[h] = ens_ret_fut * 100.0

        residuals = t_act - t_ens
        resid_std = float(np.std(residuals, ddof=1)) if len(residuals) > 2 else float(last_close * 0.02 * np.sqrt(h))
        fut_prices_vec = np.array([base_results[n]["future_prices"][h] for n in aligned_names], dtype=np.float64)
        model_spread = float(np.std(fut_prices_vec, ddof=0)) if len(fut_prices_vec) > 1 else 0.0
        combined_sigma = float(np.sqrt(resid_std ** 2 + (0.5 * model_spread) ** 2))
        z90 = 1.645
        lower_90 = max(0.01, ens_price - z90 * combined_sigma)
        upper_90 = ens_price + z90 * combined_sigma

        uncertainty[h] = {
            "residual_std": resid_std,
            "model_spread": model_spread,
            "lower_90": float(lower_90),
            "upper_90": float(upper_90),
            "lower_68": float(max(0.01, ens_price - combined_sigma)),
            "upper_68": float(ens_price + combined_sigma),
            "band_pct": float(((upper_90 - lower_90) / (2.0 * max(ens_price, 1e-6))) * 100.0),
        }

    return {
        "model_name": "Ensemble (Meta-Model)",
        "family": "Ensemble",
        "future_prices": future_prices,
        "future_returns_pct": future_returns,
        "val_preds": val_preds,
        "test_preds": test_preds,
        "val_actual": val_actual,
        "val_base": val_base,
        "test_actual": test_actual,
        "test_base": test_base,
        "test_dates": test_dates,
        "extra": {
            "method": "Regularized Ridge Meta-Model (Positive Convex Weights)",
            "weights_by_horizon": coeffs_by_horizon,
            "uncertainty": uncertainty,
        },
    }
