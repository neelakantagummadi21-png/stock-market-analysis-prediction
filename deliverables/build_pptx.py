"""Generate a polished 20-slide editable academic PPTX presentation with speaker notes."""

import json
from pathlib import Path

from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "deliverables" / "assets"
PPTX_OUT = ROOT / "deliverables" / "STOCK_MARKET_ANALYSIS_AND_PREDICTION_PRESENTATION.pptx"
DATA = json.loads((ASSETS / "real_results.json").read_text(encoding="utf-8"))

# Theme Palette
DARK_BG = RGBColor(0x0B, 0x0F, 0x19)
DARK_CARD = RGBColor(0x13, 0x1B, 0x2E)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY = RGBColor(0x0F, 0x17, 0x2A)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
CYAN = RGBColor(0x02, 0x84, 0xC7)
CYAN_GLOW = RGBColor(0x38, 0xBD, 0xF8)
INDIGO = RGBColor(0x4F, 0x46, 0xE5)
EMERALD = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xD9, 0x77, 0x06)
ROSE = RGBColor(0xE1, 0x1D, 0x48)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Calibri"
SW = Inches(13.333)
SH = Inches(7.5)


def _set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill_color
    if border_color:
        s.line.color.rgb = border_color
        s.line.width = Pt(border_pt)
    else:
        s.line.fill.background()
    if rounded:
        s.adjustments[0] = 0.05
    return s


