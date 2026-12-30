"""Page 1: Home Dashboard — Indian & International Market Overview, Trends, and Quick Launch."""

import streamlit as st

from src.charts import plot_sparkline
from src.config import FEATURED_STOCKS, STOCK_CATALOG
from src.database import get_predictions_df, get_recent_searches, get_watchlist_df
from src.stock_identifier import format_price
from src.ui.state import cached_batch_quotes, cached_market_overview, load_stock_into_session
from src.ui.styles import render_section_header

CATALOG_MAP = {item["yf_symbol"]: item for item in STOCK_CATALOG}


def render_home_page() -> None:
    # Hero Banner
    st.markdown(
        """
        <div class="hero-card">
            <div style="margin-bottom:8px;">
                <span class="badge badge-blue">INDIAN (NSE/BSE)</span>
                <span class="badge badge-purple">GLOBAL (NASDAQ/NYSE/LSE/TSE)</span>
                <span class="badge badge-green">11 AI MODELS + ENSEMBLE</span>
                <span class="badge badge-amber">LIVE DATA · ZERO CSV UPLOADS</span>
            </div>
            <div class="hero-title">STOCK MARKET ANALYSIS &amp; PREDICTION</div>
            <p class="hero-sub" style="font-size:1.06rem;color:#E2E8F0;font-weight:500;margin-bottom:4px;">
                Using Statistical, Machine Learning and Deep Learning Techniques
            </p>
            <p class="hero-sub">
                Automated market data retrieval, technical indicator intelligence, ensemble forecasting,
                historical prediction verification, and a grounded AI Financial Market Analyst.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick launch search bar
    q_col1, q_col2, q_col3 = st.columns([3.2, 1.4, 1.2])
    with q_col1:
        quick_query = st.text_input(
            "Quick Launch Stock",
            placeholder="Enter company name or ticker — e.g. NVIDIA, NVDA, Reliance, TCS, Infosys, Apple...",
            label_visibility="collapsed",
        )
    with q_col2:
        quick_exch = st.selectbox(
            "Exchange",
            ["AUTO", "NASDAQ", "NYSE", "NSE", "BSE", "LSE", "TSE", "HKEX", "TSX", "XETRA"],
            label_visibility="collapsed",
        )
    with q_col3:
        if st.button("Analyze Stock →", type="primary", width="stretch"):
            if quick_query.strip():
                with st.spinner("Identifying stock & retrieving live historical data..."):
                    if load_stock_into_session(
                        quick_query,
                        exchange=quick_exch,
                        period="5y",
                        navigate_to="Stock Analysis",
                    ):
                        st.rerun()
            else:
                st.warning("Please enter a company name or ticker symbol.")

    # Quick pills for iconic stocks
    pill_cols = st.columns(7)
    quick_picks = [
        ("NVDA", "NASDAQ"),
        ("AAPL", "NASDAQ"),
        ("MSFT", "NASDAQ"),
        ("RELIANCE", "NSE"),
        ("TCS", "NSE"),
        ("INFY", "NSE"),
        ("HDFCBANK", "NSE"),
    ]
    for col, (sym, exch) in zip(pill_cols, quick_picks):
        if col.button(f"{sym} ({exch})", key=f"qp_{sym}_{exch}", width="stretch"):
            with st.spinner(f"Loading {sym}..."):
                if load_stock_into_session(sym, exchange=exch, period="5y", navigate_to="Stock Analysis"):
                    st.rerun()

    st.markdown("---")

    # Platform summary KPIs from SQLite
    wl_df = get_watchlist_df()
    preds_df = get_predictions_df(limit=1000)
    verified_cnt = int((preds_df["status"] == "VERIFIED").sum()) if not preds_df.empty else 0
    pending_cnt = int((preds_df["status"] == "PENDING").sum()) if not preds_df.empty else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Supported Base Models", "11 + 2 Ensembles", "ARIMA · 5 ML · 5 DL")
    k2.metric("Watchlist Stocks", f"{len(wl_df)}", "Live monitored")
    k3.metric("Logged Predictions", f"{len(preds_df)}", f"{pending_cnt} pending")
    k4.metric("Verified Predictions", f"{verified_cnt}", "Checked vs actuals")

    st.markdown("")

    # Market Overview — Indian & International Indices
    render_section_header(
        "Global & Indian Market Overview",
        "Live benchmark index snapshots with 30-day price trend sparklines (cached 10 min).",
    )
    with st.spinner("Fetching benchmark indices..."):
        overview, _ = cached_market_overview()

    tab_india, tab_intl = st.tabs(["🇮🇳 Indian Markets (NSE / BSE)", "🌐 International Markets"])
    for tab, region in [(tab_india, "India"), (tab_intl, "International")]:
        with tab:
            indices = overview.get(region, [])
            cols = st.columns(len(indices) if indices else 1)
            for col, idx_data in zip(cols, indices):
                with col:
                    price = idx_data.get("price")
                    chg_pct = idx_data.get("change_pct", 0.0)
                    m_pct = idx_data.get("month_change_pct", 0.0)
                    positive = chg_pct >= 0
                    val_str = f"{price:,.2f}" if price is not None else "Unavailable"
                    st.metric(
                        idx_data["name"],
                        val_str,
                        f"{chg_pct:+.2f}% (1D) · {m_pct:+.1f}% (1M)",
                    )
                    spark = idx_data.get("sparkline", [])
                    if spark:
                        st.plotly_chart(
                            plot_sparkline(spark, positive=positive, height=62),
                            width="stretch",
                            config={"displayModeBar": False},
                            key=f"spark_idx_{idx_data['symbol']}",
                        )

    st.markdown("")

    # Featured Stock Movers
    render_section_header(
        "Featured Stocks — One-Click AI Analysis",
        "Select any bellwether Indian or international company to inspect charts and generate forecasts.",
    )
    feat_syms = tuple(FEATURED_STOCKS["India"] + FEATURED_STOCKS["International"])
    quotes = cached_batch_quotes(feat_syms)

    f_col_in, f_col_us = st.columns(2)
    for parent_col, label, sym_list in [
        (f_col_in, "🇮🇳 Indian Large-Caps (NSE)", FEATURED_STOCKS["India"]),
        (f_col_us, "🌐 Global Leaders (NASDAQ / NYSE)", FEATURED_STOCKS["International"]),
    ]:
        with parent_col:
            st.markdown(f"**{label}**")
            for sym in sym_list:
                meta = CATALOG_MAP.get(sym, {"name": sym, "symbol": sym.split(".")[0], "exchange": "NSE" if sym.endswith(".NS") else "NASDAQ"})
                q = quotes.get(sym, {})
                price = q.get("price")
                chg_pct = q.get("change_pct", 0.0)
                curr = q.get("currency", "INR" if sym.endswith(".NS") else "USD")
                color = "#10B981" if chg_pct >= 0 else "#EF4444"
                c1, c2, c3 = st.columns([2.3, 1.4, 1.0])
                with c1:
                    st.markdown(f"**{meta['name']}**  \n<span class='small-muted'>{sym} · {meta['exchange']}</span>", unsafe_allow_html=True)
                with c2:
                    p_txt = format_price(price, curr) if price is not None else "—"
                    st.markdown(f"<div style='text-align:right;font-weight:700;'>{p_txt}</div><div style='text-align:right;font-size:0.8rem;color:{color};'>{chg_pct:+.2f}%</div>", unsafe_allow_html=True)
                with c3:
                    if st.button("Open", key=f"feat_open_{sym}", width="stretch"):
                        with st.spinner(f"Loading {sym}..."):
                            if load_stock_into_session(sym, period="5y", stock_override=dict(meta), navigate_to="Stock Analysis"):
                                st.rerun()

    # Recent searches
    recents = get_recent_searches(limit=6)
    if recents:
        st.markdown("---")
        render_section_header("Recently Analyzed")
        r_cols = st.columns(len(recents))
        for col, item in zip(r_cols, recents):
            label = f"{item['yf_symbol']}"
            if col.button(label, key=f"recent_{item['yf_symbol']}", width="stretch"):
                with st.spinner(f"Loading {item['yf_symbol']}..."):
                    if load_stock_into_session(item["yf_symbol"], period="5y", navigate_to="Stock Analysis"):
                        st.rerun()
