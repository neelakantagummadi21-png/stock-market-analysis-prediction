"""Generate crisp, publication-grade diagrams, flowcharts, and REAL data-driven charts for PDF & PPTX."""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Ellipse, Polygon
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT_DIR = ROOT / "deliverables" / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

from src.config import ALL_BASE_MODELS
from src.data_collector import fetch_historical_data, fetch_stock_info
from src.models.ml_models import HAS_LGBM, HAS_XGB
from src.pipeline import run_full_forecast_pipeline
from src.preprocessing import clean_ohlcv_data
from src.stock_identifier import identify_stock
from src.technical_analysis import add_technical_indicators

# Professional academic color palette
NAVY = "#0F172A"
SLATE = "#1E293B"
BLUE = "#2563EB"
CYAN = "#0284C7"
CYAN_L = "#E0F2FE"
INDIGO = "#4F46E5"
INDIGO_L = "#E0E7FF"
EMERALD = "#059669"
EMERALD_L = "#D1FAE5"
AMBER = "#D97706"
AMBER_L = "#FEF3C7"
ROSE = "#E11D48"
ROSE_L = "#FFE4E6"
PURPLE = "#7C3AED"
PURPLE_L = "#EDE9FE"
GRAY = "#64748B"
GRAY_L = "#F1F5F9"
BORDER = "#CBD5E1"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = BORDER
plt.rcParams["axes.linewidth"] = 0.8


def _box(ax, x, y, w, h, title, subtitle="", fc=CYAN_L, ec=CYAN, lw=1.6, title_color=NAVY, fontsize=9.5, subsize=7.5):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.018",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3)
    ax.add_patch(p)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=subsize, color="#334155", zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color, zorder=4)


def _arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.5, style="-|>", rad=0.0, ls="-"):
    arr = FancyArrowPatch((x1, y1), (x2, y2),
                          arrowstyle=f"{style},head_length=6,head_width=4",
                          color=color, linewidth=lw, linestyle=ls,
                          connectionstyle=f"arc3,rad={rad}", zorder=2)
    ax.add_patch(arr)


