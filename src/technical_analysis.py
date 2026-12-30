"""Module 4: Technical Analysis — indicators (SMA, EMA, RSI, MACD, BB, ATR, OBV, Stoch, ADX) and trend signals."""

from typing import Any, Dict, List

import numpy as np
import pandas as pd


def compute_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    avg_gain = gain.ewm(alpha=1.0 / window, min_periods=window, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / window, min_periods=window, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return rsi.fillna(50.0)


def compute_atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift(1)).abs()
    low_close = (df["Low"] - df["Close"].shift(1)).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / window, min_periods=window, adjust=False).mean()


def compute_adx(df: pd.DataFrame, window: int = 14) -> pd.Series:
    up_move = df["High"].diff()
    down_move = -df["Low"].diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
    atr = compute_atr(df, window).replace(0.0, np.nan)
    plus_di = 100.0 * pd.Series(plus_dm, index=df.index).ewm(alpha=1.0 / window, adjust=False).mean() / atr
    minus_di = 100.0 * pd.Series(minus_dm, index=df.index).ewm(alpha=1.0 / window, adjust=False).mean() / atr
    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0.0, np.nan)
    return dx.ewm(alpha=1.0 / window, adjust=False).mean().fillna(0.0)


def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of OHLCV DataFrame enriched with strictly causal technical indicators."""
    out = df.copy()
    close = out["Close"]

    # Simple & Exponential Moving Averages
    for w in (10, 20, 50, 100, 200):
        out[f"SMA_{w}"] = close.rolling(window=w, min_periods=1).mean()
    for w in (9, 12, 20, 26, 50):
        out[f"EMA_{w}"] = close.ewm(span=w, adjust=False).mean()

    # RSI
    out["RSI_14"] = compute_rsi(close, 14)

    # MACD (12, 26, 9)
    out["MACD"] = out["EMA_12"] - out["EMA_26"]
    out["MACD_Signal"] = out["MACD"].ewm(span=9, adjust=False).mean()
    out["MACD_Hist"] = out["MACD"] - out["MACD_Signal"]

    # Bollinger Bands (20, 2)
    bb_mid = close.rolling(window=20, min_periods=5).mean()
    bb_std = close.rolling(window=20, min_periods=5).std().fillna(0.0)
    out["BB_Middle"] = bb_mid
    out["BB_Upper"] = bb_mid + 2.0 * bb_std
    out["BB_Lower"] = bb_mid - 2.0 * bb_std
    out["BB_Width"] = ((out["BB_Upper"] - out["BB_Lower"]) / bb_mid.replace(0.0, np.nan)).fillna(0.0)
    band_range = (out["BB_Upper"] - out["BB_Lower"]).replace(0.0, np.nan)
    out["BB_PctB"] = ((close - out["BB_Lower"]) / band_range).fillna(0.5)

    # ATR & Volatility
    out["ATR_14"] = compute_atr(out, 14)
    out["ATR_Pct"] = (out["ATR_14"] / close.replace(0.0, np.nan)).fillna(0.0) * 100.0
    log_ret = np.log(close / close.shift(1))
    out["Volatility_20"] = log_ret.rolling(20, min_periods=5).std() * np.sqrt(252) * 100.0

    # Stochastic Oscillator (14, 3)
    low14 = out["Low"].rolling(14, min_periods=1).min()
    high14 = out["High"].rolling(14, min_periods=1).max()
    out["Stoch_K"] = (100.0 * (close - low14) / (high14 - low14).replace(0.0, np.nan)).fillna(50.0)
    out["Stoch_D"] = out["Stoch_K"].rolling(3, min_periods=1).mean()

    # ADX (Trend Strength)
    out["ADX_14"] = compute_adx(out, 14)

    # Volume Indicators
    if "Volume" in out.columns:
        out["Vol_SMA_20"] = out["Volume"].rolling(20, min_periods=1).mean()
        out["Vol_Ratio"] = (out["Volume"] / out["Vol_SMA_20"].replace(0.0, np.nan)).fillna(1.0)
        direction = np.sign(close.diff()).fillna(0.0)
        out["OBV"] = (direction * out["Volume"]).cumsum()
    else:
        out["Vol_SMA_20"] = 0.0
        out["Vol_Ratio"] = 1.0
        out["OBV"] = 0.0

    # Momentum / ROC
    out["ROC_5"] = close.pct_change(5).fillna(0.0) * 100.0
    out["ROC_20"] = close.pct_change(20).fillna(0.0) * 100.0
    out["Daily_Return"] = close.pct_change().fillna(0.0) * 100.0

    return out


def analyze_technical_signals(df_ind: pd.DataFrame) -> Dict[str, Any]:
    """Compute an objective, rule-based technical scorecard from the latest row."""
    latest = df_ind.iloc[-1]
    close = float(latest["Close"])

    signals: List[Dict[str, str]] = []
    score = 0  # range roughly -6 to +6

    # 1. Price vs SMA 20 / 50 / 200
    sma20 = float(latest["SMA_20"])
    sma50 = float(latest["SMA_50"])
    sma200 = float(latest["SMA_200"])

    if close > sma20:
        score += 1
        signals.append({"indicator": "SMA 20", "value": f"{sma20:,.2f}", "signal": "Bullish", "note": "Price above 20-day average"})
    else:
        score -= 1
        signals.append({"indicator": "SMA 20", "value": f"{sma20:,.2f}", "signal": "Bearish", "note": "Price below 20-day average"})

    if close > sma50 and sma50 >= sma200:
        score += 2
        signals.append({"indicator": "SMA 50 / 200", "value": f"{sma50:,.2f} / {sma200:,.2f}", "signal": "Bullish", "note": "Golden-cross alignment; price above 50-DMA"})
    elif close > sma50:
        score += 1
        signals.append({"indicator": "SMA 50 / 200", "value": f"{sma50:,.2f} / {sma200:,.2f}", "signal": "Moderately Bullish", "note": "Price above 50-DMA"})
    elif close < sma50 and sma50 < sma200:
        score -= 2
        signals.append({"indicator": "SMA 50 / 200", "value": f"{sma50:,.2f} / {sma200:,.2f}", "signal": "Bearish", "note": "Death-cross alignment; price below 50-DMA"})
    else:
        score -= 1
        signals.append({"indicator": "SMA 50 / 200", "value": f"{sma50:,.2f} / {sma200:,.2f}", "signal": "Moderately Bearish", "note": "Price below 50-DMA"})

    # 2. EMA 12 vs EMA 26 & MACD
    macd = float(latest["MACD"])
    macd_sig = float(latest["MACD_Signal"])
    macd_hist = float(latest["MACD_Hist"])
    if macd > macd_sig:
        score += 1
        signals.append({"indicator": "MACD (12,26,9)", "value": f"{macd:,.2f} (Hist {macd_hist:+.2f})", "signal": "Bullish", "note": "MACD above signal line"})
    else:
        score -= 1
        signals.append({"indicator": "MACD (12,26,9)", "value": f"{macd:,.2f} (Hist {macd_hist:+.2f})", "signal": "Bearish", "note": "MACD below signal line"})

    # 3. RSI 14
    rsi = float(latest["RSI_14"])
    if rsi >= 70:
        score -= 1
        signals.append({"indicator": "RSI (14)", "value": f"{rsi:.1f}", "signal": "Overbought", "note": "Elevated momentum; pullback risk"})
    elif rsi <= 30:
        score += 1
        signals.append({"indicator": "RSI (14)", "value": f"{rsi:.1f}", "signal": "Oversold", "note": "Stretched downside; rebound watch"})
    elif rsi >= 55:
        score += 1
        signals.append({"indicator": "RSI (14)", "value": f"{rsi:.1f}", "signal": "Bullish", "note": "Healthy positive momentum"})
    elif rsi <= 45:
        score -= 1
        signals.append({"indicator": "RSI (14)", "value": f"{rsi:.1f}", "signal": "Bearish", "note": "Weakening momentum"})
    else:
        signals.append({"indicator": "RSI (14)", "value": f"{rsi:.1f}", "signal": "Neutral", "note": "Balanced momentum zone"})

    # 4. Bollinger Bands %B
    pct_b = float(latest["BB_PctB"])
    if pct_b > 0.95:
        signals.append({"indicator": "Bollinger %B", "value": f"{pct_b:.2f}", "signal": "Overbought", "note": "Near upper volatility band"})
    elif pct_b < 0.05:
        signals.append({"indicator": "Bollinger %B", "value": f"{pct_b:.2f}", "signal": "Oversold", "note": "Near lower volatility band"})
    elif pct_b >= 0.5:
        score += 1
        signals.append({"indicator": "Bollinger %B", "value": f"{pct_b:.2f}", "signal": "Bullish", "note": "Trading in upper band half"})
    else:
        score -= 1
        signals.append({"indicator": "Bollinger %B", "value": f"{pct_b:.2f}", "signal": "Bearish", "note": "Trading in lower band half"})

    # 5. ADX Trend Strength
    adx = float(latest["ADX_14"])
    trend_strength = "Strong Trend" if adx >= 25 else ("Developing Trend" if adx >= 20 else "Range-Bound / Weak")
    signals.append({"indicator": "ADX (14)", "value": f"{adx:.1f}", "signal": trend_strength, "note": "Measures trend strength (not direction)"})

    # 6. Support & Resistance (recent 20-day / 60-day range)
    recent_20 = df_ind.tail(20)
    recent_60 = df_ind.tail(60)
    support_20 = float(recent_20["Low"].min())
    resistance_20 = float(recent_20["High"].max())
    support_60 = float(recent_60["Low"].min())
    resistance_60 = float(recent_60["High"].max())

    if score >= 4:
        overall = "Strong Bullish"
    elif score >= 2:
        overall = "Bullish"
    elif score <= -4:
        overall = "Strong Bearish"
    elif score <= -2:
        overall = "Bearish"
    else:
        overall = "Neutral / Sideways"

    return {
        "overall_bias": overall,
        "score": score,
        "max_score": 6,
        "rsi": rsi,
        "macd": macd,
        "macd_signal": macd_sig,
        "macd_hist": macd_hist,
        "adx": adx,
        "trend_strength": trend_strength,
        "volatility_annualized_pct": float(latest["Volatility_20"]) if pd.notna(latest["Volatility_20"]) else 0.0,
        "atr_pct": float(latest["ATR_Pct"]) if pd.notna(latest["ATR_Pct"]) else 0.0,
        "bb_pctb": pct_b,
        "vol_ratio": float(latest["Vol_Ratio"]) if pd.notna(latest["Vol_Ratio"]) else 1.0,
        "sma_20": sma20,
        "sma_50": sma50,
        "sma_200": sma200,
        "ema_12": float(latest["EMA_12"]),
        "ema_26": float(latest["EMA_26"]),
        "roc_5": float(latest["ROC_5"]),
        "roc_20": float(latest["ROC_20"]),
        "support_20": support_20,
        "resistance_20": resistance_20,
        "support_60": support_60,
        "resistance_60": resistance_60,
        "signals": signals,
    }
