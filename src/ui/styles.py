"""Custom CSS styling and reusable UI cards for a refined dark financial terminal look."""

import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Clean spacing & typography */
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }
        h1, h2, h3 {
            letter-spacing: -0.02em;
        }
        /* Metric card styling */
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, #131926 0%, #0F1521 100%);
            border: 1px solid #232D42;
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.78rem !important;
            color: #8B98B1 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.38rem !important;
            font-weight: 700 !important;
            color: #E6EDF7 !important;
        }
        /* Sidebar polish */
        section[data-testid="stSidebar"] {
            background: #0D121D;
            border-right: 1px solid #1E293B;
        }
        /* Hero banner */
        .hero-card {
            background: linear-gradient(135deg, #131D33 0%, #0F172A 55%, #1B1530 100%);
            border: 1px solid #2B3956;
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 1.2rem;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
        }
        .hero-title {
            font-size: 1.85rem;
            font-weight: 800;
            color: #F8FAFC;
            margin: 0 0 6px 0;
            line-height: 1.2;
        }
        .hero-sub {
            color: #94A3B8;
            font-size: 0.96rem;
            margin: 0;
        }
        .badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            margin-right: 6px;
        }
        .badge-blue { background: rgba(56, 189, 248, 0.16); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.35); }
        .badge-green { background: rgba(16, 185, 129, 0.16); color: #10B981; border: 1px solid rgba(16, 185, 129, 0.35); }
        .badge-red { background: rgba(239, 68, 68, 0.16); color: #EF4444; border: 1px solid rgba(239, 68, 68, 0.35); }
        .badge-purple { background: rgba(244, 114, 182, 0.16); color: #F472B6; border: 1px solid rgba(244, 114, 182, 0.35); }
        .badge-amber { background: rgba(245, 158, 11, 0.16); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.35); }

        .analyst-card {
            background: linear-gradient(155deg, #131B2E 0%, #101624 100%);
            border: 1px solid #2A3650;
            border-left: 4px solid #F472B6;
            border-radius: 12px;
            padding: 18px 22px;
            margin: 12px 0;
        }
        .stock-mini-card {
            background: #131926;
            border: 1px solid #232D42;
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 10px;
        }
        .small-muted {
            color: #8B98B1;
            font-size: 0.8rem;
        }
        .disclaimer-box {
            background: rgba(245, 158, 11, 0.08);
            border: 1px solid rgba(245, 158, 11, 0.3);
            border-radius: 10px;
            padding: 10px 14px;
            font-size: 0.82rem;
            color: #FCD34D;
            margin-top: 10px;
        }
        /* Tabs polish */
        button[data-baseweb="tab"] {
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "") -> None:
    st.markdown(f"### {title}")
    if subtitle:
        st.markdown(f"<p class='small-muted' style='margin-top:-8px;margin-bottom:12px;'>{subtitle}</p>", unsafe_allow_html=True)
