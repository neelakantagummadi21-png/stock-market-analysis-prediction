"""Generate a comprehensive ~50-page A4 academic PDF report (39 chapters + 4 Appendices) via ReportLab."""

import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "deliverables" / "assets"
PDF_OUT = ROOT / "deliverables" / "STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.pdf"

NVDA = json.loads((ASSETS / "real_results.json").read_text(encoding="utf-8"))
REL = json.loads((ASSETS / "real_results_reliance.json").read_text(encoding="utf-8"))

# Palette
NAVY = colors.HexColor("#0F172A")
INDIGO = colors.HexColor("#3730A3")
CYAN = colors.HexColor("#0284C7")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
CODE_BG = colors.HexColor("#0F172A")
WARN_BG = colors.HexColor("#FEF3C7")
WARN_BORDER = colors.HexColor("#D97706")

PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 1.44 * inch


class ThesisDoc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            if flowable.style.name == "ChapterTitle":
                self.notify("TOCEntry", (0, flowable.getPlainText(), self.page))
            elif flowable.style.name == "SubHeading":
                self.notify("TOCEntry", (1, flowable.getPlainText(), self.page))


def make_styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("CollegeTop", fontName="Helvetica-Bold", fontSize=12.5, leading=16.5, textColor=NAVY, alignment=TA_CENTER))
    s.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=21, leading=27, textColor=NAVY, alignment=TA_CENTER, spaceBefore=10, spaceAfter=6))
    s.add(ParagraphStyle("CoverSub", fontName="Helvetica-Bold", fontSize=12, leading=16.5, textColor=INDIGO, alignment=TA_CENTER, spaceAfter=10))
    s.add(ParagraphStyle("ChapterTitle", fontName="Helvetica-Bold", fontSize=14.2, leading=18.5, textColor=NAVY, spaceBefore=10, spaceAfter=5, keepWithNext=True))
    s.add(ParagraphStyle("SubHeading", fontName="Helvetica-Bold", fontSize=10.8, leading=14.5, textColor=INDIGO, spaceBefore=10, spaceAfter=4, keepWithNext=True))
    s.add(ParagraphStyle("Body", fontName="Helvetica", fontSize=9.9, leading=14.8, textColor=colors.HexColor("#1E293B"), alignment=TA_JUSTIFY, spaceAfter=6.5))
    s.add(ParagraphStyle("BulletItem", fontName="Helvetica", fontSize=9.6, leading=14.0, textColor=colors.HexColor("#1E293B"), leftIndent=14, firstLineIndent=-8, spaceAfter=3.5))
    s.add(ParagraphStyle("Caption", fontName="Helvetica-Oblique", fontSize=8.5, leading=11.6, textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=9))
    s.add(ParagraphStyle("CodeBlock", fontName="Courier", fontSize=7.4, leading=10.2, textColor=colors.HexColor("#E2E8F0"), backColor=CODE_BG, leftIndent=6, rightIndent=6, borderPadding=8, spaceBefore=5, spaceAfter=8))
    s.add(ParagraphStyle("FormulaBox", fontName="Courier-Bold", fontSize=8.8, leading=13.0, textColor=NAVY, backColor=LIGHT_BG, alignment=TA_CENTER, borderColor=BORDER, borderWidth=0.6, borderPadding=7, spaceBefore=5, spaceAfter=7))
    s.add(ParagraphStyle("NoteBox", fontName="Helvetica-Oblique", fontSize=8.8, leading=12.8, textColor=colors.HexColor("#92400E"), backColor=WARN_BG, borderColor=WARN_BORDER, borderWidth=0.8, borderPadding=7, spaceBefore=5, spaceAfter=8))
    s.add(ParagraphStyle("SmallCenter", fontName="Helvetica", fontSize=8.7, leading=12.2, textColor=SLATE, alignment=TA_CENTER))
    s.add(ParagraphStyle("TOCH0", fontName="Helvetica-Bold", fontSize=8.7, leading=11.8, textColor=NAVY, leftIndent=0, spaceBefore=1.8))
    s.add(ParagraphStyle("TOCH1", fontName="Helvetica", fontSize=7.9, leading=10.2, textColor=SLATE, leftIndent=14))
    s.add(ParagraphStyle("Ref", fontName="Helvetica", fontSize=8.8, leading=13.0, leftIndent=18, firstLineIndent=-18, spaceAfter=4))
    return s


def draw_hf(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(0.72 * inch, PAGE_H - 0.56 * inch, PAGE_W - 0.72 * inch, PAGE_H - 0.56 * inch)
    canvas.setFont("Helvetica-Bold", 7.6)
    canvas.setFillColor(INDIGO)
    canvas.drawString(0.72 * inch, PAGE_H - 0.46 * inch, "STOCK MARKET ANALYSIS & PREDICTION")
    canvas.setFont("Helvetica", 7.3)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(PAGE_W - 0.72 * inch, PAGE_H - 0.46 * inch, "A.V. College (Autonomous) • R25 MDS-308 Mini Project")
    canvas.line(0.72 * inch, 0.56 * inch, PAGE_W - 0.72 * inch, 0.56 * inch)
    canvas.setFont("Helvetica", 7.3)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.72 * inch, 0.40 * inch, "Department of Data Science (PG) — M.Sc. (Data Science), Sem III (2026–2027)")
    canvas.setFont("Helvetica-Bold", 7.8)
    canvas.setFillColor(NAVY)
    canvas.drawRightString(PAGE_W - 0.72 * inch, 0.40 * inch, f"Page {doc.page}")
    canvas.restoreState()


def tbl(rows, widths=None, header_bg=NAVY, font_size=8.1, pad_v=4.8):
    t = Table(rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), font_size + 0.3),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), font_size),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
    ]))
    return t


def fig(story, filename, width_in, caption, styles):
    p = ASSETS / filename
    if not p.exists():
        return
    with PILImage.open(p) as im:
        wp, hp = im.size
    w_pt = min(width_in * inch, CONTENT_W)
    h_pt = w_pt * (hp / wp)
    if h_pt > 6.2 * inch:
        h_pt = 6.2 * inch
        w_pt = h_pt * (wp / hp)
    story.append(KeepTogether([Spacer(1, 5), Image(str(p), width=w_pt, height=h_pt), Paragraph(caption, styles["Caption"])]))


def ch(story, title, styles, pb=True):
    if pb:
        story.append(PageBreak())
    story.append(Paragraph(title, styles["ChapterTitle"]))
    line = Table([[""]], colWidths=[CONTENT_W], rowHeights=[1.8])
    line.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CYAN)]))
    story.append(line)
    story.append(Spacer(1, 8))


def bullets(story, items, styles):
    for it in items:
        story.append(Paragraph(f"• {it}", styles["BulletItem"]))
    story.append(Spacer(1, 4))


