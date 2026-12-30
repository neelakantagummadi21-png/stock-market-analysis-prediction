"""Module 3: Data Preprocessing — cleaning, feature engineering, scaling, and leak-free chronological splits."""

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler

from src.config import HORIZONS
from src.technical_analysis import add_technical_indicators


def clean_ohlcv_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Clean raw stock data: deduplicate, coerce numeric, handle missing values, sort."""
    report = {
        "raw_rows": len(df),
        "duplicates_removed": 0,
        "missing_filled": 0,
        "invalid_rows_dropped": 0,
        "clean_rows": 0,
    }
    if df is None or df.empty:
        return pd.DataFrame(), report

    out = df.copy()
    out.index = pd.to_datetime(out.index).tz_localize(None)
    out = out.sort_index()

    dup_count = int(out.index.duplicated().sum())
    if dup_count > 0:
        out = out[~out.index.duplicated(keep="last")]
    report["duplicates_removed"] = dup_count

    for col in ["Open", "High", "Low", "Close", "Adj Close", "Volume"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")

    missing_before = int(out.isna().sum().sum())
    out = out.ffill().bfill()
    missing_after = int(out.isna().sum().sum())
    report["missing_filled"] = max(0, missing_before - missing_after)

    # Remove non-positive price rows
    before_drop = len(out)
    out = out[(out["Close"] > 0) & (out["Open"] > 0) & (out["High"] > 0) & (out["Low"] > 0)]
    if "Volume" in out.columns:
        out["Volume"] = out["Volume"].clip(lower=0.0)
    report["invalid_rows_dropped"] = before_drop - len(out)
    report["clean_rows"] = len(out)

    return out, report


def engineer_features(df_clean: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Build strictly causal stationary features for ML and Deep Learning models."""
    df = add_technical_indicators(df_clean)
    close = df["Close"]

    # Price return lags (stationary)
    for lag in (1, 2, 3, 5, 10, 20):
        df[f"ret_{lag}d"] = close.pct_change(lag)
    df["log_ret_1d"] = np.log(close / close.shift(1))

    # Rolling statistics of returns
    df["ret_mean_5"] = df["log_ret_1d"].rolling(5).mean()
    df["ret_std_5"] = df["log_ret_1d"].rolling(5).std()
    df["ret_mean_10"] = df["log_ret_1d"].rolling(10).mean()
    df["ret_std_10"] = df["log_ret_1d"].rolling(10).std()
    df["ret_mean_20"] = df["log_ret_1d"].rolling(20).mean()
    df["ret_std_20"] = df["log_ret_1d"].rolling(20).std()

    # Normalized candlestick geometry
    df["hl_spread"] = (df["High"] - df["Low"]) / close
    df["oc_spread"] = (df["Close"] - df["Open"]) / df["Open"].replace(0.0, np.nan)
    df["close_pos_in_day"] = (df["Close"] - df["Low"]) / (df["High"] - df["Low"]).replace(0.0, np.nan)

    # Price distance from moving averages (stationary ratios)
    for col_name in ("SMA_10", "SMA_20", "SMA_50", "SMA_100", "EMA_12", "EMA_26"):
        df[f"dist_{col_name}"] = (close / df[col_name].replace(0.0, np.nan)) - 1.0

    # Relative MACD normalized by price
    df["macd_norm"] = df["MACD"] / close
    df["macd_sig_norm"] = df["MACD_Signal"] / close
    df["macd_hist_norm"] = df["MACD_Hist"] / close

    # Scaled volume change
    if "Volume" in df.columns:
        df["vol_pct_change"] = df["Volume"].pct_change().replace([np.inf, -np.inf], 0.0).clip(-5.0, 5.0)
        df["log_vol_ratio"] = np.log((df["Vol_Ratio"].clip(lower=0.05)))
    else:
        df["vol_pct_change"] = 0.0
        df["log_vol_ratio"] = 0.0

    # Calendar cyclical features
    dow = df.index.dayofweek
    month = df.index.month
    df["dow_sin"] = np.sin(2.0 * np.pi * dow / 5.0)
    df["dow_cos"] = np.cos(2.0 * np.pi * dow / 5.0)
    df["month_sin"] = np.sin(2.0 * np.pi * month / 12.0)
    df["month_cos"] = np.cos(2.0 * np.pi * month / 12.0)

    # Rolling 52-week-ish position
    roll_min = close.rolling(252, min_periods=20).min()
    roll_max = close.rolling(252, min_periods=20).max()
    df["pos_52w"] = (close - roll_min) / (roll_max - roll_min).replace(0.0, np.nan)

    # Distance to 20d range
    df["dist_high_20"] = (close / df["High"].rolling(20).max()) - 1.0
    df["dist_low_20"] = (close / df["Low"].rolling(20).min()) - 1.0

    feature_cols = [
        "ret_1d", "ret_2d", "ret_3d", "ret_5d", "ret_10d", "ret_20d", "log_ret_1d",
        "ret_mean_5", "ret_std_5", "ret_mean_10", "ret_std_10", "ret_mean_20", "ret_std_20",
        "hl_spread", "oc_spread", "close_pos_in_day",
        "dist_SMA_10", "dist_SMA_20", "dist_SMA_50", "dist_SMA_100",
        "dist_EMA_12", "dist_EMA_26",
        "RSI_14", "macd_norm", "macd_sig_norm", "macd_hist_norm",
        "BB_Width", "BB_PctB", "ATR_Pct", "Stoch_K", "Stoch_D", "ADX_14",
        "vol_pct_change", "log_vol_ratio",
        "pos_52w", "dist_high_20", "dist_low_20",
        "dow_sin", "dow_cos", "month_sin", "month_cos",
    ]

    # Replace infs and drop initial warmup NaNs
    df[feature_cols] = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=feature_cols[:10]).copy()
    df[feature_cols] = df[feature_cols].fillna(0.0)

    return df, feature_cols


