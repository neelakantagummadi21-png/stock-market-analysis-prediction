"""Page 8: Watchlist — Save & monitor favorite Indian and International stocks with live quotes."""

import streamlit as st

from src.charts import plot_sparkline
from src.config import EXCHANGES
from src.database import add_to_watchlist, get_watchlist_df, remove_from_watchlist, update_watchlist_notes
from src.stock_identifier import format_price, identify_stock
from src.ui.state import cached_batch_quotes, load_stock_into_session
from src.ui.styles import render_section_header


def render_watchlist_page() -> None:
    render_section_header(
        "Personal Stock Watchlist",
        "Monitor your favorite Indian (NSE/BSE) and International stocks with live prices, 1D/1M moves, and trend sparklines.",
    )

    # Add new stock form
    with st.expander("➕ Add Stock to Watchlist", expanded=False):
        a1, a2, a3, a4 = st.columns([2.2, 1.2, 2.0, 1.1])
        with a1:
            add_query = st.text_input("Company or Ticker", placeholder="e.g. MSFT, Infosys, Tata Motors, AMD...")
        with a2:
            add_exch = st.selectbox("Exchange", ["AUTO"] + list(EXCHANGES.keys()), key="wl_exch")
        with a3:
            add_note = st.text_input("Personal Note (optional)", placeholder="e.g. Earnings next week")
        with a4:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            if st.button("Add", type="primary", width="stretch"):
                if add_query.strip():
                    meta = identify_stock(add_query, exchange=add_exch)
                    if meta:
                        add_to_watchlist(
                            yf_symbol=meta["yf_symbol"],
                            company_name=meta["name"],
                            symbol=meta["symbol"],
                            exchange=meta["exchange"],
                            sector=meta.get("sector", ""),
                            region=meta.get("region", ""),
                            notes=add_note,
                        )
                        st.success(f"Added **{meta['name']} ({meta['yf_symbol']})** to watchlist!")
                        st.rerun()
                else:
                    st.warning("Enter a stock name or ticker.")

    wl_df = get_watchlist_df()
    if wl_df.empty:
        st.info("Your watchlist is empty. Add stocks above or from the **Stock Search** page.")
        return

    syms = tuple(wl_df["yf_symbol"].tolist())
    with st.spinner("Refreshing live quotes..."):
        quotes = cached_batch_quotes(syms)

    # Region filter
    reg_filter = st.radio("Filter Region", ["All", "India", "International"], horizontal=True)
    if reg_filter != "All":
        wl_df = wl_df[wl_df["region"] == reg_filter]

    for _, row in wl_df.iterrows():
        yf_sym = row["yf_symbol"]
        q = quotes.get(yf_sym, {})
        price = q.get("price")
        chg_pct = q.get("change_pct", 0.0)
        m_pct = q.get("month_change_pct", 0.0)
        curr = q.get("currency", "INR" if yf_sym.endswith((".NS", ".BO")) else "USD")
        spark = q.get("sparkline", [])
        positive = chg_pct >= 0
        color = "#10B981" if positive else "#EF4444"

        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([2.1, 1.3, 1.4, 1.3, 0.9])
            with c1:
                st.markdown(
                    f"**{row['company_name']}** (`{yf_sym}`)  \n"
                    f"<span class='small-muted'>{row['exchange']} · {row.get('sector') or 'Equity'}</span>",
                    unsafe_allow_html=True,
                )
                if row.get("notes"):
                    st.caption(f"📝 {row['notes']}")
            with c2:
                p_txt = format_price(price, curr) if price is not None else "Unavailable"
                st.markdown(
                    f"<div style='font-size:1.15rem;font-weight:700;'>{p_txt}</div>"
                    f"<div style='font-size:0.82rem;color:{color};'>{chg_pct:+.2f}% (1D) · {m_pct:+.1f}% (1M)</div>",
                    unsafe_allow_html=True,
                )
            with c3:
                if spark:
                    st.plotly_chart(
                        plot_sparkline(spark, positive=positive, height=58),
                        width="stretch",
                        config={"displayModeBar": False},
                        key=f"wl_spark_{yf_sym}",
                    )
            with c4:
                if st.button("Analyze", key=f"wl_an_{yf_sym}", type="primary", width="stretch"):
                    override = {
                        "yf_symbol": yf_sym,
                        "name": row["company_name"],
                        "symbol": row["symbol"],
                        "exchange": row["exchange"],
                        "sector": row.get("sector", ""),
                        "region": row.get("region", ""),
                    }
                    with st.spinner(f"Loading {yf_sym}..."):
                        if load_stock_into_session(yf_sym, period="5y", stock_override=override, navigate_to="Stock Analysis"):
                            st.rerun()
                if st.button("AI Forecast", key=f"wl_fc_{yf_sym}", width="stretch"):
                    override = {
                        "yf_symbol": yf_sym,
                        "name": row["company_name"],
                        "symbol": row["symbol"],
                        "exchange": row["exchange"],
                        "sector": row.get("sector", ""),
                        "region": row.get("region", ""),
                    }
                    with st.spinner(f"Loading {yf_sym}..."):
                        if load_stock_into_session(yf_sym, period="5y", stock_override=override, navigate_to="AI Prediction"):
                            st.rerun()
            with c5:
                if st.button("Remove", key=f"wl_rm_{yf_sym}", width="stretch"):
                    remove_from_watchlist(yf_sym)
                    st.rerun()
                with st.popover("Note"):
                    new_note = st.text_input("Edit note", value=row.get("notes", ""), key=f"wl_nt_{yf_sym}")
                    if st.button("Save", key=f"wl_ns_{yf_sym}"):
                        update_watchlist_notes(yf_sym, new_note)
                        st.rerun()
