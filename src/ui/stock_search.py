"""Page 2: Stock Search — identify by company name or ticker, select exchange, preview & export OHLCV."""

import streamlit as st

from src.config import EXCHANGES
from src.data_collector import format_large_number
from src.database import add_to_watchlist, is_in_watchlist, remove_from_watchlist
from src.preprocessing import clean_ohlcv_data
from src.stock_identifier import format_price, search_stocks_combined
from src.ui.state import load_stock_into_session
from src.ui.styles import render_section_header


def render_stock_search_page() -> None:
    render_section_header(
        "Stock Search & Automatic Data Collection",
        "Search any Indian (NSE/BSE) or International company by name or ticker symbol — no CSV uploads required.",
    )

    c1, c2, c3, c4 = st.columns([2.8, 1.3, 1.1, 1.1])
    with c1:
        query = st.text_input(
            "Company Name or Ticker Symbol",
            value="",
            placeholder="e.g. NVIDIA, Reliance, TCS, Infosys, Apple, Toyota, SAP...",
        )
    with c2:
        exch_filter = st.selectbox("Exchange", ["ALL"] + list(EXCHANGES.keys()))
    with c3:
        period = st.selectbox("Historical Period", ["1y", "2y", "3y", "5y", "10y", "max"], index=3)
    with c4:
        online_lookup = st.checkbox("Live API Lookup", value=True, help="Search Yahoo Finance live for symbols outside the built-in catalog.")

    # Direct ticker retrieval button
    btn_col1, btn_col2 = st.columns([1.4, 4.6])
    with btn_col1:
        direct_fetch = st.button("Fetch Directly", type="primary", width="stretch")
    if direct_fetch:
        if query.strip():
            exch_arg = "AUTO" if exch_filter == "ALL" else exch_filter
            with st.spinner(f"Retrieving {query} historical data..."):
                if load_stock_into_session(query, exchange=exch_arg, period=period):
                    st.success(f"Loaded **{st.session_state['active_stock']['name']} ({st.session_state['active_stock']['yf_symbol']})**!")
        else:
            st.warning("Enter a ticker or company name first.")

    st.markdown("#### Matching Stocks")
    matches = search_stocks_combined(query, exchange_filter=exch_filter, online=online_lookup)

    if not matches:
        st.info("No matches found. Try enabling Live API Lookup or typing the exact Yahoo Finance ticker (e.g. `NVDA`, `RELIANCE.NS`).")
    else:
        for i, item in enumerate(matches[:12]):
            col_a, col_b, col_c, col_d = st.columns([2.6, 1.1, 1.4, 1.3])
            with col_a:
                st.markdown(f"**{item['name']}**  \n<span class='small-muted'>{item.get('sector', 'Equity')} · {item.get('region', '')}</span>", unsafe_allow_html=True)
            with col_b:
                st.markdown(f"`{item['yf_symbol']}`  \n<span class='small-muted'>{item['exchange']}</span>", unsafe_allow_html=True)
            with col_c:
                if st.button("Load & Analyze", key=f"load_{item['yf_symbol']}_{i}", type="secondary", width="stretch"):
                    with st.spinner(f"Fetching {item['yf_symbol']} ({period})..."):
                        if load_stock_into_session(item["yf_symbol"], period=period, stock_override=dict(item)):
                            st.success(f"Loaded **{item['yf_symbol']}** — switch to Stock Analysis or AI Prediction anytime!")
            with col_d:
                if st.button("Run AI Forecast →", key=f"fc_{item['yf_symbol']}_{i}", width="stretch"):
                    with st.spinner(f"Fetching {item['yf_symbol']}..."):
                        if load_stock_into_session(item["yf_symbol"], period=period, stock_override=dict(item), navigate_to="AI Prediction"):
                            st.rerun()

    # Active Stock Preview
    active = st.session_state.get("active_stock")
    df_raw = st.session_state.get("df_raw")
    info = st.session_state.get("stock_info") or {}

    if active and df_raw is not None and not df_raw.empty:
        st.markdown("---")
        df_clean, report = clean_ohlcv_data(df_raw)
        curr = active.get("currency", "USD")
        yf_sym = active["yf_symbol"]

        h1, h2, h3 = st.columns([3.5, 1.2, 1.2])
        with h1:
            st.markdown(f"### {active['name']} (`{yf_sym}` · {active['exchange']})")
            st.markdown(f"<span class='small-muted'>{info.get('sector', 'N/A')} · {info.get('industry', 'N/A')} · Currency: {curr}</span>", unsafe_allow_html=True)
        with h2:
            if is_in_watchlist(yf_sym):
                if st.button("★ In Watchlist", width="stretch"):
                    remove_from_watchlist(yf_sym)
                    st.rerun()
            else:
                if st.button("☆ Add to Watchlist", width="stretch"):
                    add_to_watchlist(
                        yf_symbol=yf_sym,
                        company_name=active["name"],
                        symbol=active.get("symbol", yf_sym.split(".")[0]),
                        exchange=active.get("exchange", ""),
                        sector=info.get("sector", ""),
                        region=active.get("region", ""),
                    )
                    st.rerun()
        with h3:
            if st.button("Go to AI Prediction →", type="primary", width="stretch"):
                st.session_state["active_page"] = "AI Prediction"
                st.rerun()

        # Key Fundamentals
        last_close = float(df_clean["Close"].iloc[-1])
        prev_close = float(df_clean["Close"].iloc[-2]) if len(df_clean) >= 2 else last_close
        chg_pct = (last_close - prev_close) / prev_close * 100.0 if prev_close else 0.0

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Latest Close", format_price(last_close, curr), f"{chg_pct:+.2f}%")
        m2.metric("Market Cap", format_large_number(info.get("market_cap"), curr))
        m3.metric("P/E Ratio", f"{info['pe_ratio']:.2f}" if info.get("pe_ratio") else "N/A")
        m4.metric("52W High", format_price(info.get("fifty_two_week_high"), curr))
        m5.metric("52W Low", format_price(info.get("fifty_two_week_low"), curr))

        if info.get("summary"):
            with st.expander("Company Business Profile"):
                st.write(info["summary"])

        # Data quality & preprocessing summary
        with st.expander("Retrieved Dataset & Preprocessing Summary", expanded=True):
            q1, q2, q3, q4, q5 = st.columns(5)
            q1.metric("Trading Days", f"{report['clean_rows']:,}")
            q2.metric("Start Date", df_clean.index[0].strftime("%Y-%m-%d"))
            q3.metric("End Date", df_clean.index[-1].strftime("%Y-%m-%d"))
            q4.metric("Missing Values Filled", f"{report['missing_filled']}")
            q5.metric("Duplicates Removed", f"{report['duplicates_removed']}")

            st.dataframe(df_clean.tail(25).sort_index(ascending=False), width="stretch")
            csv_bytes = df_clean.to_csv().encode("utf-8")
            st.download_button(
                label=f"Download {yf_sym} Historical Data (CSV)",
                data=csv_bytes,
                file_name=f"{yf_sym}_historical.csv",
                mime="text/csv",
            )