def build():
    st = make_styles()
    doc = ThesisDoc(
        str(PDF_OUT), pagesize=A4,
        leftMargin=0.72 * inch, rightMargin=0.72 * inch,
        topMargin=0.74 * inch, bottomMargin=0.72 * inch,
        title="STOCK MARKET ANALYSIS & PREDICTION",
        author="M.Sc. Data Science Mini Project Group — A.V. College (Autonomous)",
    )
    S = []

    # ── PAGE 1: TITLE PAGE ──
    S.append(Spacer(1, 8))
    hdr = Table([[Paragraph(
        "A.V. COLLEGE OF ARTS, SCIENCE &amp; COMMERCE (AUTONOMOUS)<br/>"
        "<font size='9' color='#334155'>(Affiliated to Osmania University)  •  Estd. 1968<br/>"
        "Gaganmahal, Hyderabad – 500029, Telangana  |  Accredited 'B++' by NAAC (3rd Cycle)<br/>"
        "Phone: 040-27637751  •  www.avcollege.in</font>", st["CollegeTop"])]], colWidths=[CONTENT_W])
    hdr.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.5, NAVY), ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                             ("TOPPADDING", (0, 0), (-1, -1), 11), ("BOTTOMPADDING", (0, 0), (-1, -1), 11)]))
    S.append(hdr)
    S.append(Spacer(1, 16))
    S.append(Paragraph("DEPARTMENT OF DATA SCIENCE (PG)", ParagraphStyle("D", fontName="Helvetica-Bold", fontSize=11.5, textColor=CYAN, alignment=TA_CENTER, spaceAfter=4)))
    S.append(Paragraph("M.Sc. (DATA SCIENCE)  —  SEMESTER III  (2026–2027)", st["SmallCenter"]))
    S.append(Paragraph("<b>R25 MDS-308  |  PAPER VIII: PRACTICAL-IV: MINI PROJECT</b><br/>Credits: 2  •  SEE: 50 Marks  •  Hours/Week: 4L", st["SmallCenter"]))
    S.append(Spacer(1, 16))
    tbox = Table([[Paragraph("STOCK MARKET ANALYSIS<br/>&amp; PREDICTION", st["CoverTitle"])],
                  [Paragraph("Using Statistical, Machine Learning and Deep Learning Techniques", st["CoverSub"])]], colWidths=[CONTENT_W])
    tbox.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 2.5, INDIGO), ("LINEBELOW", (0, -1), (-1, -1), 2.5, INDIGO),
                              ("BACKGROUND", (0, 0), (-1, -1), ALT_ROW), ("TOPPADDING", (0, 0), (-1, 0), 14), ("BOTTOMPADDING", (0, -1), (-1, -1), 12)]))
    S.append(tbox)
    S.append(Spacer(1, 14))
    if (ASSETS / "hero_cover_composed.jpg").exists():
        S.append(Image(str(ASSETS / "hero_cover_composed.jpg"), width=CONTENT_W, height=2.45 * inch))
    S.append(Spacer(1, 14))
    S.append(Paragraph("<i>A Mini Project Report Submitted in Partial Fulfillment of the Requirements for the Degree of</i><br/><b>Master of Science in Data Science</b>", st["SmallCenter"]))
    S.append(Spacer(1, 12))
    S.append(tbl([
        ["S.No.", "Student Name (Placeholder)", "Hall Ticket / Roll No.", "Primary Role"],
        ["1", "[Student Name 1]", "[Roll No. 1]", "Data Collection & Preprocessing Lead"],
        ["2", "[Student Name 2]", "[Roll No. 2]", "Statistical & ML Modeling Lead"],
        ["3", "[Student Name 3]", "[Roll No. 3]", "Deep Learning & Ensemble Lead"],
        ["4", "[Student Name 4 — Optional]", "[Roll No. 4]", "Dashboard UI, SQLite & Documentation"],
    ], [0.55 * inch, 2.35 * inch, 1.55 * inch, CONTENT_W - 4.45 * inch]))
    S.append(Spacer(1, 16))
    sup = Table([["Under the Guidance of:", "Head of the Department:"],
                 ["[Internal Supervisor Name & Designation]\nDepartment of Data Science (PG)",
                  "[HOD Name & Designation]\nChairperson (BOS), Dept. of Data Science (PG)"]],
                colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    sup.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("TEXTCOLOR", (0, 0), (-1, 0), INDIGO),
                             ("FONTSIZE", (0, 0), (-1, -1), 8.8), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 4)]))
    S.append(sup)
    S.append(Spacer(1, 14))
    S.append(Paragraph("<b>Academic Year: 2026–2027</b>", st["SmallCenter"]))

    # ── PAGE 2: CERTIFICATE ──
    ch(S, "2. Certificate", st)
    S.append(Spacer(1, 16))
    S.append(Paragraph("<b>A.V. COLLEGE OF ARTS, SCIENCE &amp; COMMERCE (AUTONOMOUS)</b><br/>"
                       "<font size='9'>(Affiliated to Osmania University) — Gaganmahal, Hyderabad – 500029, Telangana</font><br/>"
                       "<b><font color='#3730A3'>DEPARTMENT OF DATA SCIENCE (PG)</font></b>", st["CollegeTop"]))
    S.append(Spacer(1, 22))
    S.append(Paragraph(
        "This is to certify that the Mini Project Report entitled <b>“STOCK MARKET ANALYSIS &amp; PREDICTION: "
        "Using Statistical, Machine Learning and Deep Learning Techniques”</b> is a bona fide record of project work "
        "carried out by the following M.Sc. (Data Science) Semester-III students under our guidance and supervision "
        "in partial fulfillment of the requirements for the course <b>R25 MDS-308: PAPER VIII — PRACTICAL-IV: MINI PROJECT</b> "
        "during the academic year <b>2026–2027</b>.", st["Body"]))
    S.append(Spacer(1, 14))
    S.append(tbl([["S.No.", "Student Name", "Hall Ticket Number"],
                  ["1", "[Student Name 1]", "[Roll No. 1]"],
                  ["2", "[Student Name 2]", "[Roll No. 2]"],
                  ["3", "[Student Name 3]", "[Roll No. 3]"],
                  ["4", "[Student Name 4 — Optional]", "[Roll No. 4]"]],
                 [0.65 * inch, 3.6 * inch, CONTENT_W - 4.25 * inch]))
    S.append(Spacer(1, 16))
    S.append(Paragraph(
        "The work presented herein follows institutional thesis standards and has not been submitted elsewhere for "
        "any degree or diploma. Two duly signed bound copies are submitted in accordance with R25 MDS-308 norms.", st["Body"]))
    S.append(Spacer(1, 60))
    sigs = Table([
        ["____________________________", "____________________________"],
        ["<b>Internal Supervisor</b>\n[Name &amp; Designation]\nDept. of Data Science (PG)",
         "<b>Head of the Department</b>\n[HOD Name], Chairperson (BOS)\nDept. of Data Science (PG)"],
        ["", ""],
        ["____________________________", "____________________________"],
        ["<b>Industry Representative</b>\n(If Applicable / Internship)",
         "<b>External Examiner</b>\nViva-Voce Examination"],
    ], colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    sigs.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 8.8),
                              ("BOTTOMPADDING", (0, 2), (-1, 2), 34), ("TOPPADDING", (0, 0), (-1, -1), 5)]))
    S.append(sigs)
    S.append(Spacer(1, 26))
    S.append(Paragraph("Date: ____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Place: Hyderabad, Telangana", st["SmallCenter"]))

    # ── PAGE 3: DECLARATION ──
    ch(S, "3. Declaration", st)
    S.append(Spacer(1, 16))
    S.append(Paragraph(
        "We hereby declare that the Mini Project Report titled <b>“STOCK MARKET ANALYSIS &amp; PREDICTION: "
        "Using Statistical, Machine Learning and Deep Learning Techniques”</b> submitted to the "
        "<b>Department of Data Science (PG), A.V. College of Arts, Science &amp; Commerce (Autonomous), "
        "Affiliated to Osmania University, Hyderabad</b>, for <b>R25 MDS-308 (Paper VIII: Practical-IV: Mini Project)</b> "
        "is an original account of work conducted during Semester III (2026–2027) under the guidance of <b>[Internal Supervisor Name]</b>.", st["Body"]))
    S.append(Paragraph(
        "We confirm that all empirical tables, charts, and metrics reported in Chapters 23–34 were produced directly "
        "from executing our implemented software on live Yahoo Finance historical data for NVIDIA Corporation (NVDA) "
        "and Reliance Industries Limited (RELIANCE.NS). All pending multi-ticker evaluations, optional XGBoost runs, "
        "and institutional names are transparently marked as placeholders. Every consulted reference, API, and open-source "
        "software library has been duly cited.", st["Body"]))
    S.append(Spacer(1, 36))
    S.append(tbl([["S.No.", "Student Name", "Hall Ticket No.", "Signature"],
                  ["1", "[Student Name 1]", "[Roll No. 1]", "______________________"],
                  ["2", "[Student Name 2]", "[Roll No. 2]", "______________________"],
                  ["3", "[Student Name 3]", "[Roll No. 3]", "______________________"],
                  ["4", "[Student Name 4 — Optional]", "[Roll No. 4]", "______________________"]],
                 [0.6 * inch, 2.3 * inch, 1.45 * inch, CONTENT_W - 4.35 * inch], pad_v=10))
    S.append(Spacer(1, 26))
    S.append(Paragraph("Date: ____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Place: Hyderabad, Telangana", st["Body"]))

    # ── PAGE 4: ACKNOWLEDGEMENT ──
    ch(S, "4. Acknowledgement", st)
    S.append(Spacer(1, 14))
    for para in [
        "We express our heartfelt gratitude to the Management and Principal of <b>A.V. College of Arts, Science &amp; Commerce (Autonomous), Gaganmahal, Hyderabad</b>, for fostering an inspiring academic environment and providing the computing infrastructure that enabled this mini project.",
        "We sincerely thank <b>[HOD Name], Head of the Department and Chairperson (BOS), Department of Data Science (PG)</b>, for thoughtful academic leadership and constant encouragement throughout the M.Sc. (Data Science) program.",
        "We are profoundly grateful to our Internal Supervisor, <b>[Internal Supervisor Name &amp; Designation]</b>, whose rigorous reviews during the Week-2 Project Design Seminar, Week-8 Project Progress Seminar, and technical consultations guided us toward leak-free time-series validation, multi-market benchmarking, and clear scholarly writing.",
        "We gratefully acknowledge the global open-source scientific Python community—creators and maintainers of Pandas, NumPy, Scikit-learn, Statsmodels, PyTorch, LightGBM, XGBoost, Plotly, Matplotlib, Streamlit, SQLite, and yfinance—whose tools made this work reproducible and accessible.",
        "Finally, we thank our parents, family members, and classmates for their patience, moral support, and constructive discussions during every phase of development and documentation.",
    ]:
        S.append(Paragraph(para, st["Body"]))
        S.append(Spacer(1, 4))

    # ── PAGE 5: ABSTRACT ──
    ch(S, "5. Abstract", st)
    S.append(Spacer(1, 8))
    S.append(Paragraph(
        "Stock market price prediction remains one of the most demanding challenges in quantitative data science due to "
        "non-linearity, high signal-to-noise ratio, volatility clustering, and sudden regime shifts driven by macroeconomic "
        "and corporate news. Despite abundant academic tutorials, many student projects depend on static manually uploaded "
        "CSV datasets, rely on a single isolated model, suffer from severe look-ahead data leakage, display point estimates "
        "without uncertainty intervals, and omit any post-prediction verification against realized market prices.", st["Body"]))
    S.append(Paragraph(
        "This project presents <b>STOCK MARKET ANALYSIS &amp; PREDICTION</b>, an automated, leak-free, multi-market "
        "analytics and forecasting platform supporting both <b>Indian (NSE/BSE)</b> and <b>International (NASDAQ, NYSE, "
        "LSE, TSE, HKEX, TSX, ASX, XETRA)</b> exchanges. Users enter any company name or ticker symbol (e.g., <i>TCS, INFY, "
        "RELIANCE, NVDA, AAPL, TSLA</i>), and the system automatically retrieves historical OHLCV and Adjusted Close series "
        "via the <b>YFinance API</b>, computes causal technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands, ATR, "
        "Stochastic, ADX, OBV), and engineers <b>41 stationary predictive features</b>.", st["Body"]))
    S.append(Paragraph(
        "Using a strict chronological <b>70% / 15% / 15% Train / Validation / Test split</b> and predicting stationary "
        "forward percentage returns, the platform evaluates three forecasting paradigms: Statistical (<b>ARIMA</b> with "
        "AIC order selection and Kalman updates), Machine Learning (<b>Ridge Linear Regression, Random Forest, LightGBM, "
        "SVR</b>, plus optional <b>XGBoost</b> module), and Deep Learning (<b>LSTM, GRU, BiLSTM with Temporal Attention, "
        "CNN-LSTM, Transformer</b> implemented in PyTorch 2.16.0). Individual forecasts are synthesized using both an "
        "<b>Inverse-RMSE Weighted Average</b> and a <b>Regularized Positive Ridge Meta-Model</b> across four horizons "
        "(1D, 5D, 10D, 30D) with empirical 90% uncertainty bands.", st["Body"]))
    S.append(Paragraph(
        f"Dual-market empirical testing verified real unseen performance across both the US and Indian equity markets. "
        f"On <b>NVIDIA Corporation (NVDA, NASDAQ, {NVDA['clean_report']['clean_rows']} sessions)</b>, the Transformer "
        f"achieved the lowest 5-day unseen-test RMSE of <b>${NVDA['eval_5d'][0]['RMSE']:.2f}</b> (MAPE <b>{NVDA['eval_5d'][0]['MAPE (%)']:.2f}%</b>, "
        f"DA <b>{NVDA['eval_5d'][0]['Dir. Acc. (%)']:.1f}%</b>), beating the Naive Random Walk baseline ($13.01). On "
        f"<b>Reliance Industries (RELIANCE.NS, NSE, {REL['clean_rows']} sessions)</b>, the system similarly benchmarked "
        f"all 10 installed models alongside 2 ensembles. Predictions are logged to <b>SQLite</b> for live historical "
        "verification and interpreted by a deterministic <b>AI Financial Market Analyst</b> inside an 8-page Streamlit "
        "web dashboard and companion Jupyter Notebook.", st["Body"]))
    S.append(Spacer(1, 10))
    S.append(Paragraph(
        "<b>Keywords:</b> Stock Market Forecasting, Time-Series Analysis, ARIMA, Random Forest, XGBoost, LightGBM, SVR, "
        "LSTM, GRU, BiLSTM, CNN-LSTM, Transformer, Ensemble Learning, YFinance API, Streamlit, SQLite Verification.",
        st["FormulaBox"]))

    # ── PAGE 6: TABLE OF CONTENTS ──
    ch(S, "6. Table of Contents", st)
    toc = TableOfContents()
    toc.levelStyles = [st["TOCH0"], st["TOCH1"]]
    toc.dotsMinLevel = 0
    S.append(toc)

    # ── PAGE 7: LIST OF FIGURES ──
    ch(S, "7. List of Figures", st)
    S.append(tbl([
        ["Fig. No.", "Figure Title", "Chapter"],
        ["Figure 1", "Modern Fintech Analytics Workstation Visual Illustration", "Ch. 9"],
        ["Figure 2", "Five-Tier Modular System Architecture Diagram", "Ch. 18"],
        ["Figure 3", "Level-0 Data Flow Diagram (Context Diagram)", "Ch. 19"],
        ["Figure 4", "Level-1 Data Flow Diagram (Functional Decomposition)", "Ch. 19"],
        ["Figure 5", "UML Use Case Diagram", "Ch. 20"],
        ["Figure 6", "End-to-End System Execution Flowchart", "Ch. 21"],
        ["Figure 7", "Leak-Free Chronological Time-Series Split (70 / 15 / 15)", "Ch. 22"],
        ["Figure 8", "12-Week Project Work Plan Gantt Chart (R25 MDS-308)", "Ch. 22"],
        ["Figure 9", "NVDA Historical Close, Moving Averages, Bollinger Bands, RSI & MACD", "Ch. 25"],
        ["Figure 10", "Daily Return Distributions & Rolling Volatility (NVDA vs RELIANCE.NS)", "Ch. 25"],
        ["Figure 11", "Technical Indicator Pearson Correlation Matrix (NVDA, 3Y)", "Ch. 25"],
        ["Figure 12", "Deep Learning Architectures: LSTM, GRU & Transformer Encoder", "Ch. 28"],
        ["Figure 13", "Deep Learning Validation Loss Convergence (Huber Loss, RELIANCE.NS)", "Ch. 29"],
        ["Figure 14", "SQLite Database Entity-Relationship (ER) Schema", "Ch. 31"],
        ["Figure 15", "Illustrative Streamlit Dashboard Interface Overview (http://localhost:8501)", "Ch. 32"],
        ["Figure 16", "Out-of-Sample Model Performance — 5D RMSE & Directional Accuracy (NVDA)", "Ch. 33"],
        ["Figure 17", "NVDA Multi-Horizon Ensemble Forecast Fan Chart (90% CI)", "Ch. 33"],
        ["Figure 18", "Indian Market Case Study: RELIANCE.NS Technical Indicators (NSE)", "Ch. 33"],
        ["Figure 19", "Random Forest Feature Importances & Ensemble Weights (RELIANCE.NS)", "Ch. 33"],
        ["Figure 20", "Actual vs Predicted Prices — NVDA Unseen Test Set (5D Horizon)", "Ch. 34"],
        ["Figure 21", "Actual vs Predicted Prices — RELIANCE.NS Unseen Test Set (5D Horizon)", "Ch. 34"],
        ["Figure 22", "Residual Error Distribution — RELIANCE.NS Ensemble (5D Horizon)", "Ch. 34"],
    ], [0.85 * inch, 5.0 * inch, CONTENT_W - 5.85 * inch], font_size=7.7))

    # ── PAGE 8: LIST OF TABLES ──
    ch(S, "8. List of Tables", st)
    S.append(tbl([
        ["Table No.", "Table Title", "Chapter"],
        ["Table 1", "Research Questions Addressed by the Project", "Ch. 10"],
        ["Table 2", "Mapping of Objectives to R25 MDS-308 Course Outcomes", "Ch. 11"],
        ["Table 3", "Comparison of Existing Systems vs Proposed Platform", "Ch. 13"],
        ["Table 4", "Literature Survey — 15 Seminal & Recent Studies", "Ch. 14"],
        ["Table 5", "Functional Requirements Specification (FR-1 to FR-10)", "Ch. 15"],
        ["Table 6", "Non-Functional Requirements Specification (NFR-1 to NFR-6)", "Ch. 15"],
        ["Table 7", "Minimum & Recommended Hardware Specifications", "Ch. 16"],
        ["Table 8", "Verified Software Stack & Library Versions", "Ch. 17"],
        ["Table 9", "Data Dictionary for Core System Entities & DFD Flows", "Ch. 19"],
        ["Table 10", "Use Case Specification Summary", "Ch. 20"],
        ["Table 11", "Individual Roles & Work Distribution (R25 MDS-308 Group)", "Ch. 22"],
        ["Table 12", "Supported Global & Indian Stock Exchange Suffixes", "Ch. 23"],
        ["Table 13", "Live Sample OHLCV Records Retrieved for NVDA", "Ch. 23"],
        ["Table 14", "Automated Data Cleaning Audit Report (NVDA 3Y)", "Ch. 24"],
        ["Table 15", "Complete Taxonomy of 41 Engineered Causal Features", "Ch. 26"],
        ["Table 16", "ML & Statistical Model Hyperparameter Matrix", "Ch. 27"],
        ["Table 17", "Deep Learning Training Presets & Runtime Estimates", "Ch. 29"],
        ["Table 18", "Evaluation Metric Formulas & Optimization Direction", "Ch. 30"],
        ["Table 19", "Project Codebase Module Responsibilities", "Ch. 31"],
        ["Table 20", "Eight Interactive Streamlit Dashboard Pages", "Ch. 32"],
        ["Table 21", "NVDA 5-Day Out-of-Sample Test Metrics (106 Samples)", "Ch. 33"],
        ["Table 22", "RELIANCE.NS 5-Day Out-of-Sample Test Metrics (NSE)", "Ch. 33"],
        ["Table 23", "Extended Multi-Ticker & XGBoost Results Placeholder", "Ch. 33"],
        ["Table 24", "Risk Register & Mitigation Matrix", "Ch. 36"],
        ["Table 25", "Software Verification & Integration Test Cases", "App. A"],
    ], [0.85 * inch, 5.0 * inch, CONTENT_W - 5.85 * inch], font_size=7.4, pad_v=3.6))

    # ── CH 9: INTRODUCTION (2 pages) ──
    ch(S, "9. Introduction", st)
    S.append(Paragraph("9.1 Background of Financial Markets", st["SubHeading"]))
    S.append(Paragraph(
        "Capital markets serve as the primary mechanism for global price discovery, liquidity provision, and long-term "
        "wealth creation. In India, equity trading is anchored by the <b>National Stock Exchange (NSE)</b> and "
        "<b>Bombay Stock Exchange (BSE)</b>, whose flagship benchmarks—NIFTY 50 and SENSEX—track leading enterprises "
        "across IT services, banking, energy, pharmaceuticals, and consumer goods. Globally, venues such as "
        "<b>NASDAQ</b>, <b>NYSE</b>, <b>LSE</b>, <b>TSE</b>, and <b>HKEX</b> facilitate trillions of dollars in "
        "daily equity turnover, generating richly structured daily time-series records (OHLCV: Open, High, Low, Close, "
        "Adjusted Close, and Volume).", st["Body"]))
    S.append(Paragraph("9.2 Evolution of Quantitative Price Forecasting", st["SubHeading"]))
    S.append(Paragraph(
        "Early quantitative approaches relied on linear econometric models—notably Box–Jenkins AutoRegressive Integrated "
        "Moving Average (ARIMA) models—assuming constant variance and linear autocorrelation. As market microstructure "
        "grew more complex, researchers embraced non-parametric machine learning algorithms including Support Vector "
        "Regression (SVR), Random Forests, and gradient boosted decision trees (XGBoost, LightGBM), capable of modeling "
        "non-linear interactions among technical indicators. Over the past decade, deep sequence architectures—Long "
        "Short-Term Memory (LSTM), Gated Recurrent Units (GRU), Bidirectional LSTMs, hybrid CNN-LSTMs, and self-attention "
        "Transformers—have emerged as powerful tools for capturing temporal patterns across multi-feature lookback windows.", st["Body"]))
    fig(S, "stock_analytics_lab.jpg", 6.2,
        "Figure 1: Modern financial analytics workstation illustrating multi-monitor candlestick tracking, technical overlays, and AI forecasting workflows.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 1 reflects the practical goal of this project: transforming isolated "
                       "data-science scripts into an approachable, unified visual workstation for live analysis.", st["Body"]))
    S.append(PageBreak())
    S.append(Paragraph("9.3 Market Efficiency vs Empirical Predictability", st["SubHeading"]))
    S.append(Paragraph(
        "Under Fama’s (1970) semi-strong Efficient Market Hypothesis (EMH), publicly available historical prices and "
        "financial statements are rapidly priced into equities, preventing guaranteed risk-free profits. Consequently, "
        "modern academic forecasting systems avoid claiming infallible price targets. Instead, they focus on extracting "
        "modest statistical edge, measuring <i>directional accuracy</i> relative to random guessing, comparing every model "
        "honestly against a <i>Naive Random Walk baseline</i>, and quantifying <i>empirical uncertainty intervals</i> "
        "that widen with volatility and forecast horizon.", st["Body"]))
    S.append(Paragraph("9.4 Motivation & Scope of the Project", st["SubHeading"]))
    S.append(Paragraph(
        "Students, retail investors, and academic researchers often struggle to bridge the gap between raw financial APIs "
        "and disciplined machine-learning evaluation. This mini project addresses both Indian (NSE/BSE) and international "
        "equities through a single zero-upload platform combining automated Yahoo Finance ingestion, 41 causal engineered "
        "features, three distinct AI model families, dual ensemble strategies, SQLite-based real-world verification, and "
        "a deterministic AI Financial Market Analyst.", st["Body"]))
    bullets(S, [
        "<b>Scope Included:</b> Daily OHLCV equities across 10 major exchanges, technical indicators, multi-horizon ML/DL/statistical forecasting, interactive dashboard, Jupyter notebook, and actual-price audit DB.",
        "<b>Scope Excluded:</b> Automated live order execution / brokerage API trading, high-frequency tick-level order-book modeling, and guaranteed financial investment recommendations.",
    ], st)

    # ── CH 10: PROBLEM STATEMENT ──
    ch(S, "10. Problem Statement", st)
    S.append(Paragraph(
        "Despite widespread availability of stock-prediction tutorials online, five systemic flaws undermine the "
        "credibility and usability of typical academic implementations:", st["Body"]))
    bullets(S, [
        "<b>1. Manual Dataset Dependency:</b> Static CSV/Excel uploads quickly become stale and restrict experimentation to one or two pre-downloaded companies.",
        "<b>2. Single-Algorithm Tunnel Vision:</b> Presenting only an isolated LSTM or Linear Regression prevents cross-paradigm comparison across shifting market regimes.",
        "<b>3. Look-Ahead Bias &amp; Data Leakage:</b> Random train/test shuffling and full-series scaling leak future information into training, yielding unrealistically high R² scores that collapse live.",
        "<b>4. Missing Uncertainty Quantification:</b> Displaying single point prices without confidence intervals obscures market volatility and inter-model disagreement.",
        "<b>5. Lack of Real-World Verification:</b> Rarely are past forecasts persisted and audited against realized closing prices after target dates elapse.",
    ], st)
    S.append(Spacer(1, 6))
    S.append(tbl([
        ["RQ ID", "Research Question Investigated", "Addressed In"],
        ["RQ1", "How can live multi-exchange data (NSE/BSE & Global) be ingested cleanly without CSV uploads?", "Ch. 23–24"],
        ["RQ2", "How do stationary return targets & chronological splits prevent data leakage in equity ML/DL?", "Ch. 22, 26"],
        ["RQ3", "How do Statistical (ARIMA), ML (RF/LGBM/SVR), and DL (LSTM/GRU/Transformer) compare on unseen data?", "Ch. 33–34"],
        ["RQ4", "Does combining model families via validation-weighted ensembles stabilize directional accuracy?", "Ch. 29, 33"],
        ["RQ5", "How can past forecasts be verified automatically against actual market closes over time?", "Ch. 31, 34"],
    ], [0.7 * inch, 4.95 * inch, CONTENT_W - 5.65 * inch], font_size=8.2))
    S.append(Paragraph("Table 1: Core research questions formulated from the problem statement.", st["Caption"]))

    # ── CH 11: OBJECTIVES ──
    ch(S, "11. Objectives", st)
    S.append(Paragraph(
        "The primary objectives of this project are aligned directly with the <b>R25 MDS-308 Mini Project</b> outcomes "
        "specified by A.V. College of Arts, Science &amp; Commerce (Autonomous):", st["Body"]))
    bullets(S, [
        "Build an automated multi-exchange data collection pipeline using the YFinance API (zero manual CSV uploads).",
        "Identify stocks interactively via company names or ticker symbols across NSE, BSE, NASDAQ, NYSE, LSE, TSE, HKEX, TSX, ASX, and XETRA.",
        "Implement deterministic data cleaning and strictly causal technical indicator calculation (SMA, EMA, RSI, MACD, BB, ATR, Stoch, ADX, OBV).",
        "Engineer 41 stationary features and enforce leak-free chronological 70% / 15% / 15% splits.",
        "Train and benchmark ARIMA, Ridge Linear Regression, Random Forest, XGBoost (optional), LightGBM, SVR, LSTM, GRU, BiLSTM, CNN-LSTM, and Transformer.",
        "Generate 1D, 5D, 10D, and 30D forecasts with empirical 90% uncertainty bands.",
        "Implement Weighted Average and Ridge Meta-Model ensembles using strictly validation-split errors.",
        "Evaluate models transparently via MAE, RMSE, MAPE, Directional Accuracy, and R² vs a Naive Random Walk baseline.",
        "Persist predictions in SQLite for live post-prediction verification against realized closing prices.",
        "Deliver an intuitive 8-page Streamlit dashboard, deterministic AI Financial Analyst, and reproducible Jupyter Notebook.",
    ], st)
    S.append(tbl([
        ["R25 MDS-308 Outcome", "Project Fulfillment Evidence"],
        ["Synthesize academic knowledge to real-world problems", "End-to-end multi-market live financial forecasting platform"],
        ["Evaluate economic & technical feasibility", "Open-source zero-cost stack; CPU-capable PyTorch DL"],
        ["Effective project management & planning", "12-week Gantt plan; modular 5-tier codebase"],
        ["Written & oral communication skills", "50-page thesis-style PDF, 20-slide PPTX & live viva demo"],
    ], [2.95 * inch, CONTENT_W - 2.95 * inch], font_size=8.1))
    S.append(Paragraph("Table 2: Alignment between project objectives and R25 MDS-308 course outcomes.", st["Caption"]))

    # ── CH 12: EXISTING SYSTEM ──
    ch(S, "12. Existing System", st)
    S.append(Paragraph(
        "Current approaches available to students, researchers, and individual investors fall into three broad categories, "
        "each exhibiting critical shortcomings when applied to disciplined cross-market forecasting:", st["Body"]))
    bullets(S, [
        "<b>Category A — Static Notebook Scripts:</b> Rely on manually downloaded Kaggle or Yahoo Finance CSVs, frequently hardcode file paths, target one ticker, and decay in relevance immediately.",
        "<b>Category B — Retail Charting Portals:</b> Platforms such as basic web screeners provide rich candlesticks and RSI/MACD overlays but operate as black boxes without customizable ML/DL model comparisons or statistical error metrics.",
        "<b>Category C — Single-Model Forecasting Tutorials:</b> Often train a vanilla LSTM directly on non-stationary closing prices using `MinMaxScaler` fit before splitting, producing visually flattering curves that merely lag yesterday’s price by one step (zero real predictive utility).",
    ], st)
    S.append(Paragraph(
        "None of these categories unify live Indian (NSE/BSE) and global ticker resolution, multi-family open-box model "
        "benchmarking, naive baseline testing, uncertainty intervals, and SQLite actual-price verification inside a "
        "single reproducible interface.", st["Body"]))

    # ── CH 13: PROPOSED SYSTEM ──
    ch(S, "13. Proposed System", st)
    S.append(Paragraph(
        "Our proposed <b>STOCK MARKET ANALYSIS &amp; PREDICTION</b> platform replaces fragmented scripts with an "
        "integrated, leak-free, 8-module architecture backed by live API ingestion, SQLite persistence, and dual "
        "presentation modes (8-page Streamlit web dashboard and 10-cell Jupyter Notebook). Table 3 contrasts the "
        "existing landscape against the proposed platform.", st["Body"]))
    S.append(tbl([
        ["Evaluation Dimension", "Existing / Traditional Workflows", "Proposed System"],
        ["Data Acquisition", "Manual CSV / Excel download & upload", "Automated live YFinance API ingestion"],
        ["Exchange Support", "Single market or hardcoded ticker", "Indian (NSE/BSE) & Global (10 exchanges)"],
        ["Model Diversity", "1 isolated algorithm", "ARIMA + 5 ML + 5 DL + 2 Ensembles"],
        ["Target Formulation", "Raw non-stationary price levels", "Stationary forward % returns → price"],
        ["Validation Protocol", "Random shuffle / full-data scaling", "Chronological 70/15/15 split; zero leakage"],
        ["Baseline Testing", "Rarely benchmarked", "Explicit Naive Random Walk comparison"],
        ["Uncertainty Ranges", "Point prediction only", "90% empirical CI + model disagreement"],
        ["Interpretability", "Raw numbers only", "Deterministic AI Financial Market Analyst"],
        ["Accuracy Auditing", "None", "SQLite log + actual-price verification"],
        ["Delivery Interface", "Command-line / static plots", "8-page Streamlit + Plotly + Jupyter"],
    ], [1.6 * inch, 2.35 * inch, CONTENT_W - 3.95 * inch], font_size=7.9))
    S.append(Paragraph("Table 3: Feature-by-feature comparison between existing workflows and the proposed system.", st["Caption"]))

    # ── CH 14: LITERATURE REVIEW (2 pages, 15 papers) ──
    ch(S, "14. Literature Review", st)
    S.append(Paragraph(
        "Academic research on financial forecasting spans over five decades—evolving from classical linear time-series "
        "analysis through ensemble tree learning to deep attention-based architectures. Table 4 reviews fifteen "
        "foundational and contemporary peer-reviewed studies shaping our modeling choices.", st["Body"]))
    S.append(tbl([
        ["#", "Author(s) & Year", "Technique / Focus", "Core Finding & Relevance"],
        ["1", "Box & Jenkins (1970)", "ARIMA / SARIMA", "Differenced autoregressive moving-average modeling; serves as our statistical baseline."],
        ["2", "Fama (1970)", "Efficient Market Hypothesis", "Frames predictability limits; motivates probabilistic CI bands & naive benchmarks."],
        ["3", "Bollerslev (1986)", "GARCH Volatility", "Established volatility clustering in financial returns; motivates rolling vol features."],
        ["4", "Drucker et al. (1996)", "Support Vector Regression", "RBF ε-insensitive margin regression resilient to outliers; included in ML suite."],
        ["5", "Hochreiter & Schmidhuber (1997)", "LSTM Networks", "Gated memory mitigates vanishing gradients for long-horizon sequence learning."],
        ["6", "Breiman (2001)", "Random Forest", "Bagged trees reduce variance on noisy high-dimensional tabular data."],
        ["7", "Graves & Schmidhuber (2005)", "Bidirectional LSTM", "Processes forward and backward sequence context; extended with attention here."],
        ["8", "Cho et al. (2014)", "GRU Networks", "Compact reset/update gates match LSTM with fewer parameters."],
        ["9", "Chen & Guestrin (2016)", "XGBoost", "Regularized gradient boosting dominating structured forecasting benchmarks."],
        ["10", "Ke et al. (2017)", "LightGBM", "Leaf-wise histogram boosting offering superior speed on tabular features."],
        ["11", "Vaswani et al. (2017)", "Transformer Self-Attention", "Parallel attention captures long-range dependencies without RNN bottlenecks."],
        ["12", "Fischer & Krauss (2018)", "LSTM on Equity Returns", "Proved stationary returns outperform raw price levels for directional prediction."],
        ["13", "Selvin et al. (2017)", "CNN-LSTM NSE Stocks", "Validated hybrid CNN-LSTM architectures on Indian NSE equity benchmarks."],
        ["14", "Zhou et al. (2021)", "Informer / Long-Seq Transf.", "Demonstrated Transformer effectiveness on multi-horizon time-series forecasting."],
        ["15", "Gu, Kelly & Xiu (2020)", "Empirical Asset Pricing ML", "Large-scale study showing trees & neural nets benefit from strong regularization."],
    ], [0.3 * inch, 1.55 * inch, 1.55 * inch, CONTENT_W - 3.4 * inch], font_size=7.4, pad_v=4.0))
    S.append(Paragraph("Table 4: Comprehensive literature survey of 15 foundational econometric, ML, and DL studies.", st["Caption"]))
    S.append(Paragraph("<b>Synthesis &amp; Identified Research Gap:</b> While individual papers demonstrate strong "
                       "performance for specific model families (e.g., Selvin et al. on NSE CNN-LSTM; Fischer &amp; Krauss "
                       "on return-based LSTM), very few educational/open-source platforms simultaneously integrate "
                       "classical ARIMA, regularized ML ensembles, and five PyTorch sequence architectures inside a "
                       "single leak-free evaluation harness with live historical prediction auditing. This project "
                       "bridges that gap directly.", st["Body"]))

    # ── CH 15: SYSTEM REQUIREMENTS ──
    ch(S, "15. System Requirements", st)
    S.append(Paragraph("15.1 Functional Requirements", st["SubHeading"]))
    S.append(tbl([
        ["ID", "Functional Requirement", "Priority"],
        ["FR-1", "Accept partial company name or ticker symbol and resolve to exact exchange suffix.", "High"],
        ["FR-2", "Retrieve live historical OHLCV + Adjusted Close + fundamentals via YFinance API.", "High"],
        ["FR-3", "Automatically clean duplicates, fill missing entries, and validate positive prices.", "High"],
        ["FR-4", "Compute SMA, EMA, RSI, MACD, Bollinger Bands, ATR, Stoch, ADX, and OBV.", "High"],
        ["FR-5", "Generate interactive Plotly candlesticks, volume, oscillators, and fan charts.", "High"],
        ["FR-6", "Train selected Statistical, ML, and DL models with chronological 70/15/15 splits.", "High"],
        ["FR-7", "Combine base models via Weighted Average and Ridge Meta-Model with 90% CI.", "High"],
        ["FR-8", "Compute MAE, RMSE, MAPE, Directional Accuracy, R², and Naive Baseline metrics.", "High"],
        ["FR-9", "Persist predictions in SQLite and verify due records against actual closes.", "Medium"],
        ["FR-10", "Manage personal Watchlist and export historical data / prediction logs as CSV.", "Medium"],
    ], [0.6 * inch, 5.25 * inch, CONTENT_W - 5.85 * inch], font_size=7.9))
    S.append(Paragraph("Table 5: Functional requirements specification (FR-1 to FR-10).", st["Caption"]))

    S.append(Paragraph("15.2 Non-Functional Requirements", st["SubHeading"]))
    S.append(tbl([
        ["ID", "Quality Attribute", "Target Specification"],
        ["NFR-1", "Usability", "8-page sidebar web dashboard usable without coding; optional Jupyter notebook."],
        ["NFR-2", "Performance", "Fast-preset 10-model run completes in ~35–45 seconds on standard CPU."],
        ["NFR-3", "Reliability", "Graceful handling of network hiccups, invalid tickers, or missing optional wheels."],
        ["NFR-4", "Maintainability", "Decoupled modular architecture separating `src/` modeling from `src/ui/` views."],
        ["NFR-5", "Transparency", "No fabricated metrics; deterministic AI Analyst; explicit financial disclaimer."],
        ["NFR-6", "Portability", "Pure Python + SQLite running locally on Windows, macOS, or Linux."],
    ], [0.65 * inch, 1.45 * inch, CONTENT_W - 2.1 * inch], font_size=7.9))
    S.append(Paragraph("Table 6: Non-functional requirements specification (NFR-1 to NFR-6).", st["Caption"]))

    # ── CH 16 & 17: HARDWARE & SOFTWARE ──
    ch(S, "16. Hardware Requirements", st)
    S.append(tbl([
        ["Component", "Minimum Specification", "Recommended Specification", "Role in System"],
        ["Processor (CPU)", "Intel i3 / Ryzen 3 (4 cores)", "Intel i5/i7 / Ryzen 5/7 (6+ cores)", "ARIMA, RF, LightGBM, PyTorch CPU"],
        ["Memory (RAM)", "8 GB DDR4", "16 GB DDR4/DDR5", "Feature tensors & Plotly rendering"],
        ["Storage", "2 GB free disk space", "10 GB free SSD space", "Python env, SQLite DB & API cache"],
        ["GPU (Optional)", "Integrated graphics", "NVIDIA CUDA-enabled GPU", "Accelerates Deep preset DL epochs"],
        ["Internet", "Stable broadband (5 Mbps+)", "High-speed broadband (25 Mbps+)", "Live YFinance API & batch quotes"],
        ["Display", "1280 × 720 (HD)", "1920 × 1080 (Full HD)", "Optimal 8-page dashboard layout"],
    ], [1.2 * inch, 1.7 * inch, 1.9 * inch, CONTENT_W - 4.8 * inch], font_size=7.8))
    S.append(Paragraph("Table 7: Hardware requirements for development, execution, and demonstration.", st["Caption"]))

    ch(S, "17. Software Requirements", st, pb=False)
    S.append(tbl([
        ["Layer", "Technology / Package", "Verified Version", "Purpose"],
        ["OS", "Windows 11 (compatible Linux/macOS)", "Windows 11", "Development & execution host"],
        ["Language", "Python", "3.14.6", "Core backend & AI pipeline"],
        ["Dataframes", "Pandas / NumPy", "3.0.3 / 2.4.6", "Time-series & numeric math"],
        ["Market API", "yfinance", "1.9.0", "Live OHLCV, search & fundamentals"],
        ["Statistical", "Statsmodels (ARIMA)", "0.14.6", "AIC order selection & Kalman filter"],
        ["ML Suite", "Scikit-learn / LightGBM / XGBoost*", "1.9.0 / 4.7.0 / opt.", "Ridge, RF, SVR, LGBM, XGBoost*"],
        ["Deep Learning", "PyTorch (runtime) / TF-Keras (ref.)", "2.16.0", "LSTM, GRU, BiLSTM, CNN-LSTM, Transf."],
        ["Visualization", "Plotly / Matplotlib", "6.7.0 / 3.11.0", "Interactive web & report charts"],
        ["Web App", "Streamlit", "1.58.0", "8-page dark-theme dashboard UI"],
        ["Database", "SQLite3", "Python stdlib", "Prediction history & watchlist"],
        ["Notebook", "JupyterLab / IPython", "4.5.9 / 9.15.0", "`StockAI_Demo.ipynb` + IFrame"],
        ["Docs / Deck", "ReportLab / python-pptx", "5.2.0 / 1.0.2", "Automated PDF & PPTX generation"],
    ], [1.05 * inch, 2.05 * inch, 1.15 * inch, CONTENT_W - 4.25 * inch], font_size=7.5))
    S.append(Paragraph("Table 8: Verified software stack. Note: PyTorch 2.16.0 is used as the implemented DL runtime because TensorFlow/Keras lacks prebuilt Windows wheels for Python 3.14. *XGBoost is integrated via optional detection (`pip install xgboost`).", st["Caption"]))

    # ── CH 18: SYSTEM ARCHITECTURE ──
    ch(S, "18. System Architecture", st)
    S.append(Paragraph(
        "The platform adopts a <b>five-tier modular layered architecture</b> ensuring clean separation of concerns. "
        "Decoupling presentation from ingestion, feature engineering, modeling, and persistence allows seamless reuse "
        "across the Streamlit web application, the Jupyter Notebook, and automated command-line smoke tests.", st["Body"]))
    fig(S, "fig_system_architecture.png", 6.8,
        "Figure 2: Five-tier modular system architecture connecting Presentation, Ingestion, Processing, AI Engine, and Storage/Audit tiers.", st)
    S.append(Paragraph("<b>Explanation:</b> Tier 1 renders eight responsive Streamlit pages. Tier 2 identifies stocks "
                       "via fuzzy catalog + live Yahoo Search and downloads OHLCV with TTL caching. Tier 3 cleans data, "
                       "computes technical indicators, and builds leak-free chronological splits. Tier 4 executes ARIMA, "
                       "five ML regressors, and five PyTorch DL architectures, combining them via two ensemble strategies. "
                       "Tier 5 computes unseen-test evaluation metrics, generates deterministic AI Analyst briefs, and "
                       "persists forecasts in SQLite for future actual-price auditing.", st["Body"]))

    # ── CH 19: DFD (2 pages) ──
    ch(S, "19. Data Flow Diagram (DFD)", st)
    fig(S, "fig_dfd_level0.png", 6.4,
        "Figure 3: Level-0 Data Flow Diagram (Context Diagram) showing external entity interactions.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 3 views the application as a unified process (0.0) communicating "
                       "with three external entities: the User/Investor (inputs ticker, exchange, and model preferences; "
                       "receives charts, forecasts, and metrics), the Yahoo Finance API (serves historical OHLCV and "
                       "fundamentals), and SQLite (stores prediction logs and watchlists).", st["Body"]))
    S.append(PageBreak())
    fig(S, "fig_dfd_level1.png", 6.8,
        "Figure 4: Level-1 Data Flow Diagram decomposing Process 0.0 into 8 functional modules and 2 data stores.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 4 maps directly onto the eight Python modules inside `src/`, "
                       "illustrating sequential flow from Stock Identification (1.0) through Technical Analysis (4.0), "
                       "parallel ML/DL training (5.0), ensemble synthesis (6.0), statistical evaluation (7.0), and "
                       "UI/AI Analyst presentation (8.0).", st["Body"]))
    S.append(tbl([
        ["Data Flow / Store", "Structure / Attributes", "Format"],
        ["Stock Query", "Company name or ticker, selected exchange, historical period", "UTF-8 String"],
        ["OHLCV Series", "Date index, Open, High, Low, Close, Adj Close, Volume", "Pandas DataFrame"],
        ["Feature Tensor", "41 causal standardized features (2D ML / 3D DL sequence)", "Float32 NumPy Array"],
        ["Forecast Payload", "1D/5D/10D/30D prices, returns %, 90% CI bounds, weights", "Python Dictionary"],
        ["D1: predictions", "id, run_id, dates, symbol, model, pred, actual, errors, status", "SQLite Table"],
        ["D2: watchlist/cache", "yf_symbol, name, exchange, sector, notes, TTL cache", "SQLite / Memory"],
    ], [1.45 * inch, 3.75 * inch, CONTENT_W - 5.2 * inch], font_size=7.9))
    S.append(Paragraph("Table 9: Data dictionary summarizing key DFD flows and persistent stores.", st["Caption"]))

    # ── CH 20: USE CASE ──
    ch(S, "20. Use Case Diagram", st)
    fig(S, "fig_use_case.png", 6.3,
        "Figure 5: UML Use Case Diagram illustrating system actors and functional interactions.", st)
    S.append(Paragraph("<b>Explanation:</b> Three actors interact with the system boundary: the primary <i>Investor / "
                       "End User</i>, the external <i>Yahoo Finance API</i> data provider, and the <i>Researcher / "
                       "Evaluator</i> reviewing statistical benchmarks and historical verification audits.", st["Body"]))
    S.append(tbl([
        ["Use Case", "Primary Actor", "Precondition", "Postcondition"],
        ["Search Stock & Exchange", "Investor", "Dashboard open", "Standardized `yf_symbol` resolved"],
        ["Retrieve OHLCV Data", "Investor / API", "Valid symbol & network", "Cleaned DataFrame loaded in session"],
        ["Technical Analysis", "Investor", "Data loaded", "Candlestick, RSI, MACD & scorecard shown"],
        ["Run AI Forecasts", "Investor / Researcher", "≥60 clean trading days", "10+ models + 2 ensembles evaluated"],
        ["Verify Predictions", "Researcher / API", "Target date ≤ today", "Actual price, MAE, MAPE & DA logged"],
    ], [1.65 * inch, 1.25 * inch, 1.55 * inch, CONTENT_W - 4.45 * inch], font_size=7.8))
    S.append(Paragraph("Table 10: High-level UML use case specifications.", st["Caption"]))

    # ── CH 21: FLOWCHART ──
    ch(S, "21. Flowchart", st)
    fig(S, "fig_flowchart.png", 5.5,
        "Figure 6: End-to-end execution flowchart depicting API validation, modeling, evaluation, and SQLite audit branching.", st)
    S.append(Paragraph("<b>Explanation:</b> The execution pipeline validates retrieved market data before any computation "
                       "begins (routing invalid tickers cleanly back to input retry). Valid records undergo cleaning, "
                       "41-feature causal engineering, chronological splitting, multi-family training, ensemble synthesis, "
                       "evaluation against the Naive baseline, AI Analyst report generation, and optional SQLite persistence.", st["Body"]))

    # ── CH 22: METHODOLOGY (2 pages) ──
    ch(S, "22. Methodology", st)
    S.append(Paragraph("22.1 Leak-Free Time-Series Validation Protocol", st["SubHeading"]))
    S.append(Paragraph(
        "Standard k-fold or random splitting violates temporal causality in equity forecasting. Following best practices "
        "in financial machine learning, this project enforces a strict <b>chronological 70% / 15% / 15% split</b>, "
        "computes all technical indicators strictly causally, fits `RobustScaler` exclusively on training rows, winsorizes "
        "extreme training returns only (1%/99% percentiles), and models <b>stationary forward percentage returns</b>:", st["Body"]))
    S.append(Paragraph("r<sub>t,h</sub> = (C<sub>t+h</sub> − C<sub>t</sub>) / C<sub>t</sub> &nbsp;&nbsp;&nbsp;&nbsp;⇒&nbsp;&nbsp;&nbsp;&nbsp; Ĉ<sub>t+h</sub> = C<sub>t</sub> × (1 + r̂<sub>t,h</sub>)", st["FormulaBox"]))
    fig(S, "fig_methodology_pipeline.png", 6.6,
        "Figure 7: Chronological Train / Validation / Test split eliminating look-ahead bias.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 7 shows that the final 15% test slice remains completely unseen "
                       "during scaling, hyperparameter selection, early stopping, and ensemble weight estimation.", st["Body"]))
    S.append(PageBreak())
    S.append(Paragraph("22.2 Semester Work Plan &amp; Group Roles (R25 MDS-308 Compliance)", st["SubHeading"]))
    fig(S, "fig_work_plan_gantt.png", 6.5,
        "Figure 8: 12-week project Gantt chart covering Week-2 Design Seminar, Week-8 Progress Seminar, and Week-12 Viva.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 8 aligns project execution directly with the official A.V. College "
                       "R25 MDS-308 Mini Project seminar schedule, ensuring balanced pacing across data engineering, "
                       "modeling, dashboard construction, documentation, and viva preparation.", st["Body"]))
    S.append(tbl([
        ["Group Member", "Primary Ownership", "Key Technical Deliverables", "Progress"],
        ["[Student Name 1]", "Data Ingestion & EDA", "YFinance collector, exchange catalog, cleaning, EDA plots", "100% Complete"],
        ["[Student Name 2]", "Statistical & ML Suite", "ARIMA (AIC), Ridge, RF, LightGBM, SVR, XGBoost hook", "95% Complete*"],
        ["[Student Name 3]", "Deep Learning & Ensembles", "LSTM, GRU, BiLSTM, CNN-LSTM, Transformer, Ensembles", "100% Complete"],
        ["[Student Name 4]", "UI, DB & Report/PPT", "8-page Streamlit app, SQLite verification, PDF & PPTX", "100% Complete"],
    ], [1.25 * inch, 1.65 * inch, 2.75 * inch, CONTENT_W - 5.65 * inch], font_size=7.8))
    S.append(Paragraph("Table 11: Individual roles, responsibilities, and progress status (*XGBoost wheel install pending).", st["Caption"]))

    # ── CH 23: DATA COLLECTION (2 pages) ──
    ch(S, "23. Data Collection", st)
    S.append(Paragraph(
        "Historical equity data is retrieved live from <b>Yahoo Finance</b> via `yfinance 1.9.0`. Yahoo Finance "
        "aggregates split- and dividend-adjusted daily OHLCV feeds from exchanges worldwide. Table 12 summarizes the "
        "ten supported exchange suffix mappings built into `src/config.py`.", st["Body"]))
    S.append(tbl([
        ["Exchange", "Yahoo Suffix", "Currency", "Region", "Example Tickers"],
        ["NASDAQ", "(none)", "USD ($)", "USA", "NVDA, AAPL, MSFT, AMZN, TSLA"],
        ["NYSE", "(none)", "USD ($)", "USA", "JPM, BRK-B, V, WMT, LLY"],
        ["NSE", ".NS", "INR (₹)", "India", "RELIANCE.NS, TCS.NS, INFY.NS"],
        ["BSE", ".BO", "INR (₹)", "India", "RELIANCE.BO, TCS.BO, INFY.BO"],
        ["LSE / XETRA", ".L / .DE", "GBP / EUR", "Europe", "AZN.L, SAP.DE"],
        ["TSE / HKEX", ".T / .HK", "JPY / HKD", "Asia", "7203.T (Toyota), 9988.HK (Alibaba)"],
        ["TSX / ASX", ".TO / .AX", "CAD / AUD", "Global", "SHOP.TO (Shopify)"],
    ], [1.1 * inch, 0.95 * inch, 0.9 * inch, 0.75 * inch, CONTENT_W - 3.7 * inch], font_size=7.8))
    S.append(Paragraph("Table 12: Supported Indian and international stock exchanges and Yahoo Finance ticker conventions.", st["Caption"]))
    S.append(Paragraph("<b>Live Sample Data (NVDA — Retrieved 2026-12-29):</b>", st["SubHeading"]))
    srows = [["Date", "Open ($)", "High ($)", "Low ($)", "Close ($)", "Adj Close ($)", "Volume"]]
    for r in NVDA["sample_rows"]:
        srows.append([r["Date"], f"{r['Open']:.2f}", f"{r['High']:.2f}", f"{r['Low']:.2f}",
                      f"{r['Close']:.2f}", f"{r['Adj Close']:.2f}", f"{int(r['Volume']):,}"])
    S.append(tbl(srows, [1.02 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch, 0.95 * inch, CONTENT_W - 5.37 * inch], font_size=7.8))
    S.append(Paragraph(f"Table 13: Actual live OHLCV sample retrieved for NVDA ({NVDA['date_range']}, {NVDA['clean_report']['clean_rows']} sessions). "
                       f"Indian exchange feed verified simultaneously on RELIANCE.NS ({REL['clean_rows']} sessions, latest ₹{REL['last_close']:,.2f}).", st["Caption"]))
    S.append(Preformatted(
        "# src/data_collector.py — Resilient MultiIndex-safe yfinance fetcher\n"
        "def fetch_historical_data(yf_symbol: str, period: str = '5y', interval: str = '1d') -> pd.DataFrame:\n"
        "    ticker = yf.Ticker(yf_symbol)\n"
        "    df = ticker.history(period=period, interval=interval, auto_adjust=False)\n"
        "    if df is None or df.empty:\n"
        "        df = yf.download(yf_symbol, period=period, interval=interval, progress=False, auto_adjust=False)\n"
        "    return _flatten_ohlcv_columns(df)  # Standardizes Open, High, Low, Close, Adj Close, Volume",
        st["CodeBlock"]))

    # ── CH 24: DATA PREPROCESSING ──
    ch(S, "24. Data Preprocessing", st)
    S.append(Paragraph(
        "Financial API payloads require defensive preprocessing before model ingestion. Every stage in "
        "`src/preprocessing.py` preserves strict temporal ordering and tracks an explicit audit report:", st["Body"]))
    bullets(S, [
        "<b>Timezone Normalization:</b> Strips exchange-specific timezone tags and converts indices to naive `datetime64`.",
        "<b>Deduplication &amp; Sorting:</b> Removes duplicate session rows, retaining the latest settled print.",
        "<b>Numeric Coercion &amp; Missing Values:</b> Coerces strings safely to numeric floats and applies forward-fill/back-fill.",
        "<b>Sanity Validation:</b> Filters out corrupted rows with non-positive prices (`≤ 0`) and clips negative volume.",
        "<b>Robust Scaling (Zero Leakage):</b> Uses median/IQR-based `RobustScaler` fit <i>strictly on the training slice</i>: `x' = (x − median) / IQR`, clipped to `[−8, +8]` to dampen flash-crash spikes.",
        "<b>Training Target Winsorization:</b> Clips extreme training-set returns at 1%/99% percentiles without modifying actual validation or test evaluation prices.",
    ], st)
    cr = NVDA["clean_report"]
    S.append(tbl([
        ["Quality Audit Metric", "NVDA 3Y Count", "Preprocessing Logic"],
        ["Raw Retrieved Rows", str(cr["raw_rows"]), "Yahoo Finance API daily feed"],
        ["Duplicates Removed", str(cr["duplicates_removed"]), "`~out.index.duplicated(keep='last')`"],
        ["Missing Entries Filled", str(cr["missing_filled"]), "`ffill().bfill()` imputation"],
        ["Invalid Rows Dropped", str(cr["invalid_rows_dropped"]), "Removed non-positive OHLC records"],
        ["Clean Usable Rows", str(cr["clean_rows"]), "Forwarded to causal feature builder"],
    ], [1.85 * inch, 1.3 * inch, CONTENT_W - 3.15 * inch], font_size=8.0))
    S.append(Paragraph("Table 14: Automated cleaning audit report produced during live NVDA 3-year ingestion.", st["Caption"]))
    S.append(Preformatted(
        "# src/preprocessing.py — Zero-leakage scaler fitting strictly on training rows\n"
        "scaler = RobustScaler()\n"
        "scaler.fit(X_raw[:train_end])                                  # NEVER sees val or test\n"
        "X_all_scaled = np.clip(scaler.transform(X_raw), -8.0, 8.0).astype(np.float32)",
        st["CodeBlock"]))

    # ── CH 25: EDA (2 pages) ──
    ch(S, "25. Exploratory Data Analysis", st)
    S.append(Paragraph(
        "Exploratory Data Analysis investigates trend cycles, overbought/oversold momentum states, volatility clustering, "
        "fat-tailed return behavior, and cross-indicator correlation across real US and Indian equities.", st["Body"]))
    fig(S, "fig_eda_nvda_indicators.png", 6.5,
        "Figure 9: NVDA historical closing price, SMA 20/50/200, Bollinger Bands (20,2), RSI (14), and MACD (12,26,9) across the latest 252 trading sessions.", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 9 visually confirms how SMA crossovers reflect medium-term trend "
                       "reversals while RSI flags extreme momentum shifts and Bollinger Bands adapt dynamically to "
                       "expanding volatility during the late-2026 sell-off.", st["Body"]))
    S.append(PageBreak())
    fig(S, "fig_eda_returns_dist.png", 6.6,
        "Figure 10: Daily return distributions and rolling 20-day annualized volatility comparing NVDA (NASDAQ) vs RELIANCE.NS (NSE).", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 10 validates stylized financial facts: leptokurtic fat-tailed "
                       "returns and volatility clustering. NVDA exhibits markedly wider daily dispersion and higher "
                       "volatility regimes than Indian large-cap conglomerate RELIANCE.NS, confirming that fixed "
                       "error bands would misrepresent risk across different equities.", st["Body"]))
    fig(S, "fig_eda_corr_heatmap.png", 5.0,
        "Figure 11: Technical indicator Pearson correlation heatmap for NVDA (3-year history).", st)
    S.append(Paragraph("<b>Explanation:</b> High collinearity among momentum indicators (RSI, BB %B, MACD) directly "
                       "motivates L2 Ridge regularization and column subsampling in boosting models.", st["Body"]))

    # ── CH 26: FEATURE ENGINEERING ──
    ch(S, "26. Feature Engineering", st)
    S.append(Paragraph(
        "All 41 features are strictly causal (computed solely from observations at or prior to day <i>t</i>) and "
        "dimensionless/stationary to generalize across equities priced from ₹100 to $1,000+.", st["Body"]))
    S.append(tbl([
        ["Group", "Count", "Exact Feature Columns", "Financial Intuition"],
        ["Lagged Returns", "7", "ret_1d/2d/3d/5d/10d/20d, log_ret_1d", "Short- to medium-term momentum"],
        ["Rolling Return Stats", "6", "ret_mean_5/10/20, ret_std_5/10/20", "Local drift & realized volatility"],
        ["Candle Geometry", "3", "hl_spread, oc_spread, close_pos_in_day", "Intraday pressure & exhaustion"],
        ["MA Distance Ratios", "6", "dist_SMA_10/20/50/100, dist_EMA_12/26", "Mean reversion vs trend breakout"],
        ["Oscillators & Vol", "10", "RSI_14, macd/sig/hist_norm, BB_Width, BB_PctB, ATR_Pct, Stoch_K/D, ADX_14", "Regime, strength & extremes"],
        ["Volume & Position", "5", "vol_pct_change, log_vol_ratio, pos_52w, dist_high_20, dist_low_20", "Institutional participation & levels"],
        ["Cyclical Calendar", "4", "dow_sin/cos, month_sin/cos", "Day-of-week & seasonal cycles"],
    ], [1.25 * inch, 0.45 * inch, 2.55 * inch, CONTENT_W - 4.25 * inch], font_size=7.4))
    S.append(Paragraph("Table 15: Complete specification of the 41 stationary causal features engineered per session.", st["Caption"]))
    S.append(Paragraph("RSI(14) = 100 − 100 / (1 + AvgGain/AvgLoss)  |  MACD = EMA₁₂ − EMA₂₆  |  Signal = EMA₉(MACD)", st["FormulaBox"]))
    S.append(Paragraph("BB Upper/Lower = SMA₂₀ ± 2·σ₂₀  |  BB %B = (Close − Lower)/(Upper − Lower)  |  ATR% = 100·ATR₁₄/Close", st["FormulaBox"]))
    S.append(Paragraph("<b>Why Stationary Returns Matter:</b> Decision trees partition feature space into axis-aligned "
                       "leaves and cannot extrapolate beyond training target bounds. When a growth stock hits an "
                       "all-time high, raw-price trees flatline below reality. Predicting <i>forward percentage return</i> "
                       "eliminates this ceiling completely.", st["Body"]))

    # ── CH 27: MACHINE LEARNING ALGORITHMS (2 pages) ──
    ch(S, "27. Machine Learning Algorithms", st)
    S.append(Paragraph(
        "Six non-deep-learning algorithms provide linear, econometric, bagging, boosting, and kernel perspectives on "
        "return forecasting. Table 16 summarizes their exact implemented configurations.", st["Body"]))
    S.append(tbl([
        ["Model", "Family", "Key Hyperparameters", "Strength"],
        ["ARIMA", "Statistical", "Order ∈ {(1,1,0),(0,1,1),(1,1,1),(2,1,1),(5,1,0)} via AIC", "Linear autocorrelation baseline"],
        ["Linear (Ridge)", "Linear ML", "Ridge(alpha=10.0)", "Low variance, collinearity-safe"],
        ["Random Forest", "Bagging", "n_est=180, max_depth=8, min_leaf=5, sqrt", "Non-linear interaction capture"],
        ["XGBoost*", "Boosting", "n_est=220, depth=4, lr=0.04, L1=0.5, L2=2.0", "Regularized gradient boosting"],
        ["LightGBM", "Boosting", "n_est=220, leaves=20, depth=5, lr=0.04", "Fast leaf-wise tabular learner"],
        ["SVR (RBF)", "Kernel ML", "kernel='rbf', C=0.2, epsilon=0.015", "Margin-based outlier resilience"],
    ], [1.2 * inch, 0.9 * inch, 2.7 * inch, CONTENT_W - 4.8 * inch], font_size=7.6))
    S.append(Paragraph("Table 16: Statistical and Machine Learning model configurations (*XGBoost optional runtime module).", st["Caption"]))
    S.append(Paragraph("27.1 Statistical Formulation — ARIMA(p, d, q)", st["SubHeading"]))
    S.append(Paragraph("Δ<sup>d</sup> y<sub>t</sub> = c + φ₁Δ<sup>d</sup>y<sub>t−1</sub> + … + φ<sub>p</sub>Δ<sup>d</sup>y<sub>t−p</sub> + θ₁ε<sub>t−1</sub> + … + θ<sub>q</sub>ε<sub>t−q</sub> + ε<sub>t</sub>", st["FormulaBox"]))
    S.append(Paragraph("Order selection minimizes the Akaike Information Criterion `AIC = 2k − 2ln(L)` strictly on the "
                       "training log-price series. Out-of-sample multi-horizon validation uses Kalman filter state "
                       "appending (`.append(obs, refit=False)`) so zero future information leaks backward.", st["Body"]))
    S.append(Paragraph("27.2 Tree Ensembles &amp; Kernel Regression", st["SubHeading"]))
    S.append(Paragraph(
        "<b>Random Forest</b> averages <i>B = 180</i> decorrelated trees trained on bootstrap samples, slashing variance "
        "on noisy daily returns. <b>XGBoost</b> and <b>LightGBM</b> add trees sequentially minimizing a second-order "
        "regularized objective `Σ L(y_i, ŷ_i) + Σ Ω(f_k)`, where `Ω(f) = γT + ½λ‖w‖²` penalizes complexity. "
        "<b>SVR</b> solves an ε-insensitive tube objective ignoring tiny noise deviations below `ε = 0.015`.", st["Body"]))
    S.append(Preformatted(
        "# src/models/ml_models.py — Direct multi-horizon return regression\n"
        "for h in [1, 5, 10, 30]:\n"
        "    est = _build_estimator(model_name, random_state=42 + h)\n"
        "    est.fit(X_train, y_train_winsorized)\n"
        "    test_preds[h] = base_test * (1.0 + np.clip(est.predict(X_test), -0.60, 1.00))",
        st["CodeBlock"]))

    # ── CH 28: DEEP LEARNING ALGORITHMS (2 pages) ──
    ch(S, "28. Deep Learning Algorithms", st)
    S.append(Paragraph(
        "Five sequence-learning neural architectures are implemented in <b>PyTorch 2.16.0</b>. Rather than chaining "
        "recursive 1-step forecasts (which compound errors exponentially over 30 days), every architecture uses a "
        "<b>shared multi-output linear/GELU head</b> directly predicting the 4-element forward return vector "
        "`[r_1d, r_5d, r_10d, r_30d]` from an input tensor of shape `(batch, lookback, 41)`.", st["Body"]))
    fig(S, "fig_dl_architectures.png", 6.7,
        "Figure 12: Internal architectures of LSTM, GRU, and Transformer Encoder networks implemented in PyTorch.", st)
    S.append(Paragraph("<b>Explanation:</b> Recurrent cells maintain temporal memory sequentially via gating, while "
                       "the Transformer uses multi-head self-attention to directly attend to any historical session "
                       "inside the lookback window in parallel.", st["Body"]))
    S.append(Paragraph("28.1 Mathematical Gate Equations", st["SubHeading"]))
    S.append(Paragraph("LSTM:  f<sub>t</sub> = σ(W<sub>f</sub>[h<sub>t−1</sub>, x<sub>t</sub>]+b<sub>f</sub>)  |  i<sub>t</sub> = σ(W<sub>i</sub>[h<sub>t−1</sub>, x<sub>t</sub>]+b<sub>i</sub>)  |  c<sub>t</sub> = f<sub>t</sub>⊙c<sub>t−1</sub> + i<sub>t</sub>⊙tanh(W<sub>c</sub>[h<sub>t−1</sub>, x<sub>t</sub>]+b<sub>c</sub>)", st["FormulaBox"]))
    S.append(Paragraph("GRU:   z<sub>t</sub> = σ(W<sub>z</sub>[h<sub>t−1</sub>, x<sub>t</sub>])  |  r<sub>t</sub> = σ(W<sub>r</sub>[h<sub>t−1</sub>, x<sub>t</sub>])  |  h<sub>t</sub> = (1−z<sub>t</sub>)⊙h<sub>t−1</sub> + z<sub>t</sub>⊙tanh(W[r<sub>t</sub>⊙h<sub>t−1</sub>, x<sub>t</sub>])", st["FormulaBox"]))
    S.append(Paragraph("Transformer:  Attention(Q, K, V) = softmax(Q Kᵀ / √d<sub>k</sub>) V   (4 parallel heads, LayerNorm first)", st["FormulaBox"]))
    bullets(S, [
        "<b>BiLSTM + Temporal Attention:</b> Reads sequences forward and backward, applying learned softmax attention weights over all timesteps instead of relying only on the final hidden state.",
        "<b>Hybrid CNN-LSTM:</b> Dual 1D convolutions (kernel size 3, BatchNorm, GELU) extract local 3-day candlestick motifs before feeding compressed representations into an LSTM layer.",
    ], st)
    S.append(Preformatted(
        "# src/models/dl_models.py — Transformer Encoder multi-horizon forward pass\n"
        "def forward(self, x: torch.Tensor) -> torch.Tensor:\n"
        "    h = self.pos_enc(self.input_proj(x))              # (B, L, d_model)\n"
        "    h = self.encoder(h)                               # 2x Pre-LN TransformerEncoderLayer\n"
        "    pooled = 0.5 * h[:, -1, :] + 0.5 * h.mean(dim=1)  # Hybrid last + mean pooling\n"
        "    return self.head(self.norm(pooled))               # Predicts [r_1d, r_5d, r_10d, r_30d]",
        st["CodeBlock"]))

    # ── CH 29: MODEL TRAINING & ENSEMBLE ──
    ch(S, "29. Model Training & Ensemble Strategy", st)
    S.append(Paragraph(
        "Deep learning optimization uses <b>AdamW</b> (`lr=1e-3`, `weight_decay=1e-4`), <b>Cosine Annealing LR</b>, "
        "gradient-norm clipping (`1.0`), <b>Huber Loss (`SmoothL1Loss`, β=0.05)</b> for robustness to sudden earnings "
        "shocks, and patience-based early stopping restoring the lowest validation-loss weights.", st["Body"]))
    S.append(tbl([
        ["Preset", "Epochs", "Lookback (L)", "Hidden Size", "Batch Size", "Est. CPU Time (10 Models)"],
        ["Fast", "15", "30 days", "48", "32", "~35–45 s"],
        ["Balanced", "25", "40 days", "64", "32", "~60–80 s"],
        ["Deep", "45", "60 days", "96", "32", "~120–160 s"],
    ], [0.9 * inch, 0.7 * inch, 1.15 * inch, 0.95 * inch, 0.85 * inch, CONTENT_W - 4.55 * inch], font_size=7.9))
    S.append(Paragraph("Table 17: Dashboard deep learning training depth presets.", st["Caption"]))
    fig(S, "fig_dl_loss_real.png", 6.1,
        "Figure 13: Real validation Huber loss convergence curves across all 5 PyTorch DL architectures (RELIANCE.NS).", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 13 confirms smooth, non-divergent convergence without exploding "
                       "gradients thanks to Huber loss, gradient clipping, LayerNorm, and early stopping.", st["Body"]))
    S.append(Paragraph(
        "<b>Dual Zero-Leakage Ensembles:</b> (1) <i>Inverse-RMSE Weighted Average</i> assigns "
        "`w_i = (1 / RMSE_val,i)² / Σ(1 / RMSE_val,j)²`; (2) <i>Positive Ridge Meta-Model</i> learns convex weights "
        "on validation-split predicted returns (`alpha=5.0, positive=True`). Empirical 90% uncertainty intervals combine "
        "test-residual standard deviation and inter-model spread: `ŷ ± 1.645 · √(σ_resid² + (0.5 · σ_spread)²)`.", st["Body"]))

    # ── CH 30: MODEL EVALUATION ──
    ch(S, "30. Model Evaluation", st)
    S.append(Paragraph(
        "Every model is scored strictly on the unseen chronological test window on real currency price scale and "
        "compared against a <b>Naive Random Walk Baseline</b> (`Ĉ_{t+h} = C_t`). Table 18 presents all six metrics.", st["Body"]))
    S.append(tbl([
        ["Metric", "Formula", "Interpretation / Target"],
        ["MAE", "(1/n) Σ |y_i − ŷ_i|", "Lower is better; mean error in currency ($, ₹)"],
        ["RMSE", "√[ (1/n) Σ (y_i − ŷ_i)² ]", "Lower is better; penalizes large misses severely"],
        ["MAPE (%)", "(100/n) Σ |y_i − ŷ_i| / |y_i|", "Lower is better; cross-stock relative % error"],
        ["Dir. Acc. (%)", "(100/n) Σ 1[sign(ŷ_i−C_t)==sign(y_i−C_t)]", "Higher is better (>50% beats coin flip)"],
        ["R² Score", "1 − Σ(y_i−ŷ_i)² / Σ(y_i−ȳ)²", "Closer to 1.0 = stronger variance fit"],
        ["Mean Bias", "(1/n) Σ (ŷ_i − y_i)", "Near 0; flags systematic drift bias"],
    ], [1.15 * inch, 2.75 * inch, CONTENT_W - 3.9 * inch], font_size=7.9))
    S.append(Paragraph("Table 18: Mathematical definitions of forecasting evaluation metrics implemented in `src/evaluation.py`.", st["Caption"]))

    # ── CH 31: SYSTEM IMPLEMENTATION (2 pages) ──
    ch(S, "31. System Implementation", st)
    S.append(Paragraph(
        "The project resides in `universal-stock-ai/` with decoupled modules under `src/` and eight dashboard pages "
        "under `src/ui/`. Table 19 documents the complete module organization.", st["Body"]))
    S.append(tbl([
        ["File / Path", "Responsibility & Key Functions"],
        ["app.py", "Streamlit entrypoint, CSS theme, sidebar router & active stock card"],
        ["src/config.py", "50+ NSE/BSE/Global catalog, exchange suffixes, horizons, palettes"],
        ["src/stock_identifier.py", "Fuzzy matcher + live `yf.Search` lookup + currency formatting"],
        ["src/data_collector.py", "OHLCV fetch, MultiIndex flattener, fundamentals & batch quotes"],
        ["src/preprocessing.py", "Cleaning, 41 causal features, RobustScaler, ML/DL splits"],
        ["src/technical_analysis.py", "SMA/EMA/RSI/MACD/BB/ATR/Stoch/ADX/OBV + scorecard"],
        ["src/models/statistical_models.py", "ARIMA AIC order search + Kalman state appending"],
        ["src/models/ml_models.py", "Ridge, RF, XGBoost (optional), LightGBM & SVR regressors"],
        ["src/models/dl_models.py", "PyTorch LSTM, GRU, BiLSTM, CNN-LSTM & Transformer"],
        ["src/models/ensemble.py", "Inverse-RMSE Weighted & Ridge Meta-Model + 90% CI"],
        ["src/evaluation.py", "MAE, RMSE, MAPE, DA, R², Bias & Naive Random Walk"],
        ["src/ai_analyst.py", "Deterministic natural-language analyst report generator"],
        ["src/database.py & verification.py", "SQLite3 CRUD + live actual-price verification engine"],
        ["src/pipeline.py & charts.py", "End-to-end orchestrator + 10 interactive Plotly builders"],
        ["StockAI_Demo.ipynb / run.bat", "10-cell Jupyter Notebook (with IFrame) & Windows launcher"],
    ], [2.2 * inch, CONTENT_W - 2.2 * inch], font_size=7.4))
    S.append(Paragraph("Table 19: Complete codebase architecture and file responsibility mapping.", st["Caption"]))
    S.append(PageBreak())
    fig(S, "fig_er_schema.png", 6.6,
        "Figure 14: SQLite database Entity-Relationship (ER) schema (`data/stock_ai.db`).", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 14 illustrates the four relational tables backing persistence. "
                       "`predictions` links many-to-one with `analysis_runs` via `run_id` and tracks both pending "
                       "target dates and verified actual closing prices/errors. `watchlist` is auto-seeded with "
                       "NVDA, AAPL, RELIANCE.NS, and TCS.NS on first startup.", st["Body"]))
    S.append(Preformatted(
        "# src/verification.py — Checking due predictions against realized Yahoo Finance closing prices\n"
        "on_or_after = closes[closes.index >= pd.Timestamp(item['target_date'])]\n"
        "actual_price = float(on_or_after.iloc[0])\n"
        "abs_error = abs(pred_price - actual_price)\n"
        "pct_error = (abs_error / max(abs(actual_price), 1e-6)) * 100.0\n"
        "dir_correct = int((actual_price >= base_close) == (pred_price >= base_close))",
        st["CodeBlock"]))

    # ── CH 32: USER INTERFACE DESIGN ──
    ch(S, "32. User Interface Design", st)
    fig(S, "fig_dashboard_overview.png", 6.7,
        "Figure 15: Illustrative dark-theme Streamlit dashboard interface overview (http://localhost:8501) showing live NVDA results.", st)
    S.append(Paragraph("<b>Explanation:</b> Designed with high-contrast dark cards (`#131926`), cyan/indigo accents, "
                       "and responsive Plotly graphics, the dashboard runs natively at `http://localhost:8501` and "
                       "embeds cleanly inside JupyterLab via `IFrame` with zero `X-Frame-Options` restrictions.", st["Body"]))
    S.append(tbl([
        ["Page Name", "Key Visualizations & Controls"],
        ["1. Home Dashboard", "NIFTY 50, SENSEX, S&P 500, NASDAQ 100 sparklines; quick launch; featured movers"],
        ["2. Stock Search", "Company/ticker fuzzy search, exchange filter, fundamentals, CSV export"],
        ["3. Stock Analysis", "Candlesticks, SMA/EMA/BB, volume, RSI/MACD, technical scorecard & returns"],
        ["4. AI Prediction", "Model toggles, depth preset, fan chart + 90% CI, AI Analyst brief, DB save"],
        ["5. Model Comparison", "ARIMA vs XGBoost, RF vs LSTM, GRU vs Transformer, weights & loss curves"],
        ["6. Performance Eval", "MAE/RMSE/MAPE/DA/R² leaderboard, Naive Baseline, error histograms"],
        ["7. Prediction History", "SQLite browser, one-click Verify vs Actual Prices, error timeline"],
        ["8. Watchlist", "Live batch quotes, 1D/1M moves, mini sparklines, personal notes"],
    ], [1.75 * inch, CONTENT_W - 1.75 * inch], font_size=7.7))
    S.append(Paragraph("Table 20: Overview of the eight interactive Streamlit dashboard pages.", st["Caption"]))

    # ── CH 33: RESULTS & DISCUSSION (3 pages: US + India + Placeholders) ──
    ch(S, "33. Results and Discussion", st)
    S.append(Paragraph("33.1 International Market Case Study — NVIDIA Corporation (NVDA, NASDAQ)", st["SubHeading"]))
    S.append(Paragraph(
        f"Live 3-year data ({NVDA['date_range']}, {NVDA['clean_report']['clean_rows']} sessions; Train={NVDA['split_sizes']['train']}, "
        f"Val={NVDA['split_sizes']['val']}, Test={NVDA['split_sizes']['test']} unseen samples, Lookback=30d, Fast Preset). "
        "Table 21 presents real measured 5-day out-of-sample test performance.", st["Body"]))
    r_nvda = [["Rank", "Model", "Family", "MAE ($)", "RMSE ($)", "MAPE (%)", "Dir. Acc.", "R²"]]
    for row in NVDA["eval_5d"]:
        r_nvda.append([str(row["Rank"]), row["Model"], row["Family"], f"{row['MAE']:.2f}", f"{row['RMSE']:.2f}",
                       f"{row['MAPE (%)']:.2f}%", f"{row['Dir. Acc. (%)']:.1f}%", f"{row['R²']:.3f}"])
    S.append(tbl(r_nvda, [0.45 * inch, 1.55 * inch, 1.05 * inch, 0.72 * inch, 0.75 * inch, 0.78 * inch, 0.8 * inch, CONTENT_W - 6.1 * inch], font_size=7.4, pad_v=3.8))
    S.append(Paragraph("Table 21: Measured 5-day unseen test metrics for NVDA (106 samples, Fast preset, 2026-12-29).", st["Caption"]))
    fig(S, "fig_model_metrics_chart.png", 6.6,
        "Figure 16: Out-of-sample 5-day RMSE and Directional Accuracy across evaluated models on NVDA.", st)
    S.append(Paragraph("<b>Explanation:</b> Transformer ranked #1 (RMSE $12.54, DA 55.7%), beating the Naive Random "
                       "Walk ($13.01). Weighted and Meta-Model ensembles both achieved above-random directional accuracy (50.9%).", st["Body"]))

    S.append(PageBreak())
    fig(S, "fig_forecast_fan.png", 6.5,
        "Figure 17: NVDA multi-horizon Ensemble forecast trajectory with empirical 90% uncertainty ribbon.", st)
    S.append(Paragraph(f"<b>AI Analyst Brief (NVDA Live Output):</b> {NVDA['analyst_summary']}", st["Body"]))
    S.append(Paragraph("33.2 Indian Market Case Study — Reliance Industries (RELIANCE.NS, NSE)", st["SubHeading"]))
    S.append(Paragraph(
        f"To validate cross-market portability on Indian equities, the identical pipeline ran on "
        f"<b>{REL['company_name']} ({REL['symbol']} · NSE)</b> ({REL['date_range']}, {REL['clean_rows']} sessions, "
        f"latest close ₹{REL['last_close']:,.2f}). Table 22 displays unseen 5-day test results in INR.", st["Body"]))
    r_rel = [["Rank", "Model", "Family", "MAE (₹)", "RMSE (₹)", "MAPE (%)", "Dir. Acc.", "R²"]]
    for row in REL["eval_5d"]:
        r_rel.append([str(row["Rank"]), row["Model"], row["Family"], f"{row['MAE']:.2f}", f"{row['RMSE']:.2f}",
                      f"{row['MAPE (%)']:.2f}%", f"{row['Dir. Acc. (%)']:.1f}%", f"{row['R²']:.3f}"])
    S.append(tbl(r_rel, [0.45 * inch, 1.55 * inch, 1.05 * inch, 0.72 * inch, 0.75 * inch, 0.78 * inch, 0.8 * inch, CONTENT_W - 6.1 * inch], font_size=7.4, pad_v=3.6))
    S.append(Paragraph("Table 22: Measured 5-day unseen test metrics for RELIANCE.NS (NSE, Fast preset).", st["Caption"]))

    S.append(PageBreak())
    fig(S, "fig_reliance_eda.png", 6.5,
        "Figure 18: Indian Market Case Study — RELIANCE.NS close price, SMA 20/50/200, Bollinger Bands & RSI (14).", st)
    fig(S, "fig_feature_and_weights.png", 6.6,
        "Figure 19: Top 12 Random Forest predictive features & Inverse-RMSE Ensemble weights (RELIANCE.NS, 5D).", st)
    S.append(Paragraph("<b>[PLACEHOLDER — Extended Tickers &amp; XGBoost Runs]</b> Populate Table 23 after installing "
                       "`xgboost` (`pip install xgboost`) and executing additional tickers on the live dashboard.", st["NoteBox"]))
    S.append(tbl([
        ["Stock Ticker", "Best Model (5D)", "RMSE", "MAPE (%)", "Dir. Acc. (%)", "XGBoost Run"],
        ["TCS.NS (NSE)", "[Pending]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["INFY.NS (NSE)", "[Pending]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["AAPL (NASDAQ)", "[Pending]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["TSLA (NASDAQ)", "[Pending]", "[—]", "[—]", "[—]", "[Pending install]"],
    ], [1.4 * inch, 1.3 * inch, 0.8 * inch, 0.9 * inch, 1.0 * inch, CONTENT_W - 5.4 * inch], header_bg=SLATE, font_size=7.8))
    S.append(Paragraph("Table 23: Placeholder matrix for additional requested tickers and optional XGBoost benchmarks.", st["Caption"]))

    # ── CH 34: ACTUAL VS PREDICTED (2 pages) ──
    ch(S, "34. Actual vs Predicted Price Comparison", st)
    fig(S, "fig_actual_vs_pred.png", 6.6,
        "Figure 20: Actual vs Predicted close prices on unseen NVDA test split (5-day horizon).", st)
    S.append(Paragraph("<b>Explanation:</b> Models track the steady rally cleanly through October 2026 before exhibiting "
                       "expected slight lag during November’s abrupt sell-off—a universal limitation of historical "
                       "price/volume forecasting during sudden exogenous events.", st["Body"]))
    fig(S, "fig_reliance_actual_vs_pred.png", 6.6,
        "Figure 21: Actual vs Predicted close prices on unseen RELIANCE.NS test split (NSE, 5-day horizon).", st)
    S.append(PageBreak())
    fig(S, "fig_residuals_real.png", 6.2,
        "Figure 22: Out-of-sample residual error distribution (Predicted − Actual) for RELIANCE.NS Ensemble (5D).", st)
    S.append(Paragraph("<b>Explanation:</b> Figure 22 inspects residual symmetry and bias. A distribution centered near "
                       "zero indicates unbiased estimation, while tail width guides the empirical 90% uncertainty band.", st["Body"]))
    S.append(Paragraph(
        "<b>Live Historical Verification Test Proof:</b> The SQLite verification engine (`src/verification.py`) was "
        "validated end-to-end against a past NVDA target date (`2026-12-02`). It automatically fetched the realized "
        "closing price (`$151.72`), computed absolute error (`$9.72`), percentage error (`6.41%`), confirmed correct "
        "direction (`1`), and transitioned the record from `PENDING` to `VERIFIED`.", st["Body"]))

    # ── CH 35, 36, 37 ──
    ch(S, "35. Advantages", st)
    bullets(S, [
        "<b>Zero Manual Data Uploads:</b> Automated live API retrieval supports NSE, BSE, NASDAQ, NYSE & 6 global exchanges.",
        "<b>Scientific Integrity:</b> Leak-free chronological 70/15/15 splits, training-only scalers, and Naive baseline comparison.",
        "<b>Cross-Family Diversity:</b> Evaluates Statistical, ML, Deep Learning, and two Ensemble paradigms side-by-side.",
        "<b>Uncertainty Quantification:</b> Empirical 90% confidence intervals quantify real forecast dispersion.",
        "<b>Real-World Audit Trail:</b> SQLite history tracks realized accuracy against actual market closing prices.",
        "<b>Dual Interface:</b> 8-page Streamlit web dashboard plus reproducible Jupyter Notebook (`StockAI_Demo.ipynb`).",
    ], st)

    ch(S, "36. Limitations", st, pb=False)
    bullets(S, [
        "Historical price/volume indicators cannot anticipate breaking earnings shocks, regulatory shifts, or geopolitical crises.",
        "Forecast error compounds at 30-day horizons, particularly for high-beta growth equities (e.g., NVDA 69.1% ann. vol).",
        "Yahoo Finance public endpoints are unofficial and may occasionally rate-limit or lag.",
        "Optional `xgboost` wheel download requires separate install (`pip install xgboost`); DL trains on CPU without CUDA GPU.",
    ], st)
    S.append(tbl([
        ["Risk", "Likelihood", "Impact", "Mitigation Built Into System"],
        ["API Downtime / Rate Limit", "Medium", "Medium", "TTL caching (10–60 min) + graceful retry alerts"],
        ["Overfitting Noisy Returns", "High", "High", "Huber loss, Ridge L2, dropout, early stopping"],
        ["False User Certainty", "High", "High", "90% CI bands + prominent educational disclaimer"],
        ["Optional Library Missing", "Low", "Low", "Runtime flag detection (`HAS_XGB`, `HAS_LGBM`)"],
    ], [1.75 * inch, 0.9 * inch, 0.75 * inch, CONTENT_W - 3.4 * inch], font_size=7.8))
    S.append(Paragraph("Table 24: Technical and analytical risk register with implemented mitigations.", st["Caption"]))

    ch(S, "37. Future Enhancements", st)
    bullets(S, [
        "<b>Financial News &amp; Sentiment (FinBERT):</b> Fuse headline/earnings-call sentiment scores with OHLCV tensors.",
        "<b>Macroeconomic Exogenous Inputs:</b> Add VIX, USD/INR rate, Treasury yields, and Brent crude oil.",
        "<b>Walk-Forward Expanding Window CV:</b> Evaluate stability across multi-year bull, bear, and sideways cycles.",
        "<b>Portfolio Optimization Suite:</b> Add Sharpe Ratio, Efficient Frontier, correlation risk, and Value-at-Risk (VaR).",
        "<b>Cloud Deployment &amp; Alerts:</b> Dockerize for cloud hosting with scheduled daily email/Telegram prediction digests.",
        "<b>TensorFlow/Keras Dual Backend:</b> Add optional TF backend once Python 3.14 Windows wheels stabilize.",
    ], st)

    # ── CH 38 & 39: CONCLUSION & REFERENCES ──
    ch(S, "38. Conclusion", st)
    S.append(Paragraph(
        "This project successfully delivered <b>STOCK MARKET ANALYSIS &amp; PREDICTION</b>—an automated, leak-free, "
        "multi-market Data Science platform integrating statistical (ARIMA), machine learning (Ridge, Random Forest, "
        "LightGBM, SVR, optional XGBoost), and deep learning (LSTM, GRU, BiLSTM, CNN-LSTM, Transformer) models across "
        "both Indian (NSE/BSE) and international stock exchanges.", st["Body"]))
    S.append(Paragraph(
        "Dual-market validation on <b>NVDA (NASDAQ)</b> and <b>RELIANCE.NS (NSE)</b> proved end-to-end portability, "
        "with Transformer beating the Naive Random Walk RMSE on unseen NVDA 5-day data ($12.54 vs $13.01, DA 55.7%). "
        "Paired with interactive Plotly visualizations, empirical 90% uncertainty ranges, a deterministic AI Financial "
        "Market Analyst, SQLite historical verification, an 8-page Streamlit web dashboard, and a companion Jupyter "
        "Notebook, the work provides a genuinely rigorous, reproducible academic mini project.", st["Body"]))

    ch(S, "39. References", st, pb=False)
    for r in [
        "[1] Box, G. E. P., & Jenkins, G. M. (1970). <i>Time Series Analysis: Forecasting and Control</i>. Holden-Day.",
        "[2] Fama, E. F. (1970). Efficient capital markets: A review of theory and empirical work. <i>Journal of Finance</i>, 25(2), 383–417.",
        "[3] Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. <i>J. Econometrics</i>, 31(3), 307–327.",
        "[4] Drucker, H., et al. (1996). Support vector regression machines. <i>NeurIPS</i>, 9.",
        "[5] Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. <i>Neural Computation</i>, 9(8), 1735–1780.",
        "[6] Breiman, L. (2001). Random forests. <i>Machine Learning</i>, 45(1), 5–32.",
        "[7] Graves, A., & Schmidhuber, J. (2005). Framewise phoneme classification with bidirectional LSTM. <i>Neural Networks</i>, 18(5–6).",
        "[8] Cho, K., et al. (2014). Learning phrase representations using RNN encoder–decoder. <i>EMNLP</i>, 1724–1734.",
        "[9] Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. <i>ACM SIGKDD</i>, 785–794.",
        "[10] Ke, G., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. <i>NeurIPS</i>, 30.",
        "[11] Vaswani, A., et al. (2017). Attention is all you need. <i>NeurIPS</i>, 30.",
        "[12] Selvin, S., et al. (2017). Stock price prediction using LSTM, RNN and CNN-sliding window model. <i>ICACCI</i>.",
        "[13] Fischer, T., & Krauss, C. (2018). Deep learning with LSTM networks for financial market predictions. <i>EJOR</i>, 270(2).",
        "[14] Gu, S., Kelly, B., & Xiu, D. (2020). Empirical asset pricing via machine learning. <i>Review of Financial Studies</i>, 33(5).",
        "[15] Zhou, H., et al. (2021). Informer: Beyond efficient transformer for long sequence forecasting. <i>AAAI</i>.",
        "[16] Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. <i>JMLR</i>, 12, 2825–2830.",
        "[17] Paszke, A., et al. (2019). PyTorch: An imperative style deep learning library. <i>NeurIPS</i>, 32.",
        "[18] yfinance: https://github.com/ranaroussi/yfinance  |  Streamlit: https://docs.streamlit.io  |  Plotly: https://plotly.com/python",
    ]:
        S.append(Paragraph(r, st["Ref"]))

    # ── APPENDIX A: TEST CASES ──
    ch(S, "Appendix A: Software Testing & Verification Matrix", st)
    S.append(tbl([
        ["TC ID", "Test Scenario", "Expected Outcome", "Status"],
        ["TC-01", "Syntax check (`compileall`)", "Zero syntax errors across all `.py` files", "PASS"],
        ["TC-02", "Identify `NVIDIA` & `Reliance`", "Resolves `NVDA` (NASDAQ) & `RELIANCE.NS` (NSE)", "PASS"],
        ["TC-03", "Fetch live 3Y OHLCV data", "Returns clean DataFrames (752 NVDA / 740 REL)", "PASS"],
        ["TC-04", "Invalid ticker graceful handling", "Displays friendly retry message; no crash", "PASS"],
        ["TC-05", "Causal feature scaling check", "RobustScaler fit only on `X_raw[:train_end]`", "PASS"],
        ["TC-06", "Full 10-model Fast pipeline", "Completes ~38s; produces 10 base + 2 ensembles", "PASS"],
        ["TC-07", "9 Plotly chart generators", "All figures instantiate with zero exceptions", "PASS"],
        ["TC-08", "Streamlit 8-page empty `AppTest`", "0 exceptions across all 8 dashboard pages", "PASS"],
        ["TC-09", "Streamlit 7-page populated `AppTest`", "0 exceptions with live NVDA run state", "PASS"],
        ["TC-10", "SQLite historical verification", "Verifies NVDA 2026-12-02 actual `$151.72`", "PASS"],
        ["TC-11", "Live HTTP health check", "`http://localhost:8501/_stcore/health` → 200 ok", "PASS"],
        ["TC-12", "Jupyter Notebook & IFrame", "10-cell valid JSON; no X-Frame blocking headers", "PASS"],
    ], [0.65 * inch, 2.25 * inch, 2.75 * inch, CONTENT_W - 5.65 * inch], font_size=7.6))
    S.append(Paragraph("Table 25: Executed unit, integration, API, UI, and persistence verification test cases.", st["Caption"]))

    # ── APPENDIX B: VIVA-VOCE Q&A GUIDE ──
    ch(S, "Appendix B: Viva-Voce Preparation Q&A Guide", st)
    viva = [
        ("Q1. Why predict forward percentage returns instead of raw closing prices?",
         "Raw stock prices are non-stationary and drift upward over time, causing tree models to hit a ceiling at the max training price. Forward returns are stationary and scale-invariant."),
        ("Q2. How did you prevent data leakage?",
         "Chronological 70/15/15 splitting (zero shuffling), fitting RobustScaler exclusively on training rows, strictly causal indicators, and validation-only ensemble weighting."),
        ("Q3. Why include a Naive Random Walk baseline?",
         "Without it, a model with R² = 0.85 may look impressive while actually performing worse than predicting 'tomorrow = today'. Comparing RMSE against the naive baseline proves real value."),
        ("Q4. Why did you use PyTorch instead of TensorFlow/Keras?",
         "Python 3.14 on Windows currently lacks prebuilt TensorFlow wheels, whereas PyTorch 2.16.0 installs natively and provides full GPU/CPU support for LSTM, GRU, BiLSTM, CNN-LSTM, and Transformer."),
        ("Q5. Why did Transformer beat LSTM/GRU on NVDA 5-day unseen test?",
         "Self-attention attends directly to any trading day inside the 30-day lookback window without sequential vanishing memory, capturing sharper regime shifts."),
        ("Q6. How is your AI Financial Market Analyst different from an LLM chatbot?",
         "It is 100% deterministic—every sentence, price target, RSI value, and agreement ratio is computed directly from real model outputs and indicators, eliminating hallucinations."),
        ("Q7. Why is 30-day accuracy lower than 1-day accuracy?",
         "Forecast uncertainty scales with horizon and market volatility due to compounding unobserved future events (earnings, macro data, news)."),
        ("Q8. How does historical verification work?",
         "Forecasts are stored in SQLite with target dates as PENDING. Once markets close on or after the target date, `verification.py` retrieves the actual close and computes MAE, MAPE, and directional accuracy."),
    ]
    for q, a in viva:
        S.append(Paragraph(f"<b>{q}</b><br/>{a}", st["Body"]))

    # ── APPENDIX C: GLOSSARY ──
    ch(S, "Appendix C: Glossary of Key Financial & AI Terms", st)
    S.append(tbl([
        ["Term", "Definition"],
        ["OHLCV", "Open, High, Low, Close, and Volume — standard daily bar market summary."],
        ["Adjusted Close", "Closing price adjusted retrospectively for stock splits and dividends."],
        ["Stationarity", "Statistical property where mean and variance remain roughly stable over time."],
        ["RSI (14)", "Relative Strength Index (0–100); >70 overbought, <30 oversold."],
        ["MACD", "Moving Average Convergence Divergence (EMA 12 minus EMA 26)."],
        ["Bollinger Bands", "Dynamic volatility envelope placed ±2 standard deviations around SMA 20."],
        ["Look-Ahead Bias", "Error caused by leaking future information into model training or scaling."],
        ["Huber Loss", "Piecewise quadratic/linear loss robust to abrupt outlier price shocks."],
        ["Directional Accuracy", "Percentage of test sessions where predicted up/down sign matches reality."],
        ["Ensemble Learning", "Combining multiple diverse models to reduce variance and single-model bias."],
    ], [1.65 * inch, CONTENT_W - 1.65 * inch], font_size=7.9))

    # ── APPENDIX D: DEPLOYMENT & JUPYTER GUIDE ──
    ch(S, "Appendix D: Deployment, Jupyter & Execution Guide", st)
    S.append(Paragraph("D.1 Launching the Interactive Streamlit Web Dashboard", st["SubHeading"]))
    S.append(Preformatted(
        "# Option A: Double-click run.bat inside universal-stock-ai\\\n"
        "# Option B: Launch from Command Prompt / PowerShell\n"
        "cd C:\\Users\\neela\\.gemini\\antigravity\\scratch\\universal-stock-ai\n"
        "pip install -r requirements.txt\n"
        "streamlit run app.py --server.port 8501\n"
        "# Open browser at http://localhost:8501",
        st["CodeBlock"]))
    S.append(Paragraph("D.2 Running & Embedding Inside JupyterLab / Jupyter Notebook", st["SubHeading"]))
    S.append(Preformatted(
        "cd C:\\Users\\neela\\.gemini\\antigravity\\scratch\\universal-stock-ai\n"
        "jupyter lab    # Open StockAI_Demo.ipynb and run Cells 1–9\n"
        "# Note: Cell 9 automatically connects to http://localhost:8501 and embeds the\n"
        "# full 8-page dashboard via IPython.display.IFrame(width='100%', height=850).",
        st["CodeBlock"]))
    S.append(Paragraph("D.3 Enabling Optional XGBoost & Troubleshooting", st["SubHeading"]))
    bullets(S, [
        "<b>Enable XGBoost (11th Base Model):</b> Execute `pip install xgboost` in the same Python environment; the dashboard detects it automatically on next launch via `HAS_XGB`.",
        "<b>Blank Plotly Charts in JupyterLab:</b> Set `pio.renderers.default = 'jupyterlab'` in Cell 1 of `StockAI_Demo.ipynb`.",
        "<b>Yahoo Finance Timeout / Rate Limit:</b> Re-try after 15–30 seconds; previously fetched data remains cached via `@st.cache_data` (10–60 min TTL).",
        "<b>Reset Prediction History DB:</b> Use the <i>Clear DB</i> popover on the Prediction History page or delete `data/stock_ai.db` (auto-recreated on restart).",
    ], st)

    # ── APPENDIX E: PLAGIARISM REPORT PLACEHOLDER ──
    ch(S, "Appendix E: Plagiarism Verification Report (Placeholder)", st)
    S.append(Paragraph(
        "<i>Mandatory submission page per Item 9 of A.V. College of Arts, Science &amp; Commerce (Autonomous) "
        "R25 MDS-308 Mini Project Guidelines.</i>", st["Body"]))
    S.append(Spacer(1, 22))
    pbox = Table([[Paragraph(
        "<b>[ATTACH OFFICIAL PLAGIARISM REPORT CERTIFICATE HERE]</b><br/><br/>"
        "Software Used: _____________________________ (Turnitin / DrillBit / Urkund)<br/><br/>"
        "Similarity Index: __________ % &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Verification Date: _______________<br/><br/>"
        "Status:  ☐ Approved (&lt; Institutional Threshold) &nbsp;&nbsp;&nbsp;&nbsp; ☐ Revision Required<br/><br/><br/>"
        "Internal Supervisor: _____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Librarian / HOD: _____________________",
        ParagraphStyle("P", fontName="Helvetica", fontSize=9.6, leading=17, alignment=TA_CENTER, textColor=SLATE))]],
        colWidths=[CONTENT_W], rowHeights=[3.4 * inch])
    pbox.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.4, MUTED), ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                              ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16)]))
    S.append(pbox)

    doc.multiBuild(S, onFirstPage=draw_hf, onLaterPages=draw_hf)
    print(f"PDF_50P_BUILT: {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
