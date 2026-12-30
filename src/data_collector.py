"""Module 2: Automatic Data Collection using yfinance (OHLCV, fundamentals, market overview)."""

from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import yfinance as yf

from src.config import EXCHANGES, MARKET_INDICES


def _flatten_ohlcv_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize yfinance DataFrame columns regardless of MultiIndex format."""
    if df is None or df.empty:
        return pd.DataFrame()
    out = df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        out.columns = [col[0] for col in out.columns]
    out.columns = [str(c).strip() for c in out.columns]
    if "Adj Close" not in out.columns and "Close" in out.columns:
        out["Adj Close"] = out["Close"]
    keep_cols = [c for c in ["Open", "High", "Low", "Close", "Adj Close", "Volume"] if c in out.columns]
    out = out[keep_cols]
    out.index = pd.to_datetime(out.index).tz_localize(None)
    out.index.name = "Date"
    out = out.sort_index()
    out = out[~out.index.duplicated(keep="last")]
    return out


def fetch_historical_data(
    yf_symbol: str,
    period: str = "5y",
    interval: str = "1d",
) -> pd.DataFrame:
    """Fetch historical OHLCV + Adjusted Close data from Yahoo Finance."""
    ticker = yf.Ticker(yf_symbol)
    df = ticker.history(period=period, interval=interval, auto_adjust=False)
    if df is None or df.empty:
        df = yf.download(yf_symbol, period=period, interval=interval, progress=False, auto_adjust=False)
    return _flatten_ohlcv_columns(df)


def fetch_historical_range(
    yf_symbol: str,
    start: str,
    end: str,
    interval: str = "1d",
) -> pd.DataFrame:
    """Fetch historical OHLCV between explicit start and end dates (used by verification)."""
    df = yf.download(yf_symbol, start=start, end=end, interval=interval, progress=False, auto_adjust=False)
    return _flatten_ohlcv_columns(df)


def fetch_stock_info(yf_symbol: str) -> Dict[str, Any]:
    """Fetch stock metadata and key fundamental metrics with safe fallbacks."""
    default_currency = "INR" if yf_symbol.upper().endswith((".NS", ".BO")) else "USD"
    info_dict: Dict[str, Any] = {
        "yf_symbol": yf_symbol,
        "name": yf_symbol.split(".")[0],
        "currency": default_currency,
        "exchange": "NSE" if yf_symbol.endswith(".NS") else ("BSE" if yf_symbol.endswith(".BO") else "NASDAQ"),
        "sector": "N/A",
        "industry": "N/A",
        "market_cap": None,
        "pe_ratio": None,
        "forward_pe": None,
        "pb_ratio": None,
        "dividend_yield": None,
        "fifty_two_week_high": None,
        "fifty_two_week_low": None,
        "avg_volume": None,
        "beta": None,
        "summary": "",
        "website": "",
    }
    try:
        t = yf.Ticker(yf_symbol)
        raw = t.info or {}
        if raw:
            info_dict.update(
                {
                    "name": raw.get("longName") or raw.get("shortName") or info_dict["name"],
                    "currency": raw.get("currency") or default_currency,
                    "exchange": raw.get("exchange") or info_dict["exchange"],
                    "sector": raw.get("sector") or "N/A",
                    "industry": raw.get("industry") or "N/A",
                    "market_cap": raw.get("marketCap"),
                    "pe_ratio": raw.get("trailingPE"),
                    "forward_pe": raw.get("forwardPE"),
                    "pb_ratio": raw.get("priceToBook"),
                    "dividend_yield": raw.get("dividendYield"),
                    "fifty_two_week_high": raw.get("fiftyTwoWeekHigh"),
                    "fifty_two_week_low": raw.get("fiftyTwoWeekLow"),
                    "avg_volume": raw.get("averageVolume"),
                    "beta": raw.get("beta"),
                    "summary": raw.get("longBusinessSummary") or "",
                    "website": raw.get("website") or "",
                }
            )
    except Exception:
        pass

    # Infer currency from exchange if missing
    if info_dict["currency"] in (None, ""):
        for exch_meta in EXCHANGES.values():
            if exch_meta["suffix"] and yf_symbol.upper().endswith(exch_meta["suffix"]):
                info_dict["currency"] = exch_meta["currency"]
                break

    return info_dict


def fetch_quote_snapshot(yf_symbol: str) -> Dict[str, Any]:
    """Retrieve latest close, daily change, 1M change, volume, and mini sparkline."""
    result: Dict[str, Any] = {
        "yf_symbol": yf_symbol,
        "price": None,
        "prev_close": None,
        "change": 0.0,
        "change_pct": 0.0,
        "month_change_pct": 0.0,
        "volume": None,
        "currency": "INR" if yf_symbol.upper().endswith((".NS", ".BO")) else "USD",
        "as_of": None,
        "sparkline": [],
    }
    try:
        df = fetch_historical_data(yf_symbol, period="3mo", interval="1d")
        if df.empty or "Close" not in df.columns:
            return result
        closes = df["Close"].dropna()
        if len(closes) < 1:
            return result
        last_price = float(closes.iloc[-1])
        prev_price = float(closes.iloc[-2]) if len(closes) >= 2 else last_price
        month_price = float(closes.iloc[-22]) if len(closes) >= 22 else float(closes.iloc[0])
        change = last_price - prev_price
        change_pct = (change / prev_price * 100.0) if prev_price else 0.0
        month_pct = ((last_price - month_price) / month_price * 100.0) if month_price else 0.0
        result.update(
            {
                "price": last_price,
                "prev_close": prev_price,
                "change": change,
                "change_pct": change_pct,
                "month_change_pct": month_pct,
                "volume": float(df["Volume"].iloc[-1]) if "Volume" in df.columns and pd.notna(df["Volume"].iloc[-1]) else None,
                "as_of": closes.index[-1].strftime("%Y-%m-%d"),
                "sparkline": [float(v) for v in closes.tail(30).values],
            }
        )
    except Exception:
        pass
    return result


def fetch_batch_quotes(symbols: List[str]) -> Dict[str, Dict[str, Any]]:
    """Fast batch quote fetch for watchlists and market overviews using one yf.download call."""
    if not symbols:
        return {}
    out: Dict[str, Dict[str, Any]] = {}
    try:
        raw = yf.download(
            tickers=symbols,
            period="3mo",
            interval="1d",
            group_by="ticker",
            progress=False,
            auto_adjust=False,
            threads=True,
        )
        for sym in symbols:
            try:
                if len(symbols) == 1:
                    sub = _flatten_ohlcv_columns(raw)
                else:
                    if isinstance(raw.columns, pd.MultiIndex) and sym in raw.columns.get_level_values(0):
                        sub = _flatten_ohlcv_columns(raw[sym])
                    else:
                        sub = pd.DataFrame()
                if sub.empty or "Close" not in sub.columns:
                    continue
                closes = sub["Close"].dropna()
                if closes.empty:
                    continue
                last_p = float(closes.iloc[-1])
                prev_p = float(closes.iloc[-2]) if len(closes) >= 2 else last_p
                m_p = float(closes.iloc[-22]) if len(closes) >= 22 else float(closes.iloc[0])
                out[sym] = {
                    "yf_symbol": sym,
                    "price": last_p,
                    "prev_close": prev_p,
                    "change": last_p - prev_p,
                    "change_pct": ((last_p - prev_p) / prev_p * 100.0) if prev_p else 0.0,
                    "month_change_pct": ((last_p - m_p) / m_p * 100.0) if m_p else 0.0,
                    "volume": float(sub["Volume"].iloc[-1]) if "Volume" in sub.columns and pd.notna(sub["Volume"].iloc[-1]) else None,
                    "as_of": closes.index[-1].strftime("%Y-%m-%d"),
                    "sparkline": [float(v) for v in closes.tail(25).values],
                    "currency": "INR" if sym.upper().endswith((".NS", ".BO")) else "USD",
                }
            except Exception:
                continue
    except Exception:
        pass
    return out


def fetch_market_overview() -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, Any]]:
    """Fetch Indian and International benchmark indices in a single batch."""
    all_syms = [idx["symbol"] for group in MARKET_INDICES.values() for idx in group]
    quotes = fetch_batch_quotes(all_syms)
    overview: Dict[str, List[Dict[str, Any]]] = {}
    for region, items in MARKET_INDICES.items():
        region_list = []
        for item in items:
            q = quotes.get(item["symbol"], {})
            region_list.append(
                {
                    "name": item["name"],
                    "symbol": item["symbol"],
                    "price": q.get("price"),
                    "change": q.get("change", 0.0),
                    "change_pct": q.get("change_pct", 0.0),
                    "month_change_pct": q.get("month_change_pct", 0.0),
                    "as_of": q.get("as_of"),
                    "sparkline": q.get("sparkline", []),
                }
            )
        overview[region] = region_list
    return overview, quotes


def format_large_number(num: Any, currency_code: str = "USD") -> str:
    if num is None or (isinstance(num, float) and np.isnan(num)):
        return "N/A"
    n = float(num)
    prefix = "₹" if currency_code == "INR" else ("$" if currency_code == "USD" else "")
    if abs(n) >= 1e12:
        return f"{prefix}{n / 1e12:.2f}T"
    if abs(n) >= 1e9:
        return f"{prefix}{n / 1e9:.2f}B"
    if abs(n) >= 1e6:
        return f"{prefix}{n / 1e6:.2f}M"
    return f"{prefix}{n:,.0f}"
