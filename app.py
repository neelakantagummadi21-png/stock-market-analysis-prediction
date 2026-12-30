"""Main entrypoint for Universal AI-Powered Stock Market Analysis and Price Prediction System."""

import streamlit as st

from src.config import APP_ICON, APP_SUBTITLE, APP_TITLE
from src.database import init_db
from src.stock_identifier import format_price
from src.ui.ai_prediction import render_ai_prediction_page
from src.ui.evaluation_page import render_evaluation_page
from src.ui.home import render_home_page
from src.ui.model_comparison import render_model_comparison_page
from src.ui.prediction_history import render_prediction_history_page
from src.ui.state import init_session_state
from src.ui.stock_analysis import render_stock_analysis_page
from src.ui.stock_search import render_stock_search_page
from src.ui.styles import inject_custom_css
from src.ui.watchlist_page import render_watchlist_page

# Page config must be the first Streamlit command
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
init_session_state()
inject_custom_css()

PAGES = [
    ("Home Dashboard", "🏠"),
    ("Stock Search", "🔍"),
    ("Stock Analysis", "📊"),
    ("AI Prediction", "🤖"),
    ("Model Comparison", "⚖️"),
    ("Performance Evaluation", "📐"),
    ("Prediction History", "🗂"),
    ("Watchlist", "⭐"),
]

PAGE_NAMES = [p[0] for p in PAGES]
PAGE_ICONS = {name: icon for name, icon in PAGES}

PAGE_RENDERERS = {
    "Home Dashboard": render_home_page,
    "Stock Search": render_stock_search_page,
    "Stock Analysis": render_stock_analysis_page,
    "AI Prediction": render_ai_prediction_page,
    "Model Comparison": render_model_comparison_page,
    "Performance Evaluation": render_evaluation_page,
    "Prediction History": render_prediction_history_page,
    "Watchlist": render_watchlist_page,
}

with st.sidebar:
    st.markdown(
        f"""
        <div style="padding:6px 2px 12px 2px;border-bottom:1px solid #1E293B;margin-bottom:12px;">
            <div style="font-size:1.02rem;font-weight:800;color:#F8FAFC;line-height:1.25;">{APP_ICON} {APP_TITLE}</div>
            <div style="font-size:0.72rem;color:#8B98B1;margin-top:4px;line-height:1.3;">{APP_SUBTITLE}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    current_idx = PAGE_NAMES.index(st.session_state["active_page"]) if st.session_state["active_page"] in PAGE_NAMES else 0
    selected_page = st.radio(
        "Navigation",
        options=PAGE_NAMES,
        index=current_idx,
        format_func=lambda name: f"{PAGE_ICONS[name]}  {name}",
        label_visibility="collapsed",
    )
    if selected_page != st.session_state["active_page"]:
        st.session_state["active_page"] = selected_page
        st.rerun()

    st.markdown("---")

    # Active stock mini status panel
    active = st.session_state.get("active_stock")
    df_raw = st.session_state.get("df_raw")
    if active and df_raw is not None and not df_raw.empty:
        curr = active.get("currency", "USD")
        last_p = float(df_raw["Close"].dropna().iloc[-1])
        last_d = df_raw.index[-1].strftime("%Y-%m-%d")
        run_status = "✅ Forecast Ready" if (
            st.session_state.get("last_run")
            and st.session_state["last_run"]["stock_meta"]["yf_symbol"] == active["yf_symbol"]
        ) else "⏳ Not Forecasted Yet"

        st.markdown(
            f"""
            <div class="stock-mini-card">
                <div style="font-size:0.72rem;color:#38BDF8;font-weight:600;text-transform:uppercase;">Active Stock</div>
                <div style="font-size:1rem;font-weight:700;color:#F8FAFC;margin-top:2px;">{active['yf_symbol']}</div>
                <div style="font-size:0.78rem;color:#94A3B8;">{active.get('name', '')[:26]} · {active.get('exchange', '')}</div>
                <div style="font-size:1.1rem;font-weight:700;color:#E6EDF7;margin-top:6px;">{format_price(last_p, curr)}</div>
                <div style="font-size:0.72rem;color:#8B98B1;">As of {last_d} · {len(df_raw):,} rows</div>
                <div style="font-size:0.74rem;color:#10B981;margin-top:4px;">{run_status}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.caption("No active stock selected yet. Search any company or pick a quick launch stock on Home Dashboard.")

    st.markdown("---")
    st.caption(
        "**Disclaimer:** Quantitative model estimates are for research & educational use only — not financial advice."
    )

# Render active page
PAGE_RENDERERS[st.session_state["active_page"]]()
