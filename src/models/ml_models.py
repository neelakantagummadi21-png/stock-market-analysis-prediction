"""Module 5: Machine Learning Models — Linear Regression, Random Forest, XGBoost, LightGBM, SVR."""

import warnings
from typing import Any, Callable, Dict, List, Optional

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.svm import SVR

from src.preprocessing import PreparedDataset

# Optional imports with clear availability flags
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except Exception:
    HAS_XGB = False

try:
    from lightgbm import LGBMRegressor
    HAS_LGBM = True
except Exception:
    HAS_LGBM = False


def _build_estimator(model_name: str, random_state: int = 42):
    if model_name == "Linear Regression":
        # Ridge-regularized linear regression avoids multicollinearity blow-up on 40+ indicators
        return Ridge(alpha=10.0)
    if model_name == "Random Forest":
        return RandomForestRegressor(
            n_estimators=180,
            max_depth=8,
            min_samples_leaf=5,
            max_features="sqrt",
            random_state=random_state,
            n_jobs=-1,
        )
    if model_name == "XGBoost":
        if not HAS_XGB:
            raise ImportError("xgboost is not installed. Run: pip install xgboost")
        return XGBRegressor(
            n_estimators=220,
            max_depth=4,
            learning_rate=0.04,
            subsample=0.8,
            colsample_bytree=0.75,
            reg_alpha=0.5,
            reg_lambda=2.0,
            random_state=random_state,
            verbosity=0,
            n_jobs=-1,
        )
    if model_name == "LightGBM":
        if not HAS_LGBM:
            raise ImportError("lightgbm is not installed. Run: pip install lightgbm")
        return LGBMRegressor(
            n_estimators=220,
            max_depth=5,
            num_leaves=20,
            learning_rate=0.04,
            subsample=0.8,
            colsample_bytree=0.75,
            reg_alpha=0.5,
            reg_lambda=2.0,
            random_state=random_state,
            verbose=-1,
            n_jobs=-1,
        )
    if model_name == "SVR":
        return SVR(kernel="rbf", C=0.2, epsilon=0.015, gamma="scale")
    raise ValueError(f"Unknown ML model: {model_name}")


def run_ml_model(
    model_name: str,
    dataset: PreparedDataset,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Train a tabular ML model directly for each horizon on forward returns and convert back to prices."""
    if progress_cb:
        progress_cb(f"Training {model_name} across horizons {dataset.horizons}...")

    horizons: List[int] = dataset.horizons
    last_close = dataset.last_close

    val_preds: Dict[int, np.ndarray] = {}
    test_preds: Dict[int, np.ndarray] = {}
    val_actual: Dict[int, np.ndarray] = {}
    val_base: Dict[int, np.ndarray] = {}
    test_actual: Dict[int, np.ndarray] = {}
    test_base: Dict[int, np.ndarray] = {}
    test_dates: Dict[int, Any] = {}
    future_prices: Dict[int, float] = {}
    future_returns: Dict[int, float] = {}
    feature_importances: Dict[str, float] = {}

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for h in horizons:
            sp = dataset.splits[h]
            X_train, y_train = sp["X_train"], sp["y_train"]
            X_val, base_val = sp["X_val"], sp["base_val"]
            X_test, base_test = sp["X_test"], sp["base_test"]

            est = _build_estimator(model_name, random_state=42 + h)
            est.fit(X_train, y_train)

            # Predict returns and clip softly to avoid extreme compounding outliers
            ret_val = np.clip(est.predict(X_val), -0.60, 1.00)
            ret_test = np.clip(est.predict(X_test), -0.60, 1.00)

            val_preds[h] = base_val * (1.0 + ret_val)
            test_preds[h] = base_test * (1.0 + ret_test)
            val_actual[h] = sp["actual_val"]
            val_base[h] = base_val
            test_actual[h] = sp["actual_test"]
            test_base[h] = base_test
            test_dates[h] = sp["dates_test"]

            # Live forward prediction from latest trading day using a model refit on ALL labeled data for horizon h
            X_full = np.vstack([X_train, X_val, X_test])
            y_full = np.concatenate([y_train, sp["y_val"], sp["y_test"]])
            lo, hi = np.percentile(y_full, [1, 99])
            y_full_clip = np.clip(y_full, lo, hi)
            est_full = _build_estimator(model_name, random_state=42 + h)
            est_full.fit(X_full, y_full_clip)

            pred_ret_latest = float(np.clip(est_full.predict(dataset.X_latest_tab)[0], -0.45, 0.75))
            pred_price = last_close * (1.0 + pred_ret_latest)
            future_prices[h] = float(pred_price)
            future_returns[h] = pred_ret_latest * 100.0

            # Capture feature importances for 5-day horizon (representative medium-short horizon)
            if h == (5 if 5 in horizons else horizons[0]):
                if hasattr(est_full, "feature_importances_"):
                    imps = np.asarray(est_full.feature_importances_, dtype=np.float64)
                    total = imps.sum() if imps.sum() > 0 else 1.0
                    feature_importances = {
                        feat: float(val / total)
                        for feat, val in zip(dataset.feature_cols, imps)
                    }
                elif hasattr(est_full, "coef_"):
                    coefs = np.abs(np.asarray(est_full.coef_, dtype=np.float64)).ravel()
                    total = coefs.sum() if coefs.sum() > 0 else 1.0
                    feature_importances = {
                        feat: float(val / total)
                        for feat, val in zip(dataset.feature_cols, coefs)
                    }

    return {
        "model_name": model_name,
        "family": "Machine Learning",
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
            "feature_importances": feature_importances,
        },
    }
