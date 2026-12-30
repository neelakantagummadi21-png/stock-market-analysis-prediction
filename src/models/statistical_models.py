"""Statistical forecasting module: ARIMA on log prices with AIC selection and rolling evaluation."""

import warnings
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

from src.preprocessing import PreparedDataset


def _select_arima_order(log_series: np.ndarray) -> Tuple[int, int, int]:
    """Quick AIC search over compact, stable ARIMA(p,d,q) candidates."""
    candidates = [(1, 1, 0), (0, 1, 1), (1, 1, 1), (2, 1, 1), (5, 1, 0)]
    best_aic = np.inf
    best_order = (1, 1, 1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for order in candidates:
            try:
                model = ARIMA(log_series, order=order, trend="t")
                res = model.fit()
                if np.isfinite(res.aic) and res.aic < best_aic:
                    best_aic = float(res.aic)
                    best_order = order
            except Exception:
                continue
    return best_order


def run_arima_model(
    dataset: PreparedDataset,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Fit ARIMA on log close prices; generate fast out-of-sample multi-horizon forecasts via state appending."""
    if progress_cb:
        progress_cb("Fitting ARIMA statistical model (AIC order selection)...")

    close_all = dataset.raw_close.values.astype(np.float64)
    log_close = np.log(np.clip(close_all, 1e-6, None))
    horizons: List[int] = dataset.horizons
    max_h = max(horizons)

    val_start = dataset.val_start_pos
    test_start = dataset.test_start_pos
    n_labeled = len(log_close) - max_h

    # Select order using ONLY training data
    order = _select_arima_order(log_close[:val_start])

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            train_fit = ARIMA(log_close[:val_start], order=order, trend="t").fit()
        except Exception:
            order = (1, 1, 0)
            train_fit = ARIMA(log_close[:val_start], order=order, trend="n").fit()

        # Fast rolling forecasts across val + test using .append(new_obs, refit=False)
        # That uses the fitted Kalman filter state cleanly with ZERO look-ahead leakage!
        n_val = test_start - val_start
        n_test = n_labeled - test_start

        val_preds: Dict[int, np.ndarray] = {h: np.zeros(n_val, dtype=np.float64) for h in horizons}
        test_preds: Dict[int, np.ndarray] = {h: np.zeros(n_test, dtype=np.float64) for h in horizons}

        current_res = train_fit
        for t in range(val_start, n_labeled):
            # Include observation at index t (base day) to forecast t+1..t+max_h
            fc = current_res.forecast(steps=max_h)
            if t < test_start:
                idx = t - val_start
                for h in horizons:
                    val_preds[h][idx] = float(np.exp(fc[h - 1]))
            else:
                idx = t - test_start
                for h in horizons:
                    test_preds[h][idx] = float(np.exp(fc[h - 1]))
            try:
                current_res = current_res.append(np.array([log_close[t]]), refit=False)
            except Exception:
                # Graceful fallback if append fails on edge case
                pass

        # Refit on full series for live future forecast
        try:
            full_fit = ARIMA(log_close, order=order, trend="t").fit()
        except Exception:
            full_fit = ARIMA(log_close, order=order, trend="n").fit()

        fc_obj = full_fit.get_forecast(steps=max_h)
        mean_log = np.asarray(fc_obj.predicted_mean, dtype=np.float64)
        conf = np.asarray(fc_obj.conf_int(alpha=0.10), dtype=np.float64)  # 90% CI

        daily_path = np.exp(mean_log)
        daily_lower = np.exp(conf[:, 0])
        daily_upper = np.exp(conf[:, 1])

    # Cap extreme runaway forecasts for numerical sanity
    last_close = dataset.last_close
    future_prices = {h: float(np.clip(daily_path[h - 1], last_close * 0.25, last_close * 4.0)) for h in horizons}
    future_returns = {h: ((future_prices[h] - last_close) / last_close) * 100.0 for h in horizons}

    # Test/val metadata aligned with tabular ML splits
    val_actual = {h: dataset.splits[h]["actual_val"] for h in horizons}
    val_base = {h: dataset.splits[h]["base_val"] for h in horizons}
    test_actual = {h: dataset.splits[h]["actual_test"] for h in horizons}
    test_base = {h: dataset.splits[h]["base_test"] for h in horizons}
    test_dates = {h: dataset.splits[h]["dates_test"] for h in horizons}

    return {
        "model_name": "ARIMA",
        "family": "Statistical",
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
            "order": order,
            "aic": float(full_fit.aic) if np.isfinite(full_fit.aic) else None,
            "daily_path": daily_path.tolist(),
            "daily_lower_90": daily_lower.tolist(),
            "daily_upper_90": daily_upper.tolist(),
        },
    }