def _text(slide, x, y, w, h, text, size=14, color=NAVY, bold=False, italic=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def _bullets(slide, x, y, w, h, items, size=14.5, color=SLATE, space_after=8, bold_prefix=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if bold_prefix and ":" in item:
            pre, rest = item.split(":", 1)
            r0 = p.add_run()
            r0.text = "▸ " + pre + ":"
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "▸ " + item
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def _add_img_fit(slide, filename, x, y, max_w, max_h):
    p = ASSETS / filename
    if not p.exists():
        return
    with PILImage.open(p) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w_in = iw * ratio
    h_in = ih * ratio
    # Center inside box
    cx = x + (max_w - w_in) / 2
    cy = y + (max_h - h_in) / 2
    slide.shapes.add_picture(str(p), Inches(cx), Inches(cy), width=Inches(w_in), height=Inches(h_in))


def _header(slide, slide_num, kicker, title, notes_text):
    _set_bg(slide, LIGHT_BG)
    # Top accent bar
    _rect(slide, 0, 0, 13.333, 0.11, INDIGO)
    _rect(slide, 0, 0, 4.1, 0.11, CYAN)
    # Kicker + Title
    _text(slide, 0.65, 0.28, 10.5, 0.30, kicker.upper(), size=10.5, color=CYAN, bold=True)
    _text(slide, 0.65, 0.56, 12.0, 0.56, title, size=24, color=NAVY, bold=True)
    _rect(slide, 0.65, 1.15, 12.0, 0.025, BORDER)
    # Footer
    _rect(slide, 0.65, 7.00, 12.0, 0.015, BORDER)
    _text(slide, 0.65, 7.06, 9.5, 0.30,
          "STOCK MARKET ANALYSIS & PREDICTION  |  A.V. College (Autonomous) • R25 MDS-308 Mini Project",
          size=9, color=MUTED)
    _text(slide, 11.4, 7.06, 1.25, 0.30, f"Slide {slide_num} / 20",
          size=9, color=INDIGO, bold=True, align=PP_ALIGN.RIGHT)
    # Speaker notes
    slide.notes_slide.notes_text_frame.text = notes_text


def _add_table(slide, x, y, w, h, rows, header_color=NAVY, font_size=10.5, col_fracs=None):
    n_r = len(rows)
    n_c = len(rows[0])
    shape = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    if col_fracs:
        for idx, frac in enumerate(col_fracs):
            tbl.columns[idx].width = Inches(w * frac)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_color
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT
            p.font.size = Pt(font_size if r_idx > 0 else font_size + 0.5)
            p.font.bold = r_idx == 0
            p.font.color.rgb = WHITE if r_idx == 0 else NAVY


def _kpi_card(slide, x, y, w, h, label, value, sub, accent=CYAN):
    _rect(slide, x, y, w, h, WHITE, BORDER, 0.9, rounded=True)
    _rect(slide, x, y, w, 0.08, accent)
    _text(slide, x + 0.16, y + 0.18, w - 0.3, 0.28, label.upper(), size=9.2, color=MUTED, bold=True)
    _text(slide, x + 0.16, y + 0.48, w - 0.3, 0.52, value, size=24, color=NAVY, bold=True)
    _text(slide, x + 0.16, y + 1.00, w - 0.3, 0.32, sub, size=10.5, color=accent, bold=True)


def build_deck():
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH
    blank = prs.slide_layouts[6]

    # SLIDE 1: TITLE SLIDE (Dark Hero — 100% pure standard OOXML, pre-composited gradient)
    s = prs.slides.add_slide(blank)
    _set_bg(s, DARK_BG)
    cover_path = ASSETS / "hero_cover_composed.jpg"
    if cover_path.exists():
        s.shapes.add_picture(str(cover_path), 0, 0, width=SW, height=SH)
    _rect(s, 0.75, 1.35, 1.4, 0.08, CYAN_GLOW)
    _text(s, 0.75, 0.85, 7.5, 0.35,
          "A.V. COLLEGE OF ARTS, SCIENCE & COMMERCE (AUTONOMOUS)  •  R25 MDS-308",
          size=10.5, color=CYAN_GLOW, bold=True)
    _text(s, 0.75, 1.62, 7.7, 1.55,
          "STOCK MARKET ANALYSIS\n& PREDICTION",
          size=40, color=WHITE, bold=True)
    _text(s, 0.75, 3.30, 7.3, 0.85,
          "Using Statistical, Machine Learning and\nDeep Learning Techniques",
          size=20, color=RGBColor(0xCB, 0xD5, 0xE1), bold=True)
    _rect(s, 0.75, 4.45, 6.8, 0.02, RGBColor(0x33, 0x41, 0x55))
    _text(s, 0.75, 4.68, 7.5, 1.25,
          "Department of Data Science (PG)  •  M.Sc. (Data Science), Sem III (2026–2027)\n"
          "Paper VIII: Practical-IV: Mini Project  |  Credits: 2  •  SEE: 50 Marks\n\n"
          "Presented by: [Student Names & Roll Numbers]\n"
          "Supervisor: [Internal Supervisor Name]   |   HOD: [HOD Name]",
          size=12, color=RGBColor(0x94, 0xA3, 0xB8))
    _rect(s, 0.75, 6.32, 3.0, 0.45, INDIGO, rounded=True)
    _text(s, 0.75, 6.39, 3.0, 0.32, "30-Min Seminar  +  10-Min Viva", size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    s.notes_slide.notes_text_frame.text = (
        "Good morning respected examiners, HOD, and supervisor. Today we present our R25 MDS-308 Mini Project: "
        "'STOCK MARKET ANALYSIS & PREDICTION Using Statistical, Machine Learning and Deep Learning Techniques'. "
        "This 30-minute presentation walks through the problem, automated live data architecture, 11+ forecasting models, "
        "real out-of-sample evaluation on NVIDIA (NVDA), and our interactive dashboard."
    )

    # SLIDE 2: INTRODUCTION
    s = prs.slides.add_slide(blank)
    _header(s, 2, "Chapter 1 • Context & Motivation", "Introduction to Intelligent Stock Forecasting",
            "Introduce Indian (NSE/BSE) and global (NASDAQ/NYSE) markets, explain why raw equity prices are noisy and non-stationary, and motivate an automated, multi-model Data Science platform.")
    _bullets(s, 0.65, 1.55, 5.7, 4.6, [
        "Dynamic Global Markets: Indian (NSE/BSE) and international (NASDAQ/NYSE) equities generate massive daily OHLCV time series.",
        "Forecasting Challenge: Stock movements are non-linear, noisy, volatile, and influenced by macro events.",
        "Core Project Vision: Enter any company or ticker (e.g., TCS, INFY, RELIANCE, NVDA, AAPL) — zero CSV uploads.",
        "Multi-Paradigm AI: Combines Statistical (ARIMA), Machine Learning, and Deep Learning with Ensemble learning.",
        "Actionable Intelligence: Interactive charts, technical indicators, uncertainty ranges, and realized-price verification.",
    ], size=15, space_after=13)
    _rect(s, 6.75, 1.55, 5.9, 4.1, WHITE, BORDER, 1.0, rounded=True)
    _add_img_fit(s, "stock_analytics_lab.jpg", 6.9, 1.7, 5.6, 3.8)
    _text(s, 6.75, 5.75, 5.9, 0.35, "Unified fintech analytics workflow replacing static notebooks.", size=10.5, color=MUTED, italic=True, align=PP_ALIGN.CENTER)

    # SLIDE 3: PROBLEM STATEMENT
    s = prs.slides.add_slide(blank)
    _header(s, 3, "Chapter 2 • Gaps Identified", "Problem Statement",
            "Explain the five critical weaknesses commonly seen in retail/student stock prediction projects: manual CSVs, single-model bias, data leakage, point-only estimates, and zero post-prediction auditing.")
    cards = [
        ("01", "Manual Dataset Uploads", "Most tools require manually downloading static CSV/Excel files before running code.", ROSE),
        ("02", "Single-Model Reliance", "Using only one model hides market-regime sensitivity and lacks cross-family benchmarking.", AMBER),
        ("03", "Data Leakage Issues", "Random shuffling or full-dataset scaling artificially inflates academic test accuracy.", INDIGO),
        ("04", "No Uncertainty Bounds", "Point-only price numbers create false precision without showing empirical risk spread.", CYAN),
        ("05", "Zero Verification Loop", "Past forecasts are rarely saved and compared against actual future closing prices.", EMERALD),
    ]
    positions = [(0.65, 1.65), (4.70, 1.65), (8.75, 1.65), (2.65, 4.15), (6.75, 4.15)]
    for (num, ttl, desc, col), (xx, yy) in zip(cards, positions):
        _rect(s, xx, yy, 3.85, 2.05, WHITE, BORDER, 1.0, rounded=True)
        _rect(s, xx, yy, 3.85, 0.1, col)
        _text(s, xx + 0.22, yy + 0.25, 0.8, 0.45, num, size=24, color=col, bold=True)
        _text(s, xx + 0.22, yy + 0.72, 3.4, 0.42, ttl, size=15.5, color=NAVY, bold=True)
        _text(s, xx + 0.22, yy + 1.15, 3.4, 0.75, desc, size=12, color=SLATE)

    # SLIDE 4: OBJECTIVES
    s = prs.slides.add_slide(blank)
    _header(s, 4, "Chapter 3 • Project Goals", "Key Project Objectives",
            "Walk through the primary measurable objectives mapped directly to our R25 MDS-308 course outcomes.")
    left_objs = [
        "1. Automate Data Retrieval: Live OHLCV & fundamentals via YFinance API.",
        "2. Multi-Exchange Support: Indian (NSE/BSE) & Global (NASDAQ/NYSE/LSE/TSE).",
        "3. Causal Technical Analysis: SMA, EMA, RSI, MACD, Bollinger Bands, ATR, ADX.",
        "4. Multi-Model AI Suite: ARIMA, Linear/Ridge, RF, XGBoost*, LightGBM, SVR.",
        "5. Deep Sequence Models: LSTM, GRU, BiLSTM, CNN-LSTM & Transformer.",
    ]
    right_objs = [
        "6. Multi-Horizon Forecasts: 1D, 5D, 10D & 30D trading-day outlooks.",
        "7. Ensemble Combination: Inverse-RMSE Weights & Ridge Meta-Model.",
        "8. Honest Evaluation: MAE, RMSE, MAPE, DA & R² vs Naive Baseline.",
        "9. Historical Verification: SQLite log audited against actual closing prices.",
        "10. Explainability & UX: AI Financial Analyst + 8-page Streamlit dashboard.",
    ]
    _rect(s, 0.65, 1.65, 5.8, 4.9, WHITE, BORDER, 1.0, rounded=True)
    _text(s, 0.9, 1.85, 5.3, 0.35, "DATA & MODELING OBJECTIVES", size=11, color=CYAN, bold=True)
    _bullets(s, 0.9, 2.3, 5.3, 4.0, left_objs, size=14, space_after=14)
    _rect(s, 6.85, 1.65, 5.8, 4.9, WHITE, BORDER, 1.0, rounded=True)
    _text(s, 7.1, 1.85, 5.3, 0.35, "EVALUATION & DELIVERY OBJECTIVES", size=11, color=INDIGO, bold=True)
    _bullets(s, 7.1, 2.3, 5.3, 4.0, right_objs, size=14, space_after=14)

    # SLIDE 5: EXISTING SYSTEM
    s = prs.slides.add_slide(blank)
    _header(s, 5, "Chapter 4 • Baseline Landscape", "Existing System & Limitations",
            "Contrast manual spreadsheet/notebook pipelines and single-model demos against the standards expected in modern quantitative Data Science.")
    _bullets(s, 0.65, 1.65, 6.1, 4.8, [
        "Static CSV Pipelines: Hardcoded datasets become outdated the moment markets close.",
        "Narrow Market Focus: Primarily US tickers; weak NSE/BSE (.NS / .BO) exchange support.",
        "Isolated Algorithms: Typically trains one model with no statistical or naive baseline.",
        "Leaky Validation: Random train/test splits hide real-world out-of-sample degradation.",
        "Opaque Outputs: Numbers displayed without uncertainty bands or natural-language rationale.",
        "No Audit Trail: No database tracking whether past predictions matched realized prices.",
    ], size=14.5, space_after=13)
    _rect(s, 7.15, 1.65, 5.5, 4.5, RGBColor(0xFF, 0xF1, 0xF2), ROSE, 1.2, rounded=True)
    _text(s, 7.45, 2.0, 4.9, 0.45, "Why Traditional Demos Fail Live Markets", size=17, color=ROSE, bold=True)
    _text(s, 7.45, 2.75, 4.9, 2.8,
          "• Overfitted R² > 0.99 from predicting raw price levels instead of returns\n\n"
          "• Look-ahead bias from scaling full dataset before splitting\n\n"
          "• Zero comparison against a simple Naive Random Walk\n\n"
          "• Unusable for non-coders needing an interactive dashboard",
          size=13.5, color=NAVY)

    # SLIDE 6: PROPOSED SYSTEM
    s = prs.slides.add_slide(blank)
    _header(s, 6, "Chapter 5 • Our Solution", "Proposed System Comparison",
            "Highlight how our proposed architecture directly eliminates every limitation of existing systems with leak-free ML rigor and live API integration.")
    comp = [
        ["Feature / Aspect", "Existing Systems", "Proposed System"],
        ["Data Source", "Manual CSV / Excel uploads", "Live YFinance API (zero uploads)"],
        ["Exchanges", "Single market / hardcoded", "NSE, BSE, NASDAQ, NYSE + 6 global"],
        ["Algorithms", "Single isolated model", "ARIMA + 5 ML + 5 DL + 2 Ensembles"],
        ["Validation", "Random split / leakage", "Chronological 70/15/15 (zero leakage)"],
        ["Uncertainty", "Point forecast only", "90% empirical CI + model spread"],
        ["Benchmark", "Rarely benchmarked", "MAE, RMSE, MAPE, DA vs Naive Walk"],
        ["Verification", "None", "SQLite log vs actual market close"],
        ["Explainability", "Raw numbers", "Deterministic AI Financial Analyst"],
    ]
    _add_table(s, 0.65, 1.55, 12.0, 5.0, comp, header_color=INDIGO, font_size=12, col_fracs=[0.24, 0.34, 0.42])

    # SLIDE 7: TECHNOLOGIES USED
    s = prs.slides.add_slide(blank)
    _header(s, 7, "Chapter 6 • Tech Stack", "Technologies & Libraries Used",
            "Review every verified library version. Note explicitly to examiners that PyTorch 2.16.0 is used as the runtime DL backend on Python 3.14 while TensorFlow/Keras is the conceptual counterpart.")
    stack = [
        ("Core & Data", "Python 3.14.6\nPandas 3.0.3\nNumPy 2.4.6\nyfinance 1.9.0", CYAN),
        ("Statistical & ML", "Statsmodels 0.14.6\nScikit-learn 1.9.0\nLightGBM 4.7.0\nXGBoost* (optional)", AMBER),
        ("Deep Learning", "PyTorch 2.16.0**\nLSTM / GRU / BiLSTM\nCNN-LSTM\nTransformer Encoder", INDIGO),
        ("UI & Visualization", "Streamlit 1.58.0\nPlotly 6.7.0\nMatplotlib 3.11.0\nJupyterLab 4.5.9", EMERALD),
        ("Storage & Audit", "SQLite3 (stdlib)\nPrediction History\nWatchlist Store\nCSV Export", ROSE),
    ]
    for i, (ttl, body, col) in enumerate(stack):
        xx = 0.60 + i * 2.46
        _rect(s, xx, 1.85, 2.30, 3.85, WHITE, BORDER, 1.0, rounded=True)
        _rect(s, xx, 1.85, 2.30, 0.62, col)
        _text(s, xx + 0.1, 1.97, 2.1, 0.38, ttl, size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        _text(s, xx + 0.16, 2.75, 1.98, 2.6, body, size=12.5, color=NAVY, align=PP_ALIGN.CENTER)
    _text(s, 0.65, 6.05, 12.0, 0.55,
          "*XGBoost module integrated with optional runtime detection (`pip install xgboost` enables it).  "
          "**PyTorch serves as the implemented DL runtime backend due to Python 3.14 Windows wheel compatibility alongside conceptual TensorFlow/Keras design.",
          size=10, color=MUTED, italic=True, align=PP_ALIGN.CENTER)

    # SLIDE 8: SYSTEM ARCHITECTURE
    s = prs.slides.add_slide(blank)
    _header(s, 8, "Chapter 7 • Blueprint", "Five-Tier Modular System Architecture",
            "Walk top-to-bottom through the 5 tiers: Presentation (Streamlit), Ingestion (YFinance), Processing (41 causal features), AI Engine (ARIMA/ML/DL/Ensemble), and Storage/Verification (SQLite).")
    _add_img_fit(s, "fig_system_architecture.png", 0.55, 1.32, 12.2, 5.55)

    # SLIDE 9: PROJECT WORKFLOW
    s = prs.slides.add_slide(blank)
    _header(s, 9, "Chapter 8 • Execution Flow", "Project Workflow & 12-Week Plan",
            "Highlight both the runtime flowchart and our semester timeline aligning with A.V. College R25 MDS-308 Week-2 Design Seminar and Week-8 Progress Seminar.")
    _add_img_fit(s, "fig_flowchart.png", 0.55, 1.32, 5.2, 5.5)
    _add_img_fit(s, "fig_work_plan_gantt.png", 5.95, 1.85, 6.8, 3.85)
    _text(s, 5.95, 5.85, 6.8, 0.65,
          "Left: Runtime execution flowchart with validation & SQLite audit nodes.\n"
          "Right: 12-week R25 MDS-308 milestone plan (Design Seminar W2 • Progress Seminar W8 • Viva W12).",
          size=10.5, color=MUTED, italic=True, align=PP_ALIGN.CENTER)

    # SLIDE 10: DATA COLLECTION & PREPROCESSING
    s = prs.slides.add_slide(blank)
    _header(s, 10, "Chapter 9 • Data Pipeline", "Data Collection & Preprocessing",
            "Explain YFinance API ingestion across NSE/BSE and global tickers, show the real NVDA sample table, and highlight the leak-free 70/15/15 chronological split.")
    sample_tbl = [["Date", "Open", "High", "Low", "Close", "Volume"]]
    for r in DATA["sample_rows"][-5:]:
        sample_tbl.append([r["Date"], f"${r['Open']:.2f}", f"${r['High']:.2f}", f"${r['Low']:.2f}",
                           f"${r['Close']:.2f}", f"{int(r['Volume']):,}"])
    _add_table(s, 0.65, 1.50, 6.8, 2.35, sample_tbl, header_color=CYAN, font_size=10.5)
    _text(s, 0.65, 3.92, 6.8, 0.35,
          f"Live NVDA Sample ({DATA['clean_report']['clean_rows']} sessions, {DATA['date_range']})  •  RELIANCE.NS verified ({DATA['reliance_rows']} rows)",
          size=9.5, color=MUTED, italic=True)
    _bullets(s, 7.75, 1.50, 4.9, 2.8, [
        "Dedup & Sort: Naive datetime, chronological order.",
        "Imputation: Causal forward/back-fill; drop invalid rows.",
        "41 Features: Returns, SMA/EMA dist, RSI, MACD, BB, ATR, ADX.",
        "Scaling: RobustScaler fit ONLY on training split.",
        "Stationary Target: Forward % return → price reconstruction.",
    ], size=12.5, space_after=9)
    _add_img_fit(s, "fig_methodology_pipeline.png", 0.65, 4.35, 12.0, 2.45)

    # SLIDE 11: MACHINE LEARNING MODELS
    s = prs.slides.add_slide(blank)
    _header(s, 11, "Chapter 10 • Statistical & Tabular AI", "Statistical & Machine Learning Models",
            "Explain each non-deep-learning model: ARIMA for linear autocorrelation, Ridge for regularized trend, RF for bagging, LightGBM/XGBoost for gradient boosting, and SVR for RBF margin regression.")
    ml_cards = [
        ("ARIMA", "Statistical Baseline", "Log-price ARIMA(p,d,q)\nAIC order search on train\nKalman state updates", MUTED),
        ("Linear / Ridge", "Linear Regression", "L2 penalty (alpha=10.0)\nHandles indicator collinearity\nInterpretable baseline", CYAN),
        ("Random Forest", "Bagged Trees", "180 trees, max_depth=8\nReduces variance on noise\nFeature importance output", EMERALD),
        ("XGBoost*", "Gradient Boosting", "220 trees, lr=0.04\nL1/L2 regularized residuals\nOptional runtime hook", AMBER),
        ("LightGBM", "Leaf-Wise Boosting", "Histogram-based, fast\n20 leaves, max_depth=5\nEfficient tabular accuracy", INDIGO),
        ("SVR (RBF)", "Kernel Regression", "C=0.2, epsilon=0.015\nTightly regularized RBF\nOutlier-tolerant margin", ROSE),
    ]
    for i, (name, sub, desc, col) in enumerate(ml_cards):
        rr, cc = divmod(i, 3)
        xx = 0.65 + cc * 4.10
        yy = 1.65 + rr * 2.55
        _rect(s, xx, yy, 3.80, 2.25, WHITE, BORDER, 1.0, rounded=True)
        _rect(s, xx, yy, 0.14, 2.25, col)
        _text(s, xx + 0.30, yy + 0.22, 3.3, 0.40, name, size=18, color=NAVY, bold=True)
        _text(s, xx + 0.30, yy + 0.64, 3.3, 0.30, sub.upper(), size=9.5, color=col, bold=True)
        _text(s, xx + 0.30, yy + 1.08, 3.3, 0.95, desc, size=12, color=SLATE)

    # SLIDE 12: DEEP LEARNING MODELS
    s = prs.slides.add_slide(blank)
    _header(s, 12, "Chapter 11 • Sequence AI", "Deep Learning Architectures (PyTorch)",
            "Contrast LSTM, GRU, BiLSTM (Attention), CNN-LSTM, and Transformer Encoder. Emphasize our shared multi-output head predicting [1D, 5D, 10D, 30D] with Huber loss and early stopping.")
    _add_img_fit(s, "fig_dl_architectures.png", 0.55, 1.38, 12.2, 4.15)
    _rect(s, 0.65, 5.70, 12.0, 1.02, DARK_CARD, rounded=True)
    _text(s, 0.95, 5.88, 11.4, 0.68,
          "Training Protocol:  AdamW (lr=1e-3, wd=1e-4)   •   Cosine Annealing LR   •   Gradient Clipping (1.0)   •   "
          "Huber Loss (Robust to Shocks)   •   Early Stopping on Val Loss\n"
          "Presets:  Fast (15 ep, L=30)   |   Balanced (25 ep, L=40)   |   Deep (45 ep, L=60)",
          size=11.5, color=RGBColor(0xE2, 0xE8, 0xF0), align=PP_ALIGN.CENTER)

    # SLIDE 13: SYSTEM IMPLEMENTATION
    s = prs.slides.add_slide(blank)
    _header(s, 13, "Chapter 12 • Engineering", "System Implementation & Ensemble Layer",
            "Explain how the 8 modular Python files coordinate end-to-end, how both ensembles combine predictions without test leakage, and how SQLite logs enable actual-price auditing.")
    _add_img_fit(s, "ai_forecasting_visual.jpg", 0.65, 1.65, 5.35, 3.65)
    _text(s, 0.65, 5.42, 5.35, 0.65,
          "Dual Delivery:\n• Streamlit Web App (http://localhost:8501)\n• Reproducible Jupyter Notebook (StockAI_Demo.ipynb)",
          size=12, color=SLATE, bold=True)
    _bullets(s, 6.40, 1.65, 6.25, 4.9, [
        "Decoupled Architecture: Core modeling engine (`src/`) is independent of UI.",
        "Weighted Ensemble: Inverse validation-RMSE weights (w_i ∝ 1/RMSE²).",
        "Meta-Model Ensemble: Positive-constrained Ridge regression on validation returns.",
        "Uncertainty Band: 90% CI combining residual std + inter-model spread.",
        "AI Financial Analyst: Deterministic prose derived purely from model outputs.",
        "SQLite Audit: Verified live on NVDA 2026-12-02 actual close ($151.72).",
    ], size=14, space_after=13)

    # SLIDE 14: DASHBOARD SCREENSHOTS
    s = prs.slides.add_slide(blank)
    _header(s, 14, "Chapter 13 • User Interface", "Interactive 8-Page Dashboard Overview",
            "Walk through all 8 pages: Home Dashboard, Stock Search, Stock Analysis, AI Prediction, Model Comparison, Performance Evaluation, Prediction History, and Watchlist.")
    _add_img_fit(s, "fig_dashboard_overview.png", 0.55, 1.32, 12.2, 5.15)
    _text(s, 0.65, 6.53, 12.0, 0.35,
          "Pages: Home  •  Stock Search  •  Stock Analysis  •  AI Prediction  •  Model Comparison  •  Performance Eval  •  Prediction History  •  Watchlist  (Port 8501)",
          size=10.5, color=INDIGO, bold=True, align=PP_ALIGN.CENTER)

    # SLIDE 15: RESULTS & ANALYSIS
    s = prs.slides.add_slide(blank)
    _header(s, 15, "Chapter 14 • Live Benchmark (NVDA)", "Results and Performance Analysis",
            "Share our real measured NVDA 3Y unseen-test results (106 samples). Highlight Transformer beating Naive Baseline RMSE ($12.54 vs $13.01) with 55.7% directional accuracy.")
    _kpi_card(s, 0.65, 1.42, 2.82, 1.42, "Best 5D Model", "Transformer", "RMSE $12.54  •  MAPE 5.06%", EMERALD)
    _kpi_card(s, 3.71, 1.42, 2.82, 1.42, "Best Dir. Accuracy", "55.7%", "vs 50% random baseline", CYAN)
    _kpi_card(s, 6.77, 1.42, 2.82, 1.42, "Naive Baseline", "$13.01", "Random Walk RMSE benchmark", MUTED)
    _kpi_card(s, 9.83, 1.42, 2.82, 1.42, "5D Ensemble Target", f"${DATA['forecasts']['5']['price']:.2f}", f"{DATA['forecasts']['5']['ret_pct']:+.2f}%  (90% CI)", ROSE)
    _add_img_fit(s, "fig_model_metrics_chart.png", 0.55, 3.00, 12.2, 3.90)

    # SLIDE 16: ACTUAL VS PREDICTED GRAPH
    s = prs.slides.add_slide(blank)
    _header(s, 16, "Chapter 15 • Out-of-Sample Fit", "Actual vs Predicted Price Comparison (NVDA)",
            "Point out how Transformer, LSTM, ARIMA, and Ensemble track the rally smoothly and discuss the expected slight lag during the sharp November 2026 volatility spike.")
    _add_img_fit(s, "fig_actual_vs_pred.png", 0.55, 1.32, 12.2, 3.95)
    _add_img_fit(s, "fig_forecast_fan.png", 0.55, 5.15, 6.0, 1.75)
    _rect(s, 6.75, 5.20, 5.9, 1.62, WHITE, BORDER, 1.0, rounded=True)
    _text(s, 7.0, 5.36, 5.4, 0.30, "AI ANALYST SUMMARY (ACTUAL OUTPUT)", size=9.5, color=ROSE, bold=True)
    _text(s, 7.0, 5.66, 5.4, 1.05,
          f"Stance: {DATA['analyst_stance']}  •  Tech Bias: {DATA['tech_summary']['bias']}\n"
          f"RSI(14): {DATA['tech_summary']['rsi']:.1f}  •  Ann. Vol: {DATA['tech_summary']['vol_ann_pct']:.1f}% (High)\n"
          f"30D Ensemble: ${DATA['forecasts']['30']['price']:.2f} ({DATA['forecasts']['30']['ret_pct']:+.2f}%)  •  Unseen N=106",
          size=11.5, color=NAVY)

    # SLIDE 17: ADVANTAGES & LIMITATIONS
    s = prs.slides.add_slide(blank)
    _header(s, 17, "Chapter 16 • Critical Assessment", "Advantages and Limitations",
            "Maintain academic balance: celebrate automation, leak-free rigor, and verification while acknowledging market shocks, long-horizon volatility, and unofficial API rate limits.")
    _rect(s, 0.65, 1.65, 5.8, 4.9, RGBColor(0xEC, 0xFD, 0xF5), EMERALD, 1.2, rounded=True)
    _text(s, 0.95, 1.90, 5.2, 0.42, "✓  Key Advantages", size=19, color=EMERALD, bold=True)
    _bullets(s, 0.95, 2.50, 5.2, 3.8, [
        "Automated Live Data: Zero CSV uploads needed.",
        "Multi-Market: Indian (NSE/BSE) & global coverage.",
        "Leak-Free Rigor: Chronological split & Naive baseline.",
        "Ensemble Robustness: Combines 3 AI paradigms.",
        "Uncertainty Aware: Empirical 90% confidence bands.",
        "Post-Hoc Audit: SQLite actual-price verification.",
    ], size=13.5, space_after=11)

    _rect(s, 6.85, 1.65, 5.8, 4.9, RGBColor(0xFF, 0xF1, 0xF2), ROSE, 1.2, rounded=True)
    _text(s, 7.15, 1.90, 5.2, 0.42, "⚠  Limitations", size=19, color=ROSE, bold=True)
    _bullets(s, 7.15, 2.50, 5.2, 3.8, [
        "Exogenous Shocks: Price data cannot foresee breaking news.",
        "Horizon Decay: 30-day error widens under high volatility.",
        "Unofficial API: Yahoo Finance may rate-limit peak requests.",
        "Hardware Bound: DL trains on CPU unless CUDA GPU exists.",
        "Optional Dependency: XGBoost wheel pending local install.",
        "Educational Only: Not automated trading or financial advice.",
    ], size=13.5, space_after=11)

    # SLIDE 18: FUTURE SCOPE
    s = prs.slides.add_slide(blank)
    _header(s, 18, "Chapter 17 • Roadmap", "Future Scope & Enhancements",
            "Outline high-impact next steps appropriate for Semester IV major project extension or research publication.")
    items_f = [
        ("01", "Financial News Sentiment (FinBERT)", "Combine real-time news & earnings-call NLP sentiment with OHLCV features.", INDIGO),
        ("02", "Macroeconomic Factors", "Add VIX, USD/INR rate, bond yields, and crude oil as exogenous variables.", CYAN),
        ("03", "Walk-Forward Validation", "Expanding-window backtests across bull, bear, and sideways regimes.", EMERALD),
        ("04", "Cloud & Portfolio Suite", "Docker/Cloud deployment, Sharpe optimization, VaR & scheduled alerts.", AMBER),
    ]
    for i, (num, ttl, desc, col) in enumerate(items_f):
        rr, cc = divmod(i, 2)
        xx = 0.65 + cc * 6.20
        yy = 1.70 + rr * 2.45
        _rect(s, xx, yy, 5.80, 2.05, WHITE, BORDER, 1.0, rounded=True)
        _rect(s, xx, yy, 0.16, 2.05, col)
        _text(s, xx + 0.35, yy + 0.25, 0.9, 0.45, num, size=24, color=col, bold=True)
        _text(s, xx + 0.35, yy + 0.78, 5.1, 0.40, ttl, size=16.5, color=NAVY, bold=True)
        _text(s, xx + 0.35, yy + 1.24, 5.1, 0.65, desc, size=12.5, color=SLATE)

    # SLIDE 19: CONCLUSION
    s = prs.slides.add_slide(blank)
    _header(s, 19, "Chapter 18 • Summary", "Conclusion",
            "Close with the three core takeaways: end-to-end automation, honest leak-free benchmarking, and real-world prediction verification.")
    _rect(s, 0.65, 1.70, 12.0, 2.35, DARK_CARD, rounded=True)
    _text(s, 1.0, 2.05, 11.3, 1.7,
          "We delivered a complete, production-structured Data Science platform integrating live multi-exchange "
          "data collection, causal technical indicators, Statistical + ML + Deep Learning forecasting, dual Ensemble "
          "modeling, empirical uncertainty estimation, and automated SQLite verification.",
          size=17.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    _kpi_card(s, 0.65, 4.45, 3.75, 1.75, "Live Models Verified", "10 Base + 2 Ens.", "XGBoost hook ready • PyTorch DL", CYAN)
    _kpi_card(s, 4.78, 4.45, 3.75, 1.75, "Best Test Benchmark", "RMSE $12.54", "Transformer beat Naive ($13.01)", EMERALD)
    _kpi_card(s, 8.91, 4.45, 3.75, 1.75, "Delivery Formats", "App + Notebook", "8-page Dashboard + 39-ch. PDF", INDIGO)

    # SLIDE 20: THANK YOU
    s = prs.slides.add_slide(blank)
    _set_bg(s, DARK_BG)
    ty_path = ASSETS / "hero_thankyou_composed.jpg"
    if ty_path.exists():
        s.shapes.add_picture(str(ty_path), 0, 0, width=SW, height=SH)
    _rect(s, 5.4, 1.85, 2.5, 0.08, CYAN_GLOW)
    _text(s, 1.0, 2.15, 11.33, 1.2, "THANK YOU", size=54, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    _text(s, 1.5, 3.45, 10.33, 0.65,
          "Questions, Discussion & Viva-Voce",
          size=24, color=CYAN_GLOW, bold=True, align=PP_ALIGN.CENTER)
    _rect(s, 3.2, 4.45, 6.93, 0.02, RGBColor(0x33, 0x41, 0x55))
    _text(s, 1.5, 4.75, 10.33, 1.35,
          "STOCK MARKET ANALYSIS & PREDICTION\n"
          "Using Statistical, Machine Learning and Deep Learning Techniques\n\n"
          "A.V. College of Arts, Science & Commerce (Autonomous) • Dept. of Data Science (PG)\n"
          "R25 MDS-308 Mini Project  |  Live Demo: http://localhost:8501",
          size=13, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.CENTER)
    s.notes_slide.notes_text_frame.text = (
        "Thank you for your time and attention! We are now open for the 10-minute discussion and viva-voce, "
        "and can demonstrate the live dashboard at http://localhost:8501 or the Jupyter Notebook StockAI_Demo.ipynb."
    )

    prs.save(str(PPTX_OUT))
    print(f"PPTX_BUILT: {PPTX_OUT} ({PPTX_OUT.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
