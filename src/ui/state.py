"""Shared Streamlit session state helpers & cached data loaders."""

from typing import Any, Dict, Optional

import pandas as pd
import streamlit as st

from src.data_collector import fetch_batch_quotes, fetch_historical_data, fetch_market_overview, fetch_stock_info
from src.database import record_search
from src.stock_identifier import identify_stock


def init_session_state() -> None:
    defaults = {
        "active_page": "Home Dashboard",
        "active_stock": None,       # dict with yf_symbol, name, exchange, currency, sector, region
        "active_period": "5y",
        "df_raw": None,             # raw fetched OHLCV DataFrame
        "stock_info": None,         # fundamental info dict
        "last_run": None,           # full output dict from run_full_forecast_pipeline
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


@st.cache_data(ttl=900, show_spinner=False)
def cached_historical_data(yf_symbol: str, period: str = "5y") -> pd.DataFrame:
    return fetch_historical_data(yf_symbol, period=period, interval="1d")


@st.cache_data(ttl=3600, show_spinner=False)
def cached_stock_info(yf_symbol: str) -> Dict[str, Any]:
    return fetch_stock_info(yf_symbol)


@st.cache_data(ttl=600, show_spinner=False)
def cached_market_overview():
    return fetch_market_overview()


@st.cache_data(ttl=600, show_spinner=False)
def cached_batch_quotes(symbols_tuple: tuple):
    return fetch_batch_quotes(list(symbols_tuple))


def load_stock_into_session(
    query_or_symbol: str,
    exchange: Optional[str] = None,
    period: str = "5y",
    stock_override: Optional[Dict[str, Any]] = None,
    navigate_to: Optional[str] = None,
) -> bool:
    """Identify stock, fetch historical OHLCV + fundamentals, store in session state."""
    meta = dict(stock_override) if stock_override else identify_stock(query_or_symbol, exchange=exchange)
    if not meta:
        st.error(f"Could not identify stock '{query_or_symbol}'.")
        return False

    yf_sym = meta["yf_symbol"]
    df = cached_historical_data(yf_sym, period=period)
    if df is None or df.empty:
        st.error(f"No historical market data returned for **{yf_sym}**. Please verify the ticker and exchange.")
        return False

    info = cached_stock_info(yf_sym)
    meta["name"] = info.get("name") or meta.get("name") or yf_sym
    meta["currency"] = info.get("currency") or ("INR" if yf_sym.endswith((".NS", ".BO")) else "USD")
    if meta.get("sector") in (None, "", "Equity") and info.get("sector") not in (None, "N/A"):
        meta["sector"] = info["sector"]

    # Reset last_run if ticker or period changed
    prev_stock = st.session_state.get("active_stock")
    if not prev_stock or prev_stock.get("yf_symbol") != yf_sym or st.session_state.get("active_period") != period:
        st.session_state["last_run"] = None

    st.session_state["active_stock"] = meta
    st.session_state["active_period"] = period
    st.session_state["df_raw"] = df
    st.session_state["stock_info"] = info

    record_search(yf_sym, meta["name"], meta.get("exchange", ""))

    if navigate_to:
        st.session_state["active_page"] = navigate_to
    return True