@dataclass
class PreparedDataset:
    """Container holding leak-free chronological splits for tabular ML, DL sequences, and ARIMA."""
    df_feat: pd.DataFrame
    feature_cols: List[str]
    horizons: List[int]
    lookback: int
    scaler: RobustScaler
    # All scaled feature array aligned with df_feat
    X_all_scaled: np.ndarray
    # Latest feature vector & sequence for forecasting future from the last known trading day
    X_latest_tab: np.ndarray          # shape (1, n_features)
    X_latest_seq: np.ndarray          # shape (1, lookback, n_features)
    last_date: pd.Timestamp
    last_close: float
    # Per-horizon split dictionaries (with exact dates, base_close, actual future price & returns)
    splits: Dict[int, Dict[str, np.ndarray]]
    # Full aligned sequence arrays for multi-output DL (only rows where max horizon target exists)
    dl_data: Dict[str, np.ndarray]
    # Dates for test evaluation (based on target row index t where we predict t+h)
    raw_close: pd.Series
    # Split boundary indices in df_feat (for ARIMA alignment)
    val_start_pos: int
    test_start_pos: int


def prepare_ml_dl_dataset(
    df_clean: pd.DataFrame,
    horizons: List[int] = None,
    lookback: int = 40,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
) -> PreparedDataset:
    """Build chronological Train / Validation / Test splits with NO look-ahead leakage."""
    if horizons is None:
        horizons = list(HORIZONS)

    df_feat, feature_cols = engineer_features(df_clean)
    max_h = max(horizons)

    # Usable length where ALL targets (up to max_h) are known
    n_total = len(df_feat)
    if n_total < lookback + max_h + 60:
        # Shrink lookback gracefully if history is short
        lookback = max(10, min(lookback, (n_total - max_h - 40) // 2))
    if n_total < max_h + 40:
        raise ValueError(
            f"Not enough historical data ({n_total} rows) for {max_h}-day forecasting. Please select at least 1y–2y period."
        )

    n_labeled = n_total - max_h
    train_end = max(lookback + 20, int(n_labeled * train_ratio))
    val_end = max(train_end + 15, int(n_labeled * (train_ratio + val_ratio)))
    val_end = min(val_end, n_labeled - 10)

    # Fit scaler strictly on the training segment
    X_raw = df_feat[feature_cols].values.astype(np.float32)
    scaler = RobustScaler()
    scaler.fit(X_raw[:train_end])
    X_all_scaled = np.clip(scaler.transform(X_raw), -8.0, 8.0).astype(np.float32)

    close_arr = df_feat["Close"].values.astype(np.float64)
    dates_arr = df_feat.index

    # Compute forward percentage returns y_{t, h} = (Close_{t+h} - Close_t) / Close_t
    # Clip extreme outlier returns only on training labels later, not on actual evaluation prices
    splits: Dict[int, Dict[str, np.ndarray]] = {}
    multi_y = np.zeros((n_labeled, len(horizons)), dtype=np.float32)

    for h_idx, h in enumerate(horizons):
        y_ret_full = (close_arr[h : n_labeled + h] - close_arr[:n_labeled]) / close_arr[:n_labeled]
        actual_future = close_arr[h : n_labeled + h]
        base_close_slice = close_arr[:n_labeled]
        base_dates = dates_arr[:n_labeled]
        target_dates = dates_arr[h : n_labeled + h]
        multi_y[:, h_idx] = y_ret_full.astype(np.float32)

        # Winsorize ONLY training target returns at 1%/99% for numerical stability
        y_train_raw = y_ret_full[:train_end]
        lo, hi = np.percentile(y_train_raw, [1, 99])
        y_train_clip = np.clip(y_train_raw, lo, hi)

        splits[h] = {
            "X_train": X_all_scaled[:train_end],
            "y_train": y_train_clip,
            "X_val": X_all_scaled[train_end:val_end],
            "y_val": y_ret_full[train_end:val_end],
            "base_val": base_close_slice[train_end:val_end],
            "actual_val": actual_future[train_end:val_end],
            "dates_val": target_dates[train_end:val_end],
            "X_test": X_all_scaled[val_end:n_labeled],
            "y_test": y_ret_full[val_end:n_labeled],
            "base_test": base_close_slice[val_end:n_labeled],
            "actual_test": actual_future[val_end:n_labeled],
            "base_dates_test": base_dates[val_end:n_labeled],
            "dates_test": target_dates[val_end:n_labeled],
        }

    # Build sliding sequences for DL models (sample t uses X[t - lookback + 1 : t + 1] to predict targets from t)
    seq_indices = np.arange(lookback - 1, n_labeled)
    n_seq = len(seq_indices)
    n_feat = X_all_scaled.shape[1]
    X_seq = np.zeros((n_seq, lookback, n_feat), dtype=np.float32)
    for i, t in enumerate(seq_indices):
        X_seq[i] = X_all_scaled[t - lookback + 1 : t + 1]

    y_seq = multi_y[seq_indices]
    # Align train/val/test boundaries to exact same row indices t as tabular ML
    train_mask = seq_indices < train_end
    val_mask = (seq_indices >= train_end) & (seq_indices < val_end)
    test_mask = seq_indices >= val_end

    # Winsorize training targets for DL stability
    y_seq_train = y_seq[train_mask].copy()
    for h_idx in range(len(horizons)):
        lo, hi = np.percentile(y_seq_train[:, h_idx], [1, 99])
        y_seq_train[:, h_idx] = np.clip(y_seq_train[:, h_idx], lo, hi)

    dl_data = {
        "X_train": X_seq[train_mask],
        "y_train": y_seq_train,
        "X_val": X_seq[val_mask],
        "y_val": y_seq[val_mask],
        "X_test": X_seq[test_mask],
        "y_test": y_seq[test_mask],
        "val_indices": seq_indices[val_mask],
        "test_indices": seq_indices[test_mask],
        # Align base & actual prices for test & val so ML and DL share identical evaluation dates
        "base_val": close_arr[seq_indices[val_mask]],
        "base_test": close_arr[seq_indices[test_mask]],
        "actual_val": {h: close_arr[seq_indices[val_mask] + h] for h in horizons},
        "actual_test": {h: close_arr[seq_indices[test_mask] + h] for h in horizons},
        "dates_test": {h: dates_arr[seq_indices[test_mask] + h] for h in horizons},
    }

    # Latest inputs for live forward prediction
    X_latest_tab = X_all_scaled[-1:, :]
    X_latest_seq = X_all_scaled[-lookback:, :][np.newaxis, :, :]

    return PreparedDataset(
        df_feat=df_feat,
        feature_cols=feature_cols,
        horizons=horizons,
        lookback=lookback,
        scaler=scaler,
        X_all_scaled=X_all_scaled,
        X_latest_tab=X_latest_tab,
        X_latest_seq=X_latest_seq,
        last_date=dates_arr[-1],
        last_close=float(close_arr[-1]),
        splits=splits,
        dl_data=dl_data,
        raw_close=df_feat["Close"],
        val_start_pos=train_end,
        test_start_pos=val_end,
    )
