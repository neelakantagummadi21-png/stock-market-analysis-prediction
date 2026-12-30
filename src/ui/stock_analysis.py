"""Page 3: Stock Analysis — Candlesticks, Moving Averages, Bollinger Bands, Volume, RSI, MACD, and Signals."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.charts import plot_candlestick_chart, plot_rsi_macd
from src.config import COLORS
from src.preprocessing import clean_ohlcv_data
from src.stock_identifier import format_price
from src.technical_analysis import add_technical_indicators, analyze_technical_signals
from src.ui.state import load_stock_into_session
from src.ui.styles import render_section_header


def render_stock_analysis_page() -> None:
    active = st.session_state.get("active_stock")
    df_raw = st.session_state.get("df_raw")

    if not active or df_raw is None or df_raw.empty:
        st.info("No stock loaded yet. Load NVIDIA (NVDA) below or pick any stock in **Stock Search**.")
        c1, c2, c3 = st.columns(3)
        if c1.button("Load NVIDIA (NVDA)", type="primary", width="stretch"):
            load_stock_into_session("NVDA", exchange="NASDAQ", period="5y")
            st.rerun()
        if c2.button("Load Reliance Industries (NSE)", width="stretch"):
            load_stock_into_session("RELIANCE", exchange="NSE", period="5y")
            st.rerun()
        if c3.button("Load TCS (NSE)", width="stretch"):
            load_stock_into_session("TCS", exchange="NSE", period="5y")
            st.rerun()
        return

    df_clean, _ = clean_ohlcv_data(df_raw)
    df_ind = add_technical_indicators(df_clean)
    signals = analyze_technical_signals(df_ind)
    curr = active.get("currency", "USD")
    sym = active["yf_symbol"]

    # Header & Period zoom
    hdr_l, hdr_r = st.columns([3.5, 1.5])
    with hdr_l:
        render_section_header(
            f"{active['name']} ({sym} · {active['exchange']}) — Technical Analysis",
            "Historical price structure, volume dynamics, technical indicators, and rule-based market bias.",
        )
    with hdr_r:
        if st.button("Generate AI Forecast →", type="primary", width="stretch"):
            st.session_state["active_page"] = "AI Prediction"
            st.rerun()

    last_close = float(df_ind["Close"].iloc[-1])
    prev_close = float(df_ind["Close"].iloc[-2]) if len(df_ind) >= 2 else last_close
    chg = last_close - prev_close
    chg_pct = (chg / prev_close) * 100.0 if prev_close else 0.0

    # Top KPI strip
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Close Price", format_price(last_close, curr), f"{chg_pct:+.2f}% (1D)")
    k2.metric("Technical Bias", signals["overall_bias"], f"Score {signals['score']:+d}/{signals['max_score']}")
    k3.metric("RSI (14)", f"{signals['rsi']:.1f}", "Overbought" if signals["rsi"] >= 70 else ("Oversold" if signals["rsi"] <= 30 else "Normal"))
    k4.metric("5D / 20D Return", f"{signals['roc_5']:+.2f}%", f"{signals['roc_20']:+.2f}% (20D)")
    k5.metric("Annualized Vol", f"{signals['volatility_annualized_pct']:.1f}%", f"ATR {signals['atr_pct']:.2f}%")
    k6.metric("ADX (14)", f"{signals['adx']:.1f}", signals["trend_strength"].split("/")[0].strip())

    # Chart Controls
    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.8, 1.0, 1.0, 1.0])
    with ctrl1:
        view_window = st.select_slider(
            "Chart Window",
            options=["1M", "3M", "6M", "1Y", "2Y", "ALL"],
            value="1Y",
        )
    with ctrl2:
        show_sma = st.checkbox("SMA 20/50/200", value=True)
    with ctrl3:
        show_ema = st.checkbox("EMA 12/26", value=False)
    with ctrl4:
        show_bb = st.checkbox("Bollinger Bands", value=True)

    window_map = {"1M": 22, "3M": 66, "6M": 130, "1Y": 252, "2Y": 504, "ALL": len(df_ind)}
    df_view = df_ind.tail(window_map[view_window])

    st.plotly_chart(
        plot_candlestick_chart(df_view, sym, currency=curr, show_sma=show_sma, show_ema=show_ema, show_bb=show_bb),
        width="stretch",
    )

    tab_osc, tab_sig, tab_dist, tab_raw = st.tabs([
        "📊 RSI & MACD Oscillators",
        "🧭 Technical Scorecard & Levels",
        "📉 Returns & Volatility",
        "📋 Indicator Table",
    ])

    with tab_osc:
        st.plotly_chart(plot_rsi_macd(df_view), width="stretch")

    with tab_sig:
        sc1, sc2 = st.columns([2.2, 1.2])
        with sc1:
            st.markdown("#### Live Indicator Signals")
            st.dataframe(pd.DataFrame(signals["signals"]), width="stretch", hide_index=True)
        with sc2:
            st.markdown("#### Support & Resistance Zones")
            st.metric("20D Resistance", format_price(signals["resistance_20"], curr))
            st.metric("20D Support", format_price(signals["support_20"], curr))
            st.metric("60D Resistance", format_price(signals["resistance_60"], curr))
            st.metric("60D Support", format_price(signals["support_60"], curr))

    with tab_dist:
        rets = df_view["Daily_Return"].dropna()
        d1, d2 = st.columns(2)
        with d1:
            fig_h = go.Figure(
                go.Histogram(x=rets, nbinsx=35, marker_color=COLORS["primary"], opacity=0.82)
            )
            fig_h.add_vline(x=0, line_dash="dash", line_color=COLORS["muted"])
            fig_h.update_layout(
                title=f"Daily Return Distribution ({view_window})",
                xaxis_title="Daily Return (%)",
                yaxis_title="Sessions",
                height=340,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor=COLORS["bg_card"],
                font=dict(color=COLORS["text"]),
            )
            st.plotly_chart(fig_h, width="stretch")
        with d2:
            fig_v = go.Figure(
                go.Scatter(x=df_view.index, y=df_view["Volatility_20"], mode="lines", line=dict(color=COLORS["warning"], width=2), fill="tozeroy", fillcolor="rgba(245,158,11,0.12)")
            )
            fig_v.update_layout(
                title="20-Day Rolling Annualized Volatility (%)",
                yaxis_title="Volatility (%)",
                height=340,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor=COLORS["bg_card"],
                font=dict(color=COLORS["text"]),
            )
            st.plotly_chart(fig_v, width="stretch")

        # Return summary stats
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Avg Daily Return", f"{rets.mean():+.3f}%")
        s2.metric("Best Single Day", f"{rets.max():+.2f}%")
        s3.metric("Worst Single Day", f"{rets.min():+.2f}%")
        win_rate = float(np.mean(rets > 0) * 100.0) if len(rets) else 0.0
        s4.metric("Positive Sessions", f"{win_rate:.1f}%")

    with tab_raw:
        cols_show = [c for c in ["Open", "High", "Low", "Close", "Volume", "SMA_20", "SMA_50", "EMA_12", "RSI_14", "MACD", "BB_Upper", "BB_Lower", "ATR_14"] if c in df_ind.columns]
        st.dataframe(df_ind[cols_show].tail(60).sort_index(ascending=False), width="stretch")