def make_system_architecture():
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.96, "System Architecture — Stock Market Analysis & Prediction",
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.922, "Five-Tier Modular Pipeline Integrating Statistical, Machine Learning & Deep Learning Forecasting",
            ha="center", va="center", fontsize=9, color=GRAY)

    # Tier labels on left
    tiers = [
        (0.75, 0.13, "TIER 1\nPresentation", "#EFF6FF", BLUE),
        (0.58, 0.13, "TIER 2\nIngestion", "#ECFEFF", CYAN),
        (0.41, 0.13, "TIER 3\nProcessing", "#EEF2FF", INDIGO),
        (0.21, 0.16, "TIER 4\nAI Engine", "#FDF2F8", ROSE),
        (0.04, 0.13, "TIER 5\nStorage & Ops", "#ECFDF5", EMERALD),
    ]
    for y, h, lbl, bg, ec in tiers:
        band = FancyBboxPatch((0.02, y), 0.96, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                              facecolor=bg, edgecolor=ec, linewidth=1.0, linestyle="--", zorder=1)
        ax.add_patch(band)
        ax.text(0.085, y + h / 2, lbl, ha="center", va="center", fontsize=8.5, fontweight="bold", color=ec, zorder=2)

    # Tier 1 boxes
    _box(ax, 0.17, 0.77, 0.18, 0.09, "Home & Watchlist", "Live Index Overview", fc="white", ec=BLUE)
    _box(ax, 0.37, 0.77, 0.18, 0.09, "Search & Analysis", "Plotly Technical Charts", fc="white", ec=BLUE)
    _box(ax, 0.57, 0.77, 0.18, 0.09, "AI Prediction UI", "1D / 5D / 10D / 30D", fc="white", ec=BLUE)
    _box(ax, 0.77, 0.77, 0.18, 0.09, "Compare & History", "Metrics & Verification", fc="white", ec=BLUE)

    # Tier 2 boxes
    _box(ax, 0.17, 0.60, 0.24, 0.09, "Stock Identifier", "Fuzzy Catalog + Exchange Map\n(NSE / BSE / NASDAQ / NYSE)", fc="white", ec=CYAN)
    _box(ax, 0.44, 0.60, 0.24, 0.09, "YFinance API Collector", "Auto OHLCV + Adj Close\nNo Manual CSV Required", fc="white", ec=CYAN)
    _box(ax, 0.71, 0.60, 0.24, 0.09, "Market Metadata & Cache", "Fundamentals, Sector, Currency\nTTL Streamlit Caching", fc="white", ec=CYAN)

    # Tier 3 boxes
    _box(ax, 0.17, 0.43, 0.24, 0.09, "Data Cleaning", "Dedup, Missing Values\nNumeric Coercion & Validation", fc="white", ec=INDIGO)
    _box(ax, 0.44, 0.43, 0.24, 0.09, "Technical Analysis", "SMA, EMA, RSI, MACD,\nBB, ATR, ADX, OBV", fc="white", ec=INDIGO)
    _box(ax, 0.71, 0.43, 0.24, 0.09, "Feature Engineering", "41 Causal Features, RobustScaler\nChronological 70/15/15 Split", fc="white", ec=INDIGO)

    # Tier 4 boxes
    _box(ax, 0.17, 0.24, 0.16, 0.10, "Statistical", "ARIMA (AIC)\nKalman Updates", fc="white", ec=GRAY, fontsize=9)
    _box(ax, 0.35, 0.24, 0.19, 0.10, "Machine Learning", "Ridge, Random Forest,\nXGBoost*, LightGBM, SVR", fc="white", ec=AMBER, fontsize=9)
    _box(ax, 0.56, 0.24, 0.20, 0.10, "Deep Learning", "LSTM, GRU, BiLSTM,\nCNN-LSTM, Transformer", fc="white", ec=PURPLE, fontsize=9)
    _box(ax, 0.78, 0.24, 0.17, 0.10, "Ensemble Layer", "Inverse-RMSE Weights\n& Ridge Meta-Model", fc="#FCE7F3", ec=ROSE, fontsize=9)

    # Tier 5 boxes
    _box(ax, 0.17, 0.06, 0.24, 0.09, "Evaluation Engine", "MAE, RMSE, MAPE, DA, R²\nvs Naive Random Walk", fc="white", ec=EMERALD)
    _box(ax, 0.44, 0.06, 0.24, 0.09, "AI Financial Analyst", "Deterministic Natural-Language\nBrief from Model Outputs", fc="white", ec=EMERALD)
    _box(ax, 0.71, 0.06, 0.24, 0.09, "SQLite & Verification", "Prediction Logs, Watchlist,\nActual vs Predicted Audit", fc="white", ec=EMERALD)

    # Connecting arrows between tiers
    for x in (0.29, 0.56, 0.83):
        _arrow(ax, x, 0.75, x, 0.71, color=BLUE)
    for x in (0.29, 0.56, 0.83):
        _arrow(ax, x, 0.58, x, 0.54, color=CYAN)
    _arrow(ax, 0.41, 0.645, 0.44, 0.645, color=CYAN)
    _arrow(ax, 0.68, 0.645, 0.71, 0.645, color=CYAN)
    _arrow(ax, 0.41, 0.475, 0.44, 0.475, color=INDIGO)
    _arrow(ax, 0.68, 0.475, 0.71, 0.475, color=INDIGO)

    _arrow(ax, 0.83, 0.43, 0.25, 0.34, color=INDIGO, lw=1.1)
    _arrow(ax, 0.83, 0.43, 0.445, 0.34, color=INDIGO, lw=1.1)
    _arrow(ax, 0.83, 0.43, 0.66, 0.34, color=INDIGO, lw=1.1)

    _arrow(ax, 0.33, 0.29, 0.35, 0.29, color=ROSE, lw=1.1)
    _arrow(ax, 0.54, 0.29, 0.56, 0.29, color=ROSE, lw=1.1)
    _arrow(ax, 0.76, 0.29, 0.78, 0.29, color=ROSE, lw=1.4)

    for x in (0.29, 0.56, 0.83):
        _arrow(ax, 0.865, 0.24, x, 0.15, color=EMERALD, lw=1.1)

    ax.text(0.5, 0.012, "*XGBoost module integrated with optional runtime detection; PyTorch used as deep learning runtime backend on Python 3.14.",
            ha="center", va="center", fontsize=7.5, color=GRAY, style="italic")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig_system_architecture.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_dfd_level0():
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.94, "Level-0 Data Flow Diagram (Context Diagram)",
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.895, "High-Level External Entity Interactions with the Stock Market Analysis & Prediction System",
            ha="center", va="center", fontsize=8.8, color=GRAY)

    # Central Process Circle
    circ = Circle((0.50, 0.48), 0.165, facecolor=INDIGO_L, edgecolor=INDIGO, linewidth=2.5, zorder=3)
    ax.add_patch(circ)
    ax.text(0.50, 0.52, "0.0", ha="center", va="center", fontsize=12, fontweight="bold", color=INDIGO, zorder=4)
    ax.text(0.50, 0.455, "Stock Market\nAnalysis & Prediction\nSystem", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color=NAVY, zorder=4)

    # External entities
    _box(ax, 0.04, 0.39, 0.19, 0.18, "User /\nInvestor", "Student / Analyst\n(Web Browser)", fc=CYAN_L, ec=CYAN, lw=2.0)
    _box(ax, 0.77, 0.62, 0.19, 0.17, "Yahoo Finance\nAPI", "External Live\nMarket Data Feed", fc=EMERALD_L, ec=EMERALD, lw=2.0)
    _box(ax, 0.77, 0.19, 0.19, 0.17, "SQLite\nDatabase", "Persistent History\n& Watchlist Store", fc=AMBER_L, ec=AMBER, lw=2.0)

    # Data flows
    _arrow(ax, 0.23, 0.52, 0.34, 0.52, color=CYAN, lw=1.8)
    ax.text(0.285, 0.555, "Ticker, Exchange,\nModel & Horizon", ha="center", va="center", fontsize=7.5, color=NAVY)

    _arrow(ax, 0.34, 0.44, 0.23, 0.44, color=INDIGO, lw=1.8)
    ax.text(0.285, 0.388, "Charts, Forecasts,\nMetrics & AI Brief", ha="center", va="center", fontsize=7.5, color=NAVY)

    _arrow(ax, 0.64, 0.58, 0.77, 0.69, color=EMERALD, lw=1.8)
    ax.text(0.70, 0.678, "Ticker Query &\nDate Range", ha="center", va="center", fontsize=7.5, color=NAVY, rotation=24)

    _arrow(ax, 0.77, 0.65, 0.66, 0.54, color=EMERALD, lw=1.8)
    ax.text(0.725, 0.565, "OHLCV, Adj Close\n& Fundamentals", ha="center", va="center", fontsize=7.5, color=NAVY, rotation=24)

    _arrow(ax, 0.64, 0.39, 0.77, 0.29, color=AMBER, lw=1.8)
    ax.text(0.715, 0.37, "Save Predictions\n& Watchlist", ha="center", va="center", fontsize=7.5, color=NAVY, rotation=-22)

    _arrow(ax, 0.77, 0.24, 0.63, 0.36, color=AMBER, lw=1.8)
    ax.text(0.69, 0.26, "Past Forecasts &\nActual Verification", ha="center", va="center", fontsize=7.5, color=NAVY, rotation=-22)

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig_dfd_level0.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_dfd_level1():
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.955, "Level-1 Data Flow Diagram (Functional Decomposition)",
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)

    # Row 1: Processes 1.0 - 4.0
    procs_top = [
        (0.05, 0.66, "1.0\nStock\nIdentification", "Match name/ticker\nto exchange"),
        (0.28, 0.66, "2.0\nAuto Data\nCollection", "Fetch OHLCV via\nYFinance API"),
        (0.52, 0.66, "3.0\nData\nPreprocessing", "Clean, fill, scale\n70/15/15 split"),
        (0.76, 0.66, "4.0\nTechnical\nAnalysis", "RSI, MACD, SMA,\nEMA, BB, ADX"),
    ]
    for x, y, title, sub in procs_top:
        _box(ax, x, y, 0.19, 0.16, title, sub, fc=CYAN_L, ec=CYAN, lw=1.6, fontsize=8.8)

    # Row 2: Processes 5.0 - 8.0
    procs_bot = [
        (0.05, 0.30, "5.0\nML & DL\nPrediction", "ARIMA, RF, XGB,\nLGBM, LSTM, GRU"),
        (0.28, 0.30, "6.0\nEnsemble\nForecasting", "Weighted Avg &\nRidge Meta-Model"),
        (0.52, 0.30, "7.0\nPerformance\nEvaluation", "MAE, RMSE, MAPE,\nDA & R² Metrics"),
        (0.76, 0.30, "8.0\nAI Analyst &\nDashboard UI", "Natural-language\nreport & Plotly"),
    ]
    for x, y, title, sub in procs_bot:
        _box(ax, x, y, 0.19, 0.16, title, sub, fc=INDIGO_L, ec=INDIGO, lw=1.6, fontsize=8.8)

    # Data Stores at bottom
    _box(ax, 0.10, 0.06, 0.30, 0.10, "D1: SQLite Prediction History", "Forecasts, Target Dates, Actual Prices & Errors", fc=AMBER_L, ec=AMBER, lw=1.6, fontsize=8.8)
    _box(ax, 0.60, 0.06, 0.30, 0.10, "D2: Watchlist & Cache Store", "Saved Tickers, Notes & Recent Searches", fc=EMERALD_L, ec=EMERALD, lw=1.6, fontsize=8.8)

    # Horizontal arrows top row
    _arrow(ax, 0.24, 0.74, 0.28, 0.74)
    _arrow(ax, 0.47, 0.74, 0.52, 0.74)
    _arrow(ax, 0.71, 0.74, 0.76, 0.74)
    # Feed down from 3.0 / 4.0 to 5.0
    _arrow(ax, 0.615, 0.66, 0.145, 0.46, color=INDIGO, lw=1.4)
    _arrow(ax, 0.855, 0.66, 0.855, 0.46, color=EMERALD, lw=1.3, ls="--")
    # Horizontal arrows bottom row
    _arrow(ax, 0.24, 0.38, 0.28, 0.38)
    _arrow(ax, 0.47, 0.38, 0.52, 0.38)
    _arrow(ax, 0.71, 0.38, 0.76, 0.38)
    # To data stores
    _arrow(ax, 0.375, 0.30, 0.25, 0.16, color=AMBER, lw=1.5)
    _arrow(ax, 0.615, 0.30, 0.35, 0.16, color=AMBER, lw=1.3, ls="--")
    _arrow(ax, 0.855, 0.30, 0.75, 0.16, color=EMERALD, lw=1.5)

    ax.text(0.5, 0.87, "Raw Market Data Flow: User Input → Live API → Cleaning & Causal Indicators",
            ha="center", va="center", fontsize=8.5, color=CYAN, fontweight="bold")
    ax.text(0.5, 0.54, "Feature Vectors & Sliding Window Sequences → Multi-Model Training",
            ha="center", va="center", fontsize=8.5, color=INDIGO, fontweight="bold")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig_dfd_level1.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_use_case():
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.955, "UML Use Case Diagram", ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)

    # System boundary
    boundary = FancyBboxPatch((0.23, 0.05), 0.54, 0.84, boxstyle="round,pad=0.01,rounding_size=0.02",
                              facecolor="#F8FAFC", edgecolor=NAVY, linewidth=2.0, zorder=1)
    ax.add_patch(boundary)
    ax.text(0.50, 0.86, "Stock Market Analysis & Prediction System",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    def draw_actor(x, y, label, color=BLUE):
        ax.add_patch(Circle((x, y + 0.065), 0.024, facecolor="white", edgecolor=color, linewidth=2.0, zorder=4))
        ax.plot([x, x], [y + 0.041, y - 0.01], color=color, lw=2.0, zorder=4)
        ax.plot([x - 0.028, x + 0.028], [y + 0.022, y + 0.022], color=color, lw=2.0, zorder=4)
        ax.plot([x, x - 0.025], [y - 0.01, y - 0.055], color=color, lw=2.0, zorder=4)
        ax.plot([x, x + 0.025], [y - 0.01, y - 0.055], color=color, lw=2.0, zorder=4)
        ax.text(x, y - 0.088, label, ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)

    draw_actor(0.10, 0.52, "Investor /\nEnd User", BLUE)
    draw_actor(0.90, 0.67, "Yahoo Finance\nAPI", EMERALD)
    draw_actor(0.90, 0.30, "Researcher /\nEvaluator", PURPLE)

    use_cases = [
        (0.50, 0.77, "Search Stock & Select Exchange"),
        (0.50, 0.67, "Retrieve Historical OHLCV Data"),
        (0.50, 0.57, "View Candlesticks & Technical Indicators"),
        (0.50, 0.47, "Run ML, DL & Statistical Forecasts"),
        (0.50, 0.37, "Compare Models & Ensemble Weights"),
        (0.50, 0.27, "Inspect Evaluation Metrics & AI Analyst"),
        (0.50, 0.17, "Manage Watchlist & Verify Predictions"),
    ]
    for cx, cy, txt in use_cases:
        el = Ellipse((cx, cy), 0.46, 0.072, facecolor="white", edgecolor=INDIGO, linewidth=1.6, zorder=3)
        ax.add_patch(el)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.8, color=NAVY, fontweight="bold", zorder=4)
        # Connect left actor
        ax.plot([0.13, 0.27], [0.52, cy], color=BLUE, lw=1.0, alpha=0.65, zorder=2)

    # Connect right actors
    for cy in (0.67, 0.17):
        ax.plot([0.87, 0.73], [0.67, cy], color=EMERALD, lw=1.2, alpha=0.8, zorder=2)
    for cy in (0.47, 0.37, 0.27, 0.17):
        ax.plot([0.87, 0.73], [0.30, cy], color=PURPLE, lw=1.1, alpha=0.75, zorder=2)

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig_use_case.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_flowchart():
    fig, ax = plt.subplots(figsize=(8.6, 8.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.968, "System Execution Flowchart", ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)

    def oval(y, txt, fc=EMERALD_L, ec=EMERALD):
        p = FancyBboxPatch((0.32, y - 0.028), 0.36, 0.056, boxstyle="round,pad=0.005,rounding_size=0.028",
                           facecolor=fc, edgecolor=ec, lw=1.8, zorder=3)
        ax.add_patch(p)
        ax.text(0.5, y, txt, ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY, zorder=4)

    def diamond(y, txt):
        pts = [(0.50, y + 0.044), (0.69, y), (0.50, y - 0.044), (0.31, y)]
        ax.add_patch(Polygon(pts, facecolor=AMBER_L, edgecolor=AMBER, lw=1.8, zorder=3))
        ax.text(0.5, y, txt, ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY, zorder=4)

    def step(y, txt, fc=CYAN_L, ec=CYAN):
        _box(ax, 0.27, y - 0.032, 0.46, 0.064, txt, fc=fc, ec=ec, lw=1.6, fontsize=8.8)

    oval(0.905, "START — Open Web Dashboard")
    step(0.815, "User Enters Stock Name / Ticker & Exchange")
    step(0.725, "Fetch Historical OHLCV Data via YFinance API")
    diamond(0.625, "Valid Data\nRetrieved?")
    step(0.520, "Clean Data, Fill Missing, Compute Indicators", fc=INDIGO_L, ec=INDIGO)
    step(0.430, "Engineer 41 Features & Split 70/15/15 (No Leakage)", fc=INDIGO_L, ec=INDIGO)
    step(0.340, "Train ARIMA + ML (RF/XGB/LGBM/SVR) + DL Models", fc=PURPLE_L, ec=PURPLE)
    step(0.250, "Build Weighted & Meta-Model Ensembles + 90% CI", fc=ROSE_L, ec=ROSE)
    step(0.160, "Evaluate (MAE, RMSE, MAPE, DA, R²) & AI Analyst", fc=EMERALD_L, ec=EMERALD)
    diamond(0.072, "Log to SQLite\nfor Verification?")

    # Error box on right
    _box(ax, 0.76, 0.593, 0.20, 0.064, "Show Error &\nRetry Input", fc=ROSE_L, ec=ROSE, lw=1.5, fontsize=8.2)
    _arrow(ax, 0.69, 0.625, 0.76, 0.625, color=ROSE)
    ax.text(0.725, 0.642, "No", fontsize=7.8, color=ROSE, ha="center", fontweight="bold")
    _arrow(ax, 0.86, 0.657, 0.73, 0.815, color=ROSE, rad=0.25, ls="--")

    # Main vertical arrows
    ys = [0.877, 0.783, 0.693, 0.581, 0.488, 0.398, 0.308, 0.218, 0.128]
    y_ends = [0.847, 0.757, 0.669, 0.552, 0.462, 0.372, 0.282, 0.192, 0.116]
    for y1, y2 in zip(ys, y_ends):
        _arrow(ax, 0.5, y1, 0.5, y2)
    ax.text(0.525, 0.568, "Yes", fontsize=7.8, color=EMERALD, fontweight="bold")

    # End / SQLite branch
    _box(ax, 0.04, 0.042, 0.20, 0.060, "Save to DB &\nVerify Later", fc=EMERALD_L, ec=EMERALD, lw=1.5, fontsize=8.0)
    _arrow(ax, 0.31, 0.072, 0.24, 0.072, color=EMERALD)
    ax.text(0.275, 0.090, "Yes", fontsize=7.8, color=EMERALD, ha="center", fontweight="bold")
    _box(ax, 0.76, 0.042, 0.20, 0.060, "Display Charts\n& END", fc=GRAY_L, ec=GRAY, lw=1.5, fontsize=8.0)
    _arrow(ax, 0.69, 0.072, 0.76, 0.072, color=GRAY)
    ax.text(0.725, 0.090, "No", fontsize=7.8, color=GRAY, ha="center", fontweight="bold")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig_flowchart.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_methodology_split():
    fig, ax = plt.subplots(figsize=(10.5, 3.6), dpi=220)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(50, 9.0, "Leak-Free Chronological Time-Series Split & Scaling Protocol",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)

    # Timeline bars
    ax.add_patch(FancyBboxPatch((4, 4.3), 62, 2.2, boxstyle="round,pad=0.1,rounding_size=0.4", facecolor=BLUE, edgecolor=NAVY, lw=1.2))
    ax.add_patch(FancyBboxPatch((66.5, 4.3), 13.5, 2.2, boxstyle="round,pad=0.1,rounding_size=0.4", facecolor=AMBER, edgecolor=NAVY, lw=1.2))
    ax.add_patch(FancyBboxPatch((80.5, 4.3), 13.5, 2.2, boxstyle="round,pad=0.1,rounding_size=0.4", facecolor=EMERALD, edgecolor=NAVY, lw=1.2))

    ax.text(35, 5.4, "TRAINING SET (70%)\nFit Models & RobustScaler ONLY Here", ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
    ax.text(73.25, 5.4, "VAL (15%)\nEarly Stop &\nEnsemble Wts", ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")
    ax.text(87.25, 5.4, "TEST (15%)\nUnseen Final\nEvaluation", ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")

    # Timeline axis
    _arrow(ax, 4, 3.2, 95, 3.2, color=NAVY, lw=1.8)
    ax.text(4, 2.3, "Oldest Trading Day", fontsize=8, color=GRAY)
    ax.text(94, 2.3, "Latest Trading Day → Future (1D, 5D, 10D, 30D)", fontsize=8, color=GRAY, ha="right")

    ax.text(50, 1.0, "Zero Random Shuffling  •  Strictly Causal Indicators  •  Target = Forward Percentage Return (Stationary)",
            ha="center", va="center", fontsize=8.5, color=INDIGO, fontweight="bold")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT_DIR / "fig_methodology_pipeline.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_dl_arch_diagram():
    fig, ax = plt.subplots(figsize=(10.8, 4.6), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.93, "Deep Learning Sequence Architectures Compared in This Study",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)

    # Panel 1: LSTM
    ax.add_patch(FancyBboxPatch((0.03, 0.12), 0.29, 0.72, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor=INDIGO_L, edgecolor=INDIGO, lw=1.6))
    ax.text(0.175, 0.78, "LSTM Network", ha="center", fontsize=11, fontweight="bold", color=INDIGO)
    _box(ax, 0.06, 0.60, 0.23, 0.10, "Input Sequence (L×41)", fc="white", ec=INDIGO, fontsize=8)
    _box(ax, 0.06, 0.43, 0.23, 0.12, "2× LSTM + LayerNorm\nForget · Input · Output Gates", fc="white", ec=INDIGO, fontsize=7.6)
    _box(ax, 0.06, 0.27, 0.23, 0.10, "Dropout + GELU Head", fc="white", ec=INDIGO, fontsize=8)
    _box(ax, 0.06, 0.15, 0.23, 0.075, "Returns: [1D, 5D, 10D, 30D]", fc=INDIGO, ec=NAVY, title_color="white", fontsize=7.6)
    for y1, y2 in [(0.60, 0.55), (0.43, 0.37), (0.27, 0.225)]:
        _arrow(ax, 0.175, y1, 0.175, y2, color=INDIGO)

    # Panel 2: GRU
    ax.add_patch(FancyBboxPatch((0.355, 0.12), 0.29, 0.72, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor=PURPLE_L, edgecolor=PURPLE, lw=1.6))
    ax.text(0.50, 0.78, "GRU Network", ha="center", fontsize=11, fontweight="bold", color=PURPLE)
    _box(ax, 0.385, 0.60, 0.23, 0.10, "Input Sequence (L×41)", fc="white", ec=PURPLE, fontsize=8)
    _box(ax, 0.385, 0.43, 0.23, 0.12, "2× GRU + LayerNorm\nReset Gate · Update Gate", fc="white", ec=PURPLE, fontsize=7.6)
    _box(ax, 0.385, 0.27, 0.23, 0.10, "Dropout + GELU Head", fc="white", ec=PURPLE, fontsize=8)
    _box(ax, 0.385, 0.15, 0.23, 0.075, "Returns: [1D, 5D, 10D, 30D]", fc=PURPLE, ec=NAVY, title_color="white", fontsize=7.6)
    for y1, y2 in [(0.60, 0.55), (0.43, 0.37), (0.27, 0.225)]:
        _arrow(ax, 0.50, y1, 0.50, y2, color=PURPLE)

    # Panel 3: Transformer
    ax.add_patch(FancyBboxPatch((0.68, 0.12), 0.29, 0.72, boxstyle="round,pad=0.01,rounding_size=0.02", facecolor=ROSE_L, edgecolor=ROSE, lw=1.6))
    ax.text(0.825, 0.78, "Transformer Encoder", ha="center", fontsize=11, fontweight="bold", color=ROSE)
    _box(ax, 0.71, 0.60, 0.23, 0.10, "Linear Proj + Pos Encoding", fc="white", ec=ROSE, fontsize=7.8)
    _box(ax, 0.71, 0.43, 0.23, 0.12, "2× Multi-Head Attention\n(4 Heads) + Feed-Forward", fc="white", ec=ROSE, fontsize=7.6)
    _box(ax, 0.71, 0.27, 0.23, 0.10, "Mean+Last Pool + Head", fc="white", ec=ROSE, fontsize=7.8)
    _box(ax, 0.71, 0.15, 0.23, 0.075, "Returns: [1D, 5D, 10D, 30D]", fc=ROSE, ec=NAVY, title_color="white", fontsize=7.6)
    for y1, y2 in [(0.60, 0.55), (0.43, 0.37), (0.27, 0.225)]:
        _arrow(ax, 0.825, y1, 0.825, y2, color=ROSE)

    ax.text(0.5, 0.045, "Also Implemented: Bidirectional LSTM (with Temporal Attention) and Hybrid CNN-LSTM  •  Loss: Huber (SmoothL1Loss) + AdamW + Cosine LR",
            ha="center", va="center", fontsize=8, color=GRAY)
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT_DIR / "fig_dl_architectures.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_work_plan_gantt():
    fig, ax = plt.subplots(figsize=(10.5, 4.7), dpi=220)
    tasks = [
        ("Topic Selection & Synopsis Submission", 1, 1, BLUE),
        ("Literature Survey & API Feasibility", 1, 2, CYAN),
        ("Project Design Seminar (Week 2)", 2, 0.7, ROSE),
        ("Data Collection & Preprocessing Module", 3, 2, INDIGO),
        ("EDA & Technical Indicators Engine", 4, 2, INDIGO),
        ("Statistical & ML Models (ARIMA/RF/SVR/LGBM)", 5, 3, AMBER),
        ("Deep Learning Models (LSTM/GRU/Transformer)", 6, 3, PURPLE),
        ("Project Progress Seminar (Week 8)", 8, 0.7, ROSE),
        ("Ensemble Layer & Evaluation Framework", 8, 2, EMERALD),
        ("Streamlit Dashboard & SQLite Verification", 9, 2, CYAN),
        ("Testing, Report Writing & Plagiarism Check", 10, 2, SLATE),
        ("Final Submission & Viva-Voce", 12, 0.8, ROSE),
    ]
    tasks_rev = tasks[::-1]
    for idx, (label, start, dur, color) in enumerate(tasks_rev):
        ax.barh(idx, dur, left=start, height=0.62, color=color, alpha=0.88, edgecolor=NAVY, linewidth=0.6)
        ax.text(start + dur + 0.12, idx, f"W{int(start)}" + (f"–W{int(start + dur - 0.1)}" if dur >= 1.5 else ""),
                va="center", fontsize=7.5, color=NAVY, fontweight="bold")

    ax.set_yticks(range(len(tasks_rev)))
    ax.set_yticklabels([t[0] for t in tasks_rev], fontsize=8.3, color=NAVY)
    ax.set_xlim(0.5, 13.8)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels([f"Week {i}" for i in range(1, 13)], fontsize=8)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color=BORDER)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("12-Week Project Work Plan (Aligned with R25 MDS-308 Mini Project Guidelines)",
                 fontsize=12, fontweight="bold", color=NAVY, pad=10)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_work_plan_gantt.png", dpi=220, facecolor="white")
    plt.close(fig)


def make_real_data_charts():
    print("Fetching LIVE NVDA & RELIANCE.NS historical data for real academic charts...")
    nvda_meta = identify_stock("NVDA", exchange="NASDAQ", use_online_fallback=False)
    info = fetch_stock_info("NVDA")
    nvda_meta["name"] = info.get("name", "NVIDIA Corporation")
    nvda_meta["currency"] = info.get("currency", "USD")

    df_nvda = fetch_historical_data("NVDA", period="3y")
    df_rel = fetch_historical_data("RELIANCE.NS", period="3y")

    df_nvda_c, clean_rep = clean_ohlcv_data(df_nvda)
    df_ind = add_technical_indicators(df_nvda_c)
    df_rel_c, _ = clean_ohlcv_data(df_rel)

    # 1. EDA: NVDA Price + SMA + BB + RSI + MACD (Last 1Y)
    sub = df_ind.tail(252)
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 7.0), dpi=220, sharex=True,
                             gridspec_kw={"height_ratios": [2.2, 1.0, 1.0], "hspace": 0.14})
    ax0 = axes[0]
    ax0.plot(sub.index, sub["Close"], color=NAVY, lw=1.6, label="Close Price")
    ax0.plot(sub.index, sub["SMA_20"], color=CYAN, lw=1.2, label="SMA 20")
    ax0.plot(sub.index, sub["SMA_50"], color=AMBER, lw=1.2, label="SMA 50")
    ax0.plot(sub.index, sub["SMA_200"], color=ROSE, lw=1.2, ls="--", label="SMA 200")
    ax0.fill_between(sub.index, sub["BB_Lower"], sub["BB_Upper"], color=INDIGO, alpha=0.09, label="Bollinger Bands (20,2)")
    ax0.set_title(f"NVIDIA (NVDA) — Historical Close, Moving Averages & Bollinger Bands (Last 252 Sessions)",
                  fontsize=11.5, fontweight="bold", color=NAVY)
    ax0.set_ylabel("Price (USD)")
    ax0.legend(loc="upper left", fontsize=7.5, ncol=5, frameon=True)
    ax0.grid(alpha=0.35, ls="--")

    ax1 = axes[1]
    ax1.plot(sub.index, sub["RSI_14"], color=INDIGO, lw=1.3, label="RSI (14)")
    ax1.axhline(70, color=ROSE, ls="--", lw=0.9)
    ax1.axhline(30, color=EMERALD, ls="--", lw=0.9)
    ax1.axhspan(30, 70, color=GRAY, alpha=0.05)
    ax1.set_ylim(10, 90)
    ax1.set_ylabel("RSI")
    ax1.legend(loc="upper left", fontsize=7.5)
    ax1.grid(alpha=0.35, ls="--")

    ax2 = axes[2]
    colors_m = [EMERALD if v >= 0 else ROSE for v in sub["MACD_Hist"]]
    ax2.bar(sub.index, sub["MACD_Hist"], color=colors_m, alpha=0.55, width=1.0, label="MACD Hist")
    ax2.plot(sub.index, sub["MACD"], color=INDIGO, lw=1.2, label="MACD")
    ax2.plot(sub.index, sub["MACD_Signal"], color=AMBER, lw=1.1, label="Signal")
    ax2.set_ylabel("MACD")
    ax2.legend(loc="upper left", fontsize=7.5, ncol=3)
    ax2.grid(alpha=0.35, ls="--")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_eda_nvda_indicators.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 2. EDA: Daily Returns Distribution & Volatility (NVDA vs RELIANCE.NS)
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10.5, 4.1), dpi=220)
    r_nvda = df_nvda_c["Close"].pct_change().dropna() * 100
    r_rel = df_rel_c["Close"].pct_change().dropna() * 100
    ax_l.hist(r_nvda, bins=45, alpha=0.62, color=INDIGO, label=f"NVDA (σ={r_nvda.std():.2f}%)", density=True)
    ax_l.hist(r_rel, bins=45, alpha=0.62, color=EMERALD, label=f"RELIANCE.NS (σ={r_rel.std():.2f}%)", density=True)
    ax_l.axvline(0, color=NAVY, ls="--", lw=0.9)
    ax_l.set_title("Daily Return Distribution (3 Years)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_l.set_xlabel("Daily Return (%)")
    ax_l.set_ylabel("Density")
    ax_l.legend(fontsize=8)
    ax_l.grid(alpha=0.3, ls="--")

    v_nvda = r_nvda.rolling(20).std() * np.sqrt(252)
    v_rel = r_rel.rolling(20).std() * np.sqrt(252)
    ax_r.plot(v_nvda.index, v_nvda, color=INDIGO, lw=1.2, label="NVDA 20D Ann. Vol")
    ax_r.plot(v_rel.index, v_rel, color=EMERALD, lw=1.2, label="RELIANCE.NS 20D Ann. Vol")
    ax_r.set_title("Rolling 20-Day Annualized Volatility (%)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_r.set_ylabel("Volatility (%)")
    ax_r.legend(fontsize=8)
    ax_r.grid(alpha=0.3, ls="--")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_eda_returns_dist.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 3. Correlation Heatmap
    corr_cols = ["Close", "Daily_Return", "RSI_14", "MACD", "BB_PctB", "ATR_Pct", "ADX_14", "Vol_Ratio", "Volatility_20"]
    corr_df = df_ind[corr_cols].dropna().corr()
    fig, ax = plt.subplots(figsize=(7.6, 5.8), dpi=220)
    im = ax.imshow(corr_df.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr_cols)))
    ax.set_yticks(range(len(corr_cols)))
    short_names = ["Close", "Ret%", "RSI", "MACD", "BB %B", "ATR%", "ADX", "VolR", "Vol20"]
    ax.set_xticklabels(short_names, fontsize=8.5, rotation=30, ha="right")
    ax.set_yticklabels(short_names, fontsize=8.5)
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            val = corr_df.values[i, j]
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=7.3, color="white" if abs(val) > 0.55 else NAVY, fontweight="bold")
    fig.colorbar(im, ax=ax, shrink=0.82, label="Pearson Correlation")
    ax.set_title("Technical Indicator Correlation Matrix — NVIDIA (NVDA, 3Y)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_eda_corr_heatmap.png", dpi=220, facecolor="white")
    plt.close(fig)

    # 4. Run ACTUAL forecasting pipeline on NVDA
    print("Running actual multi-model forecasting pipeline on NVDA...")
    available = [m for m in ALL_BASE_MODELS if not (m == "XGBoost" and not HAS_XGB) and not (m == "LightGBM" and not HAS_LGBM)]
    run_out = run_full_forecast_pipeline(
        df_raw=df_nvda,
        stock_meta=nvda_meta,
        selected_models=available,
        preset="Fast",
        primary_ensemble="Ensemble (Weighted)",
        period="3y",
    )

    # Actual vs Predicted Plot (5-Day Horizon, Unseen Test Split)
    all_res = run_out["all_results"]
    plot_models = [m for m in ["Ensemble (Weighted)", "Transformer", "LSTM", "ARIMA"] if m in all_res]
    min_len = min(len(all_res[m]["test_actual"][5]) for m in plot_models)
    dates_t = all_res[plot_models[0]]["test_dates"][5][-min_len:]
    actual_t = all_res[plot_models[0]]["test_actual"][5][-min_len:]

    fig, ax = plt.subplots(figsize=(10.5, 4.5), dpi=220)
    ax.plot(dates_t, actual_t, color=NAVY, lw=2.3, label="Actual Close Price")
    palette = {"Ensemble (Weighted)": ROSE, "Transformer": AMBER, "LSTM": INDIGO, "ARIMA": CYAN}
    for m in plot_models:
        preds = all_res[m]["test_preds"][5][-min_len:]
        ax.plot(dates_t, preds, color=palette.get(m, GRAY), lw=1.6, ls="--" if m != "Ensemble (Weighted)" else "-", label=m)
    ax.set_title("Actual vs Predicted Stock Prices — NVDA Unseen Test Set (5-Trading-Day Horizon)",
                 fontsize=11.5, fontweight="bold", color=NAVY)
    ax.set_ylabel("Price (USD)")
    ax.set_xlabel("Target Trading Date")
    ax.legend(loc="best", fontsize=8.5, ncol=3, frameon=True)
    ax.grid(alpha=0.35, ls="--")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_actual_vs_pred.png", dpi=220, facecolor="white")
    plt.close(fig)

    # Model Evaluation Chart (RMSE & Directional Accuracy)
    df_eval = run_out["evaluation"]["metrics_by_horizon"][5].copy()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.7), dpi=220)
    s1 = df_eval.sort_values("RMSE", ascending=True)
    bar_c = [ROSE if "Ensemble" in str(m) else (GRAY if m == "Naive Baseline" else INDIGO) for m in s1["Model"]]
    ax1.barh(s1["Model"], s1["RMSE"], color=bar_c, alpha=0.88)
    ax1.invert_yaxis()
    ax1.set_title("5-Day RMSE (Lower is Better)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_xlabel("RMSE (USD)")
    for i, v in enumerate(s1["RMSE"]):
        ax1.text(v + 0.25, i, f"${v:.2f}", va="center", fontsize=7.5, color=NAVY)
    ax1.grid(axis="x", alpha=0.3, ls="--")

    s2 = df_eval[df_eval["Model"] != "Naive Baseline"].sort_values("Dir. Acc. (%)", ascending=False)
    bar_c2 = [ROSE if "Ensemble" in str(m) else EMERALD for m in s2["Model"]]
    ax2.barh(s2["Model"], s2["Dir. Acc. (%)"], color=bar_c2, alpha=0.88)
    ax2.invert_yaxis()
    ax2.axvline(50, color=GRAY, ls="--", lw=1.0, label="50% Random")
    ax2.set_title("5-Day Directional Accuracy (Higher is Better)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Directional Accuracy (%)")
    for i, v in enumerate(s2["Dir. Acc. (%)"]):
        ax2.text(v + 0.6, i, f"{v:.1f}%", va="center", fontsize=7.5, color=NAVY)
    ax2.set_xlim(0, max(82, s2["Dir. Acc. (%)"].max() + 10))
    ax2.grid(axis="x", alpha=0.3, ls="--")

    fig.suptitle("Out-of-Sample Model Performance — NVDA (5-Day Horizon, Unseen Test Split)",
                 fontsize=12, fontweight="bold", color=NAVY, y=0.99)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_model_metrics_chart.png", dpi=220, facecolor="white")
    plt.close(fig)

    # Multi-Horizon Forecast Fan Chart
    ens_name = run_out["primary_ensemble"]
    ens = all_res[ens_name]
    unc = ens["extra"]["uncertainty"]
    hist_tail = df_nvda_c.tail(75)
    last_date = pd.Timestamp(run_out["last_date"])
    fc_x = [last_date] + [pd.Timestamp(run_out["horizon_dates"][h]) for h in run_out["horizons"]]
    fc_y = [run_out["last_close"]] + [ens["future_prices"][h] for h in run_out["horizons"]]
    low90 = [run_out["last_close"]] + [unc[h]["lower_90"] for h in run_out["horizons"]]
    high90 = [run_out["last_close"]] + [unc[h]["upper_90"] for h in run_out["horizons"]]

    fig, ax = plt.subplots(figsize=(10.5, 4.3), dpi=220)
    ax.plot(hist_tail.index, hist_tail["Close"], color=NAVY, lw=2.0, label="Historical Close")
    ax.fill_between(fc_x, low90, high90, color=ROSE, alpha=0.18, label="90% Empirical Uncertainty Range")
    ax.plot(fc_x, fc_y, color=ROSE, lw=2.6, marker="D", markersize=6.5, label=f"{ens_name} Forecast")
    ax.axvline(last_date, color=GRAY, ls="--", lw=1.0)
    for d, y, h in zip(fc_x[1:], fc_y[1:], run_out["horizons"]):
        ax.annotate(f"{h}D: ${y:.2f}", (d, y), textcoords="offset points", xytext=(0, 9),
                    ha="center", fontsize=7.5, fontweight="bold", color=ROSE)
    ax.set_title("NVDA Multi-Horizon Ensemble Forecast with 90% Uncertainty Band",
                 fontsize=11.5, fontweight="bold", color=NAVY)
    ax.set_ylabel("Price (USD)")
    ax.legend(loc="upper left", fontsize=8.3)
    ax.grid(alpha=0.35, ls="--")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_forecast_fan.png", dpi=220, facecolor="white")
    plt.close(fig)

    # Persist real verified metadata & results JSON for PDF + PPTX consistency
    sample_tail = df_nvda_c.tail(6).reset_index()
    sample_tail["Date"] = sample_tail["Date"].dt.strftime("%Y-%m-%d")

    summary_payload = {
        "symbol": "NVDA",
        "company_name": nvda_meta["name"],
        "exchange": "NASDAQ",
        "currency": nvda_meta["currency"],
        "period": "3y",
        "date_range": f"{df_nvda_c.index[0].strftime('%Y-%m-%d')} to {df_nvda_c.index[-1].strftime('%Y-%m-%d')}",
        "last_date": run_out["last_date"],
        "last_close": round(run_out["last_close"], 2),
        "clean_report": clean_rep,
        "split_sizes": run_out["split_sizes"],
        "base_models_run": run_out["base_model_names"],
        "xgboost_installed": HAS_XGB,
        "lightgbm_installed": HAS_LGBM,
        "sample_rows": sample_tail.round(2).to_dict(orient="records"),
        "forecasts": {
            str(h): {
                "target_date": run_out["horizon_dates"][h],
                "price": round(ens["future_prices"][h], 2),
                "ret_pct": round(ens["future_returns_pct"][h], 2),
                "lower_90": round(unc[h]["lower_90"], 2),
                "upper_90": round(unc[h]["upper_90"], 2),
            }
            for h in run_out["horizons"]
        },
        "eval_5d": df_eval.round(3).to_dict(orient="records"),
        "eval_1d_top5": run_out["evaluation"]["metrics_by_horizon"][1].head(5).round(3).to_dict(orient="records"),
        "eval_30d_top5": run_out["evaluation"]["metrics_by_horizon"][30].head(5).round(3).to_dict(orient="records"),
        "analyst_stance": run_out["analyst_report"]["stance"],
        "analyst_summary": run_out["analyst_report"]["executive_summary"].replace("**", ""),
        "tech_summary": {
            "bias": run_out["tech_summary"]["overall_bias"],
            "score": run_out["tech_summary"]["score"],
            "rsi": round(run_out["tech_summary"]["rsi"], 2),
            "macd": round(run_out["tech_summary"]["macd"], 3),
            "adx": round(run_out["tech_summary"]["adx"], 2),
            "vol_ann_pct": round(run_out["tech_summary"]["volatility_annualized_pct"], 2),
        },
        "reliance_rows": len(df_rel_c),
        "reliance_last_close": round(float(df_rel_c["Close"].iloc[-1]), 2),
        "reliance_last_date": df_rel_c.index[-1].strftime("%Y-%m-%d"),
    }
    (OUT_DIR / "real_results.json").write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    print("Saved real_results.json and all charts successfully!")


if __name__ == "__main__":
    make_system_architecture()
    make_dfd_level0()
    make_dfd_level1()
    make_use_case()
    make_flowchart()
    make_methodology_split()
    make_dl_arch_diagram()
    make_work_plan_gantt()
    make_real_data_charts()
    print("ALL_ASSETS_GENERATED:", sorted(p.name for p in OUT_DIR.glob("*.png")))
