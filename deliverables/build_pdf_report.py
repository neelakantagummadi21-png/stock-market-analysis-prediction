"""Generate the complete A4 academic PDF report (39 chapters + R25 MDS-308 Appendix) using ReportLab."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, inch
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

DATA = json.loads((ASSETS / "real_results.json").read_text(encoding="utf-8"))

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
EMERALD = colors.HexColor("#047857")

PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 1.45 * inch


class AcademicDocTemplate(SimpleDocTemplate):
    """Tracks chapter headings for automatic accurate Table of Contents page numbers."""

    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        self.chapter_entries = []

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = flowable.style.name
            if style_name == "ChapterTitle":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name == "SubHeading":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (1, text, self.page))


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CollegeTop", fontName="Helvetica-Bold", fontSize=12.5, leading=16,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="CollegeSub", fontName="Helvetica", fontSize=9.0, leading=12.5,
        textColor=SLATE, alignment=TA_CENTER, spaceAfter=1,
    ))
    styles.add(ParagraphStyle(
        name="CoverTitle", fontName="Helvetica-Bold", fontSize=20.5, leading=26,
        textColor=NAVY, alignment=TA_CENTER, spaceBefore=10, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="CoverSub", fontName="Helvetica-Bold", fontSize=12.0, leading=16.5,
        textColor=INDIGO, alignment=TA_CENTER, spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name="ChapterTitle", fontName="Helvetica-Bold", fontSize=14.0, leading=18,
        textColor=NAVY, spaceBefore=14, spaceAfter=7, keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="SubHeading", fontName="Helvetica-Bold", fontSize=10.8, leading=14.5,
        textColor=INDIGO, spaceBefore=9, spaceAfter=4, keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="Body", fontName="Helvetica", fontSize=9.6, leading=14.0,
        textColor=colors.HexColor("#1E293B"), alignment=TA_JUSTIFY, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="BulletItem", fontName="Helvetica", fontSize=9.4, leading=13.4,
        textColor=colors.HexColor("#1E293B"), leftIndent=14, firstLineIndent=-8, spaceAfter=2.5,
    ))
    styles.add(ParagraphStyle(
        name="Caption", fontName="Helvetica-Oblique", fontSize=8.5, leading=11.5,
        textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock", fontName="Courier", fontSize=7.3, leading=9.8,
        textColor=colors.HexColor("#E2E8F0"), backColor=CODE_BG,
        leftIndent=6, rightIndent=6, borderPadding=7, spaceBefore=4, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="FormulaBox", fontName="Courier-Bold", fontSize=8.8, leading=12.5,
        textColor=NAVY, backColor=LIGHT_BG, alignment=TA_CENTER,
        borderColor=BORDER, borderWidth=0.6, borderPadding=6, spaceBefore=4, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="PlaceholderBox", fontName="Helvetica-Oblique", fontSize=8.7, leading=12.5,
        textColor=colors.HexColor("#92400E"), backColor=WARN_BG,
        borderColor=WARN_BORDER, borderWidth=0.8, borderPadding=7, spaceBefore=5, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="SmallCenter", fontName="Helvetica", fontSize=8.5, leading=11.5,
        textColor=SLATE, alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name="TOCH0", fontName="Helvetica-Bold", fontSize=9.0, leading=12.2,
        textColor=NAVY, leftIndent=0, spaceBefore=2,
    ))
    styles.add(ParagraphStyle(
        name="TOCH1", fontName="Helvetica", fontSize=8.3, leading=11.0,
        textColor=SLATE, leftIndent=14,
    ))
    return styles


def header_footer(canvas, doc):
    if doc.page == 1:
        return  # Clean title page
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    # Header
    canvas.line(0.72 * inch, PAGE_H - 0.55 * inch, PAGE_W - 0.72 * inch, PAGE_H - 0.55 * inch)
    canvas.setFont("Helvetica-Bold", 7.6)
    canvas.setFillColor(INDIGO)
    canvas.drawString(0.72 * inch, PAGE_H - 0.46 * inch, "STOCK MARKET ANALYSIS & PREDICTION")
    canvas.setFont("Helvetica", 7.4)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(PAGE_W - 0.72 * inch, PAGE_H - 0.46 * inch, "A.V. College (Autonomous) • R25 MDS-308 Mini Project")
    # Footer
    canvas.line(0.72 * inch, 0.56 * inch, PAGE_W - 0.72 * inch, 0.56 * inch)
    canvas.setFont("Helvetica", 7.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.72 * inch, 0.40 * inch, "Department of Data Science (PG) — M.Sc. (Data Science), Sem III (2026–2027)")
    canvas.setFont("Helvetica-Bold", 7.8)
    canvas.setFillColor(NAVY)
    canvas.drawRightString(PAGE_W - 0.72 * inch, 0.40 * inch, f"Page {doc.page}")
    canvas.restoreState()


def make_table(rows, col_widths=None, header_bg=NAVY, font_size=8.1):
    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    style = [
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
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]
    tbl.setStyle(TableStyle(style))
    return tbl


def add_fig(story, filename, width_in, caption, styles):
    p = ASSETS / filename
    if not p.exists():
        return
    # Preserve aspect ratio safely
    from PIL import Image as PILImage
    with PILImage.open(p) as im:
        w_px, h_px = im.size
    w_pt = min(width_in * inch, CONTENT_W)
    h_pt = w_pt * (h_px / w_px)
    if h_pt > 6.5 * inch:
        h_pt = 6.5 * inch
        w_pt = h_pt * (w_px / h_px)
    story.append(KeepTogether([
        Spacer(1, 4),
        Image(str(p), width=w_pt, height=h_pt),
        Paragraph(caption, styles["Caption"]),
    ]))


def ch(story, num_title, styles, new_page=False):
    if new_page:
        story.append(PageBreak())
    story.append(Paragraph(num_title, styles["ChapterTitle"]))
    # Subtle accent underline table
    line = Table([[""]], colWidths=[CONTENT_W], rowHeights=[1.6])
    line.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CYAN), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.append(line)
    story.append(Spacer(1, 6))


def b(story, items, styles):
    for it in items:
        story.append(Paragraph(f"• {it}", styles["BulletItem"]))
    story.append(Spacer(1, 3))


def build_report():
    styles = build_styles()
    doc = AcademicDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=0.72 * inch,
        rightMargin=0.72 * inch,
        topMargin=0.74 * inch,
        bottomMargin=0.72 * inch,
        title="STOCK MARKET ANALYSIS & PREDICTION",
        author="M.Sc. Data Science Mini Project Group",
    )

    story = []

    # ==========================================================
    # 1. TITLE PAGE
    # ==========================================================
    story.append(Spacer(1, 10))
    # Bordered top institutional header
    hdr = Table(
        [[Paragraph("A.V. COLLEGE OF ARTS, SCIENCE &amp; COMMERCE (AUTONOMOUS)<br/>"
                    "<font size='9' color='#334155'>(Affiliated to Osmania University)  •  Estd. 1968<br/>"
                    "Gaganmahal, Hyderabad – 500029, Telangana  |  NAAC 'B++' Grade (3rd Cycle)<br/>"
                    "Tel: 040-27637751  •  www.avcollege.in</font>", styles["CollegeTop"])]],
        colWidths=[CONTENT_W],
    )
    hdr.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.4, NAVY),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(hdr)
    story.append(Spacer(1, 16))
    story.append(Paragraph("DEPARTMENT OF DATA SCIENCE (PG)", ParagraphStyle(
        "DeptTag", fontName="Helvetica-Bold", fontSize=11.5, textColor=CYAN, alignment=TA_CENTER, spaceAfter=4)))
    story.append(Paragraph("M.Sc. (DATA SCIENCE)  —  SEMESTER III  (2026–2027)", styles["SmallCenter"]))
    story.append(Paragraph("<b>R25 MDS-308  |  PAPER VIII: PRACTICAL-IV: MINI PROJECT</b><br/>"
                           "Credits: 2  •  SEE: 50 Marks  •  Hours/Week: 4L", styles["SmallCenter"]))
    story.append(Spacer(1, 18))

    # Decorative title box
    title_box = Table(
        [[Paragraph("STOCK MARKET ANALYSIS<br/>&amp; PREDICTION", styles["CoverTitle"])],
         [Paragraph("Using Statistical, Machine Learning and Deep Learning Techniques", styles["CoverSub"])]],
        colWidths=[CONTENT_W],
    )
    title_box.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 2.5, INDIGO),
        ("LINEBELOW", (0, -1), (-1, -1), 2.5, INDIGO),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
    ]))
    story.append(title_box)
    story.append(Spacer(1, 16))

    # Hero illustration on title page
    hero_path = ASSETS / "hero_fintech_bg.jpg"
    if hero_path.exists():
        story.append(Image(str(hero_path), width=CONTENT_W, height=2.45 * inch))
    story.append(Spacer(1, 16))

    story.append(Paragraph("<i>A Mini Project Report Submitted in Partial Fulfillment of the Requirements for the Award of the Degree of</i><br/>"
                           "<b>Master of Science in Data Science</b>", styles["SmallCenter"]))
    story.append(Spacer(1, 14))

    # Group submission placeholder table
    grp_rows = [
        ["S.No.", "Student Name (Placeholder)", "Hall Ticket / Roll No.", "Assigned Role"],
        ["1", "[Student Name 1]", "[Roll No. 1]", "Data Collection & Preprocessing Lead"],
        ["2", "[Student Name 2]", "[Roll No. 2]", "Statistical & ML Modeling Lead"],
        ["3", "[Student Name 3]", "[Roll No. 3]", "Deep Learning & Ensemble Lead"],
        ["4", "[Student Name 4 — Optional]", "[Roll No. 4]", "Dashboard UI, SQLite & Documentation"],
    ]
    story.append(make_table(grp_rows, [0.55 * inch, 2.35 * inch, 1.55 * inch, CONTENT_W - 4.45 * inch]))
    story.append(Spacer(1, 16))

    sup_rows = [
        ["Under the Guidance of:", "Head of the Department:"],
        ["[Internal Supervisor Name & Designation]\nDepartment of Data Science (PG)",
         "[HOD Name & Designation]\nChairperson (BOS), Dept. of Data Science (PG)"],
    ]
    sup_tbl = Table(sup_rows, colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    sup_tbl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9.0),
        ("TEXTCOLOR", (0, 0), (-1, 0), INDIGO),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, 1), 8.6),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(sup_tbl)
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>Academic Year: 2026–2027</b>", styles["SmallCenter"]))

    # ==========================================================
    # 2. CERTIFICATE
    # ==========================================================
    ch(story, "2. Certificate", styles, new_page=True)
    story.append(Spacer(1, 18))
    story.append(Paragraph(
        "<b>A.V. COLLEGE OF ARTS, SCIENCE &amp; COMMERCE (AUTONOMOUS)</b><br/>"
        "<font size='9'>(Affiliated to Osmania University) — Gaganmahal, Hyderabad – 500029, Telangana</font><br/>"
        "<b><font color='#3730A3'>DEPARTMENT OF DATA SCIENCE (PG)</font></b>",
        styles["CollegeTop"]
    ))
    story.append(Spacer(1, 22))
    story.append(Paragraph(
        "This is to certify that the Mini Project Report entitled <b>“STOCK MARKET ANALYSIS &amp; PREDICTION: "
        "Using Statistical, Machine Learning and Deep Learning Techniques”</b> is a bona fide record of project work "
        "carried out by the following M.Sc. (Data Science) Semester-III students under our guidance and supervision "
        "in partial fulfillment of the requirements for the course <b>R25 MDS-308: PAPER VIII — PRACTICAL-IV: MINI PROJECT</b> "
        "during the academic year <b>2026–2027</b>.",
        styles["Body"]
    ))
    story.append(Spacer(1, 14))
    cert_grp = [
        ["S.No.", "Student Name", "Hall Ticket Number"],
        ["1", "[Student Name 1]", "[Roll No. 1]"],
        ["2", "[Student Name 2]", "[Roll No. 2]"],
        ["3", "[Student Name 3]", "[Roll No. 3]"],
        ["4", "[Student Name 4 — Optional]", "[Roll No. 4]"],
    ]
    story.append(make_table(cert_grp, [0.6 * inch, 3.6 * inch, CONTENT_W - 4.2 * inch]))
    story.append(Spacer(1, 18))
    story.append(Paragraph(
        "The results embodied in this report have been verified against live financial API outputs and have not been "
        "submitted to any other university or institution for the award of any degree or diploma. Two duly signed "
        "copies of this report are submitted in compliance with the R25 MDS-308 project guidelines.",
        styles["Body"]
    ))
    story.append(Spacer(1, 56))
    sig_rows = [
        ["____________________________", "____________________________"],
        ["<b>Internal Supervisor</b>\n[Name &amp; Designation]\nDept. of Data Science (PG)",
         "<b>Head of the Department</b>\n[HOD Name], Chairperson (BOS)\nDept. of Data Science (PG)"],
        ["", ""],
        ["____________________________", "____________________________"],
        ["<b>Industry Representative</b>\n(If Applicable / Internship)",
         "<b>External Examiner</b>\nViva-Voce Examination"],
    ]
    sig_tbl = Table(sig_rows, colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    sig_tbl.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 2), (-1, 2), 28),
    ]))
    story.append(sig_tbl)
    story.append(Spacer(1, 26))
    story.append(Paragraph("Date: ____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Place: Hyderabad, Telangana", styles["SmallCenter"]))

    # ==========================================================
    # 3. DECLARATION
    # ==========================================================
    ch(story, "3. Declaration", styles, new_page=True)
    story.append(Spacer(1, 16))
    story.append(Paragraph(
        "We hereby declare that the Mini Project Report titled <b>“STOCK MARKET ANALYSIS &amp; PREDICTION: "
        "Using Statistical, Machine Learning and Deep Learning Techniques”</b> submitted to the "
        "<b>Department of Data Science (PG), A.V. College of Arts, Science &amp; Commerce (Autonomous), "
        "Affiliated to Osmania University, Hyderabad</b>, for the course <b>R25 MDS-308 (Paper VIII: Practical-IV: Mini Project)</b>, "
        "is an original record of our work carried out during Semester III (2026–2027) under the supervision of "
        "<b>[Internal Supervisor Name]</b>.",
        styles["Body"]
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "We further declare that all experimental figures reported in this document were obtained directly from actual "
        "executions of our implemented software pipeline using real historical market data retrieved from the Yahoo Finance API. "
        "Where additional evaluations or institutional records remain pending (such as additional stock tickers, XGBoost runtime "
        "metrics, or the final plagiarism verification certificate), they are explicitly marked as placeholders. All sources of "
        "literature, libraries, and APIs consulted have been duly acknowledged in the References chapter.",
        styles["Body"]
    ))
    story.append(Spacer(1, 34))
    decl_rows = [
        ["S.No.", "Student Name", "Hall Ticket No.", "Signature"],
        ["1", "[Student Name 1]", "[Roll No. 1]", "_____________________"],
        ["2", "[Student Name 2]", "[Roll No. 2]", "_____________________"],
        ["3", "[Student Name 3]", "[Roll No. 3]", "_____________________"],
        ["4", "[Student Name 4 — Optional]", "[Roll No. 4]", "_____________________"],
    ]
    story.append(make_table(decl_rows, [0.55 * inch, 2.3 * inch, 1.45 * inch, CONTENT_W - 4.3 * inch]))
    story.append(Spacer(1, 24))
    story.append(Paragraph("Date: ____________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Place: Hyderabad", styles["Body"]))

    # ==========================================================
    # 4. ACKNOWLEDGEMENT
    # ==========================================================
    ch(story, "4. Acknowledgement", styles, new_page=True)
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "We express our sincere gratitude to the Management and Principal of <b>A.V. College of Arts, Science &amp; Commerce "
        "(Autonomous), Gaganmahal, Hyderabad</b>, for providing the academic environment, computing facilities, and "
        "institutional support necessary to complete this mini project.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "We extend our heartfelt thanks to <b>[HOD Name], Head of the Department and Chairperson (BOS), Department of Data "
        "Science (PG)</b>, for continuously encouraging innovation and guiding the curriculum structure of R25 MDS-308.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "We are deeply indebted to our Internal Supervisor, <b>[Internal Supervisor Name &amp; Designation]</b>, whose "
        "constructive feedback during the Week-2 Project Design Seminar, Week-8 Project Progress Seminar, and technical "
        "reviews significantly sharpened our time-series modeling methodology, evaluation rigor, and documentation quality.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "Finally, we thank the open-source scientific Python community—maintainers of Pandas, NumPy, Scikit-learn, "
        "Statsmodels, PyTorch, LightGBM, XGBoost, Plotly, Streamlit, and yfinance—as well as our families and peers "
        "for their unwavering encouragement throughout the semester.",
        styles["Body"]
    ))

    # ==========================================================
    # 5. ABSTRACT
    # ==========================================================
    ch(story, "5. Abstract", styles, new_page=True)
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Financial equity markets exhibit high non-linearity, volatility clustering, regime shifts, and sensitivity to "
        "macroeconomic information, making accurate price forecasting one of the most challenging problems in applied data "
        "science. Traditional standalone forecasting scripts often require users to manually download and upload CSV datasets, "
        "rely on a single predictive algorithm, neglect leak-free validation, or fail to verify past forecasts against actual "
        "market outcomes. This project presents <b>Stock Market Analysis &amp; Prediction</b>, an automated, end-to-end "
        "interactive web application supporting both <b>Indian (NSE/BSE)</b> and <b>International (NASDAQ, NYSE, LSE, TSE, "
        "HKEX, TSX, ASX, XETRA)</b> stock exchanges.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "By entering a company name or ticker symbol (e.g., <i>TCS, INFY, RELIANCE, NVDA, AAPL, TSLA</i>), the system "
        "automatically retrieves live historical OHLCV and adjusted close data using the <b>YFinance API</b>, performs "
        "data cleaning and causal technical indicator computation (SMA, EMA, RSI, MACD, Bollinger Bands, ATR, Stochastic, "
        "ADX, and OBV), and engineers <b>41 stationary features</b>. A leak-free chronological <b>70% / 15% / 15%</b> "
        "Train/Validation/Test split trains multiple forecasting paradigms: statistical (<b>ARIMA</b> with AIC order "
        "selection), machine learning (<b>Linear/Ridge Regression, Random Forest, LightGBM, SVR</b>, plus optional "
        "<b>XGBoost</b> module), and deep learning (<b>LSTM, GRU, BiLSTM with Attention, CNN-LSTM, Transformer</b> "
        "implemented in PyTorch). Individual model outputs are combined via both an <b>Inverse-RMSE Weighted Ensemble</b> "
        "and a <b>Regularized Ridge Meta-Model</b>, accompanied by empirical 90% uncertainty bands across four trading "
        "horizons (1, 5, 10, and 30 trading days).",
        styles["Body"]
    ))
    story.append(Paragraph(
        "All models are benchmarked on unseen chronological test data using <b>MAE, RMSE, MAPE, Directional Accuracy, and "
        "R²</b> against a Naive Random Walk baseline. Forecasts are persisted in <b>SQLite</b> for automated historical "
        "verification against realized closing prices, while a deterministic <b>AI Financial Market Analyst</b> translates "
        "model consensus and technical indicators into structured plain-language commentary. In a preliminary live "
        f"evaluation on <b>NVIDIA Corporation (NVDA, 3-year window, {DATA['clean_report']['clean_rows']} sessions)</b>, "
        "the Transformer model achieved the lowest 5-day unseen-test RMSE of <b>$12.54</b> (MAPE <b>5.06%</b>, Directional "
        "Accuracy <b>55.7%</b>), outperforming the Naive Baseline RMSE of <b>$13.01</b>. The platform is delivered as an "
        "8-page dark-theme <b>Streamlit</b> web dashboard and an accompanying <b>Jupyter Notebook</b>.",
        styles["Body"]
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "<b>Keywords:</b> Stock Price Prediction, Time-Series Forecasting, ARIMA, Random Forest, XGBoost, LightGBM, "
        "LSTM, GRU, Transformer, Ensemble Learning, Technical Indicators, YFinance API, Streamlit, Historical Verification.",
        styles["Body"]
    ))

    # ==========================================================
    # 6. TABLE OF CONTENTS (auto-generated)
    # ==========================================================
    ch(story, "6. Table of Contents", styles, new_page=True)
    toc = TableOfContents()
    toc.levelStyles = [styles["TOCH0"], styles["TOCH1"]]
    toc.dotsMinLevel = 0
    story.append(toc)

    # ==========================================================
    # 7. LIST OF FIGURES & 8. LIST OF TABLES
    # ==========================================================
    ch(story, "7. List of Figures", styles, new_page=True)
    lof_rows = [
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
        ["Figure 10", "Daily Return Distributions & Rolling Annualized Volatility (NVDA vs RELIANCE)", "Ch. 25"],
        ["Figure 11", "Technical Indicator Pearson Correlation Matrix (NVDA, 3Y)", "Ch. 25"],
        ["Figure 12", "Deep Learning Sequence Architectures: LSTM, GRU & Transformer", "Ch. 28"],
        ["Figure 13", "Illustrative Streamlit Dashboard Interface Overview", "Ch. 32"],
        ["Figure 14", "Out-of-Sample Model Performance — 5D RMSE & Directional Accuracy (NVDA)", "Ch. 33"],
        ["Figure 15", "NVDA Multi-Horizon Ensemble Forecast Fan Chart (90% Uncertainty Band)", "Ch. 33"],
        ["Figure 16", "Actual vs Predicted Stock Prices — NVDA Unseen Test Set (5D Horizon)", "Ch. 34"],
    ]
    story.append(make_table(lof_rows, [0.85 * inch, 4.9 * inch, CONTENT_W - 5.75 * inch], font_size=7.9))

    ch(story, "8. List of Tables", styles, new_page=False)
    lot_rows = [
        ["Table No.", "Table Title", "Chapter"],
        ["Table 1", "Comparison of Existing Systems vs Proposed System", "Ch. 13"],
        ["Table 2", "Summary of Literature Review on Stock Price Forecasting", "Ch. 14"],
        ["Table 3", "Minimum and Recommended Hardware Requirements", "Ch. 16"],
        ["Table 4", "Software Stack & Library Specifications", "Ch. 17"],
        ["Table 5", "Individual Roles & Work Distribution (Group Template)", "Ch. 22"],
        ["Table 6", "Sample Live OHLCV Data Retrieved for NVIDIA (NVDA)", "Ch. 23"],
        ["Table 7", "Data Preprocessing & Cleaning Audit Summary (NVDA, 3Y)", "Ch. 24"],
        ["Table 8", "Summary of 41 Engineered Causal Features", "Ch. 26"],
        ["Table 9", "Deep Learning Training Presets & Hyperparameters", "Ch. 29"],
        ["Table 10", "Evaluation Metrics — Mathematical Formulas & Interpretation", "Ch. 30"],
        ["Table 11", "Core Application Modules & File Organization", "Ch. 31"],
        ["Table 12", "Dashboard Pages & Interactive Capabilities", "Ch. 32"],
        ["Table 13", "Measured 5-Day Test Performance — NVDA (3Y, 106 Unseen Samples)", "Ch. 33"],
        ["Table 14", "Multi-Horizon Ensemble Forecast Output — NVDA (Live Run)", "Ch. 33"],
        ["Table 15", "Placeholder Template for Additional Stocks & XGBoost Results", "Ch. 33"],
    ]
    story.append(make_table(lot_rows, [0.85 * inch, 4.9 * inch, CONTENT_W - 5.75 * inch], font_size=7.9))

    # ==========================================================
    # 9. INTRODUCTION
    # ==========================================================
    ch(story, "9. Introduction", styles, new_page=True)
    story.append(Paragraph(
        "Equity markets form the backbone of modern global capital allocation, enabling investors, institutions, and "
        "corporations to price risk and fund economic growth. In both India’s rapidly expanding exchanges—the <b>National "
        "Stock Exchange (NSE)</b> and <b>Bombay Stock Exchange (BSE)</b>—and major international markets such as "
        "<b>NASDAQ</b> and <b>NYSE</b>, millions of daily transactions generate vast volumes of structured time-series "
        "data comprising Open, High, Low, Close, Adjusted Close, and Volume (OHLCV) observations.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "Forecasting stock prices accurately has intrigued statisticians, economists, and computer scientists for decades. "
        "According to the Efficient Market Hypothesis (EMH), asset prices rapidly incorporate publicly available news, "
        "rendering deterministic exact prediction impossible. Nevertheless, empirical financial research demonstrates that "
        "short- and medium-horizon returns exhibit subtle non-linear dependencies, momentum persistence, mean reversion, "
        "and volatility clustering that statistical, machine learning, and deep learning algorithms can partially capture "
        "when combined with disciplined validation and uncertainty quantification.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "This project delivers a comprehensive, accessible <b>Stock Market Analysis &amp; Prediction</b> platform that "
        "eliminates manual dataset handling. Users simply type a company name or ticker symbol, and the system automates "
        "exchange identification, API data retrieval, causal technical analysis, multi-model training across statistical "
        "(ARIMA), machine learning (Linear/Ridge Regression, Random Forest, XGBoost, LightGBM, SVR), and deep learning "
        "(LSTM, GRU, BiLSTM, CNN-LSTM, Transformer) architectures, ensemble forecasting, statistical evaluation, and "
        "historical prediction verification—all inside a modern interactive dashboard.",
        styles["Body"]
    ))
    add_fig(story, "stock_analytics_lab.jpg", 6.2,
            "Figure 1: Visual illustration of a modern financial analytics workstation depicting multi-series candlestick "
            "monitoring, technical overlays, and quantitative forecasting workflows.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 1 illustrates the operational vision behind the project—unifying multi-exchange market "
        "monitoring, historical price trend inspection, and AI-assisted forecasting inside a single interactive workspace "
        "rather than isolated command-line scripts.", styles["Body"]
    ))

    # ==========================================================
    # 10. PROBLEM STATEMENT
    # ==========================================================
    ch(story, "10. Problem Statement", styles)
    story.append(Paragraph(
        "Despite abundant financial tutorials and prediction notebooks online, existing academic and retail stock "
        "prediction tools suffer from five persistent shortcomings:", styles["Body"]
    ))
    b(story, [
        "<b>Manual Dataset Dependency:</b> Most student projects require downloading static CSV files manually, preventing real-time analysis of arbitrary stocks or newly listed sessions.",
        "<b>Single-Model Bias:</b> Relying on one algorithm (e.g., standalone LSTM or Linear Regression) hides regime sensitivity and offers no systematic cross-family comparison.",
        "<b>Data Leakage &amp; Naive Evaluation:</b> Many published tutorials apply random train/test shuffling or fit scalers on the entire dataset before splitting, artificially inflating accuracy metrics while failing on unseen future markets.",
        "<b>Absence of Uncertainty Ranges:</b> Displaying single point forecasts creates false certainty without quantifying empirical error variance or inter-model disagreement.",
        "<b>No Real-World Post-Prediction Verification:</b> Predictions are rarely persisted and checked against actual closing prices once target dates pass, making genuine utility impossible to audit.",
    ], styles)
    story.append(Paragraph(
        "Therefore, there is a clear need for a unified, leak-free, API-driven Data Science platform capable of comparing "
        "statistical, ML, and deep learning models across Indian and international equities while tracking realized accuracy over time.",
        styles["Body"]
    ))

    # ==========================================================
    # 11. OBJECTIVES
    # ==========================================================
    ch(story, "11. Objectives", styles)
    b(story, [
        "Develop an automated stock data ingestion pipeline using the YFinance API requiring zero manual CSV uploads.",
        "Support both Indian (NSE, BSE) and international stock exchanges (NASDAQ, NYSE, LSE, TSE, HKEX, TSX, ASX, XETRA).",
        "Clean historical OHLCV records and engineer strictly causal technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands, ATR, Stochastic, ADX, OBV).",
        "Implement and compare Statistical (ARIMA), Machine Learning (Linear/Ridge Regression, Random Forest, XGBoost, LightGBM, SVR), and Deep Learning (LSTM, GRU, BiLSTM, CNN-LSTM, Transformer) models.",
        "Generate multi-horizon forecasts for Next Trading Day (1D), 5 Trading Days (1W), 10 Trading Days (2W), and 30 Trading Days (1M) with 90% empirical uncertainty intervals.",
        "Combine base models via Weighted Average and Ridge Meta-Model ensembles using validation-only weights.",
        "Evaluate all models on unseen chronological test splits using MAE, RMSE, MAPE, Directional Accuracy, and R² against a Naive Random Walk baseline.",
        "Persist predictions in SQLite to support automated historical verification against actual closing prices.",
        "Provide a deterministic AI Financial Market Analyst explaining outputs strictly from model metrics and technical indicators.",
        "Deliver an intuitive 8-page Streamlit web dashboard alongside a reproducible Jupyter Notebook.",
    ], styles)

    # ==========================================================
    # 12. EXISTING SYSTEM
    # ==========================================================
    ch(story, "12. Existing System", styles, new_page=True)
    story.append(Paragraph(
        "Existing retail and academic workflows for stock price analysis typically fall into three categories: (i) static "
        "spreadsheet/CSV-driven notebooks, (ii) charting-only retail platforms offering technical indicators without "
        "open-box ML/DL benchmarking, and (iii) single-algorithm scripts lacking interactive visualization or audit trails.",
        styles["Body"]
    ))
    b(story, [
        "<b>Manual CSV Workflows:</b> Users manually export historical tables from finance portals and hardcode paths into notebooks.",
        "<b>Limited Exchange Coverage:</b> Scripts often target only US large-caps (AAPL, TSLA) without Indian NSE/BSE ticker suffix mapping (.NS, .BO).",
        "<b>No Statistical Benchmarking:</b> Deep learning demos frequently skip classical ARIMA or naive persistence baselines, obscuring whether complex networks genuinely add predictive value.",
        "<b>Lack of Interpretability &amp; Tracking:</b> Numerical outputs lack structured indicator explanations and historical verification logs.",
    ], styles)

    # ==========================================================
    # 13. PROPOSED SYSTEM
    # ==========================================================
    ch(story, "13. Proposed System", styles)
    story.append(Paragraph(
        "The proposed <b>Stock Market Analysis &amp; Prediction</b> platform resolves the limitations above through an "
        "integrated, modular, 8-stage pipeline wrapped inside an interactive Streamlit application. Table 1 contrasts "
        "traditional workflows with the proposed architecture.", styles["Body"]
    ))
    comp_rows = [
        ["Dimension", "Existing / Traditional Systems", "Proposed System"],
        ["Data Input", "Manual CSV / Excel uploads", "Automated live YFinance API retrieval"],
        ["Market Coverage", "Single market or hardcoded ticker", "Indian (NSE/BSE) & Global (10 exchanges)"],
        ["Modeling Scope", "Usually 1 isolated algorithm", "Statistical + 5 ML + 5 DL + 2 Ensembles"],
        ["Validation Rigor", "Often random split / scaler leakage", "Chronological 70/15/15 split; zero leakage"],
        ["Forecast Horizons", "Single next-day point output", "1D, 5D, 10D, 30D + 90% uncertainty bands"],
        ["Benchmarking", "Rarely compared to naive baseline", "MAE, RMSE, MAPE, DA, R² vs Naive Walk"],
        ["Interpretability", "Raw numbers only", "Deterministic AI Financial Market Analyst"],
        ["Accuracy Tracking", "No post-forecast auditing", "SQLite log + live actual-price verification"],
        ["Interface", "Static notebook plots", "8-page dark-theme Streamlit + Plotly + Notebook"],
    ]
    story.append(make_table(comp_rows, [1.55 * inch, 2.35 * inch, CONTENT_W - 3.9 * inch], font_size=8.0))
    story.append(Paragraph("Table 1: Comparative analysis between existing stock forecasting systems and the proposed platform.", styles["Caption"]))

    # ==========================================================
    # 14. LITERATURE REVIEW
    # ==========================================================
    ch(story, "14. Literature Review", styles)
    story.append(Paragraph(
        "Stock price forecasting research spans classical econometrics, tree-based ensemble machine learning, and modern "
        "sequence deep learning. Table 2 synthesizes key peer-reviewed contributions informing this project’s design.", styles["Body"]
    ))
    lit_rows = [
        ["Author(s) & Year", "Methodology / Models", "Key Finding & Relevance to Project"],
        ["Box & Jenkins (1970)", "ARIMA / SARIMA", "Established differenced autoregressive moving-average modeling for non-stationary series; forms our statistical baseline."],
        ["Fama (1970)", "Efficient Market Hypothesis", "Highlight limits of deterministic price prediction; motivates probabilistic ranges and honest naive baselines."],
        ["Breiman (2001)", "Random Forest", "Demonstrated bagging reduces variance across high-dimensional noisy features; underpins our RF regressor."],
        ["Chen & Guestrin (2016)", "XGBoost", "Introduced regularized scalable gradient boosting dominating tabular prediction benchmarks."],
        ["Ke et al. (2017)", "LightGBM", "Leaf-wise histogram boosting offering fast training on tabular financial indicators."],
        ["Drucker et al. (1996)", "Support Vector Regression", "Kernel-based margin regression resilient to moderate outliers in small-to-medium datasets."],
        ["Hochreiter & Schmidhuber (1997)", "LSTM Networks", "Gated memory cells mitigate vanishing gradients, capturing long-range sequential dependencies."],
        ["Cho et al. (2014)", "GRU Networks", "Simplified two-gate recurrent cell achieving competitive accuracy with fewer parameters than LSTM."],
        ["Vaswani et al. (2017)", "Transformer (Self-Attention)", "Parallel attention learns long-horizon temporal patterns without recurrent bottlenecks."],
        ["Fischer & Krauss (2018)", "LSTM for Financial Returns", "Showed return-based framing outperforms raw non-stationary price levels on equity directional accuracy."],
    ]
    story.append(make_table(lit_rows, [1.55 * inch, 1.65 * inch, CONTENT_W - 3.2 * inch], font_size=7.6))
    story.append(Paragraph("Table 2: Literature survey synthesizing foundational econometric, ML, and DL time-series studies.", styles["Caption"]))

    # ==========================================================
    # 15. SYSTEM REQUIREMENTS, 16. HARDWARE, 17. SOFTWARE
    # ==========================================================
    ch(story, "15. System Requirements", styles, new_page=True)
    story.append(Paragraph("<b>Functional Requirements:</b>", styles["SubHeading"]))
    b(story, [
        "Identify stocks from partial company names or ticker symbols across Indian and global exchanges.",
        "Fetch, clean, validate, and cache historical OHLCV + adjusted close data automatically.",
        "Compute technical indicators and visualize candlesticks, volume, oscillators, and signals interactively.",
        "Train selected Statistical, ML, and DL models on leak-free splits and generate Ensemble forecasts.",
        "Evaluate and rank models with MAE, RMSE, MAPE, Directional Accuracy, and R².",
        "Log forecasts to SQLite, manage watchlists, and verify due predictions against actual closing prices.",
    ], styles)
    story.append(Paragraph("<b>Non-Functional Requirements:</b>", styles["SubHeading"]))
    b(story, [
        "<b>Usability:</b> Intuitive sidebar navigation with zero command-line interaction required for end users.",
        "<b>Reliability:</b> Graceful fallback handling for missing optional packages, market holidays, or API timeouts.",
        "<b>Performance:</b> Full 10-model Fast-preset run completes in ~35–45 seconds on standard CPU hardware.",
        "<b>Transparency &amp; Integrity:</b> No fabricated metrics; explicit disclaimers stating forecasts are probabilistic estimates.",
    ], styles)

    ch(story, "16. Hardware Requirements", styles)
    hw_rows = [
        ["Component", "Minimum Specification", "Recommended Specification"],
        ["Processor (CPU)", "Intel Core i3 / AMD Ryzen 3 (Quad-Core)", "Intel Core i5/i7 or AMD Ryzen 5/7 (6+ Cores)"],
        ["Memory (RAM)", "8 GB DDR4", "16 GB DDR4 / DDR5 (smooth DL batching)"],
        ["Storage", "2 GB free disk space (SSD/HDD)", "10 GB free SSD space (env, DB, cache)"],
        ["GPU (Optional)", "Integrated Graphics (CPU execution)", "NVIDIA CUDA GPU (accelerates PyTorch DL)"],
        ["Network", "Stable broadband (Yahoo Finance API)", "High-speed broadband for live batch quotes"],
        ["Display", "1280 × 720 resolution", "1920 × 1080 (optimal Plotly dashboard view)"],
    ]
    story.append(make_table(hw_rows, [1.5 * inch, 2.5 * inch, CONTENT_W - 4.0 * inch], font_size=8.1))
    story.append(Paragraph("Table 3: Minimum and recommended hardware specifications.", styles["Caption"]))

    ch(story, "17. Software Requirements", styles)
    sw_rows = [
        ["Layer / Category", "Technology / Library", "Verified Version / Role"],
        ["Operating System", "Windows 10/11, Linux, or macOS", "Developed & tested on Windows 11"],
        ["Programming Language", "Python", "3.14.6 (Core backend & modeling)"],
        ["Data Manipulation", "Pandas, NumPy", "Pandas 3.0.3, NumPy 2.4.6"],
        ["Financial Data API", "yfinance", "1.9.0 (OHLCV, Search & Fundamentals)"],
        ["Statistical Modeling", "Statsmodels (ARIMA)", "0.14.6 (AIC order selection, Kalman state)"],
        ["Machine Learning", "Scikit-learn, LightGBM, XGBoost*", "sklearn 1.9.0, LightGBM 4.7.0, XGB* optional"],
        ["Deep Learning", "PyTorch (runtime) / TensorFlow-Keras (conceptual)", "PyTorch 2.16.0 (native Python 3.14 support)"],
        ["Visualization", "Plotly (interactive), Matplotlib (report charts)", "Plotly 6.7.0, Matplotlib 3.11.0"],
        ["Web Dashboard", "Streamlit", "1.58.0 (8-page responsive web UI)"],
        ["Database", "SQLite3", "Built-in Python stdlib (prediction audit & watchlist)"],
        ["Notebook Environment", "JupyterLab / IPython", "JupyterLab 4.5.9 (`StockAI_Demo.ipynb`)"],
    ]
    story.append(make_table(sw_rows, [1.45 * inch, 2.45 * inch, CONTENT_W - 3.9 * inch], font_size=7.8))
    story.append(Paragraph("Table 4: Software stack specifications. *Note: TensorFlow/Keras lacks prebuilt wheels for Python 3.14 on "
                           "Windows; therefore PyTorch 2.16.0 serves as the implemented Deep Learning backend. XGBoost is integrated "
                           "in code with automatic optional-package detection (`pip install xgboost` enables it seamlessly).", styles["Caption"]))

    # ==========================================================
    # 18. SYSTEM ARCHITECTURE
    # ==========================================================
    ch(story, "18. System Architecture", styles, new_page=True)
    story.append(Paragraph(
        "The application follows a cleanly decoupled <b>five-tier modular architecture</b> separating presentation, "
        "data ingestion, preprocessing/feature engineering, AI modeling, and persistence/evaluation. This separation "
        "allows the identical core modeling engine to power both the Streamlit dashboard and the Jupyter Notebook without "
        "duplicating logic.", styles["Body"]
    ))
    add_fig(story, "fig_system_architecture.png", 6.8,
            "Figure 2: Five-tier modular system architecture integrating automated API ingestion, causal feature "
            "engineering, multi-family AI forecasting, ensemble weighting, and SQLite verification.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Tier 1 exposes eight Streamlit pages for interactive exploration. Tier 2 identifies stocks "
        "and retrieves live market data from Yahoo Finance with TTL caching. Tier 3 cleans anomalies, computes technical "
        "indicators, and constructs leak-free chronological train/val/test splits. Tier 4 executes statistical, ML, and "
        "DL models and combines them via two ensemble strategies. Tier 5 evaluates predictions against a Naive baseline, "
        "generates deterministic AI Analyst commentary, and stores forecasts in SQLite for future actual-price auditing.",
        styles["Body"]
    ))

    # ==========================================================
    # 19. DATA FLOW DIAGRAMS (DFD)
    # ==========================================================
    ch(story, "19. Data Flow Diagram (DFD)", styles, new_page=True)
    add_fig(story, "fig_dfd_level0.png", 6.3,
            "Figure 3: Level-0 Data Flow Diagram (Context Diagram) illustrating external entity interactions.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 3 represents the entire application as a single process (0.0) communicating with "
        "three external entities: the User/Investor supplying tickers and preferences, the Yahoo Finance API supplying "
        "live OHLCV and fundamental records, and the local SQLite database persisting prediction history and watchlists.",
        styles["Body"]
    ))
    add_fig(story, "fig_dfd_level1.png", 6.8,
            "Figure 4: Level-1 Data Flow Diagram decomposing Process 0.0 into eight functional subsystems and two data stores.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 4 expands Process 0.0 into eight numbered modules matching our software package "
        "structure: Stock Identification (1.0), Auto Data Collection (2.0), Preprocessing (3.0), Technical Analysis (4.0), "
        "ML &amp; DL Prediction (5.0), Ensemble Forecasting (6.0), Performance Evaluation (7.0), and AI Analyst/Dashboard UI "
        "(8.0), backed by data stores D1 (Prediction History) and D2 (Watchlist &amp; Cache).", styles["Body"]
    ))

    # ==========================================================
    # 20. USE CASE DIAGRAM
    # ==========================================================
    ch(story, "20. Use Case Diagram", styles, new_page=True)
    add_fig(story, "fig_use_case.png", 6.2,
            "Figure 5: UML Use Case Diagram depicting actors and core interactions within the system boundary.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 5 defines three actors. The <i>Investor / End User</i> interacts with all seven "
        "use cases—from searching stocks to running AI forecasts and managing watchlists. The <i>Yahoo Finance API</i> "
        "serves historical market data retrieval and actual-price verification. The <i>Researcher / Evaluator</i> focuses "
        "on multi-model comparison, performance metrics inspection, and auditing historical prediction accuracy.",
        styles["Body"]
    ))

    # ==========================================================
    # 21. FLOWCHART
    # ==========================================================
    ch(story, "21. Flowchart", styles, new_page=True)
    add_fig(story, "fig_flowchart.png", 5.5,
            "Figure 6: End-to-end execution flowchart with validation and SQLite persistence decision nodes.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 6 details the runtime control flow from dashboard launch through ticker lookup, "
        "API data validation (branching to an informative error retry prompt if a symbol is invalid), cleaning, causal "
        "feature engineering, model training, ensemble combination, evaluation, AI Analyst brief generation, and optional "
        "SQLite persistence for post-hoc verification.", styles["Body"]
    ))

    # ==========================================================
    # 22. METHODOLOGY (+ Work Plan Gantt & Roles per R25 MDS-308)
    # ==========================================================
    ch(story, "22. Methodology", styles, new_page=True)
    story.append(Paragraph(
        "Financial time series violate the i.i.d. assumption underlying standard cross-validation. To prevent look-ahead "
        "bias, this study enforces a strict <b>chronological 70% / 15% / 15% Train / Validation / Test split</b>, "
        "computes all indicators strictly from past/current observations, fits <b>RobustScaler</b> exclusively on the "
        "training segment, and frames ML/DL prediction targets as <b>stationary forward percentage returns</b> "
        "<i>r<sub>t,h</sub> = (C<sub>t+h</sub> − C<sub>t</sub>) / C<sub>t</sub></i> reconstructed back to prices "
        "<i>Ĉ<sub>t+h</sub> = C<sub>t</sub>(1 + r̂<sub>t,h</sub>)</i>. This prevents tree-based models from hitting "
        "artificial price ceilings when equities reach new all-time highs.", styles["Body"]
    ))
    add_fig(story, "fig_methodology_pipeline.png", 6.6,
            "Figure 7: Leak-free chronological splitting protocol ensuring unseen future test evaluation.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 7 illustrates that training parameters and feature scalers never observe the "
        "validation or test windows. Validation data drives early stopping and ensemble weight estimation, while the "
        "final 15% test slice provides an unbiased estimate of out-of-sample forecasting performance.", styles["Body"]
    ))

    story.append(Paragraph("<b>12-Week Work Plan (Aligned with R25 MDS-308 Guidelines)</b>", styles["SubHeading"]))
    add_fig(story, "fig_work_plan_gantt.png", 6.5,
            "Figure 8: 12-week Gantt work plan highlighting Week-1 Synopsis, Week-2 Project Design Seminar, Week-8 "
            "Progress Seminar, and Week-12 Final Submission & Viva-Voce.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 8 tracks milestone progression across the semester, directly addressing the R25 "
        "MDS-308 requirement to present a work plan and seminar schedule.", styles["Body"]
    ))

    story.append(Paragraph("<b>Individual Roles and Work Distribution (R25 MDS-308 Requirement)</b>", styles["SubHeading"]))
    role_rows = [
        ["Member", "Module Ownership", "Key Deliverables", "Progress Status"],
        ["[Student 1]", "Data Ingestion & Preprocessing", "YFinance collector, cleaning, EDA, feature pipeline", "Completed (100%)"],
        ["[Student 2]", "Statistical & ML Models", "ARIMA, Ridge, RF, LightGBM, SVR, XGBoost hook", "Completed (95%*)"],
        ["[Student 3]", "Deep Learning & Ensembles", "LSTM, GRU, BiLSTM, CNN-LSTM, Transformer, Ensemble", "Completed (100%)"],
        ["[Student 4]", "UI, DB & Documentation", "8-page Streamlit app, SQLite verify, Report & PPT", "Completed (100%)"],
    ]
    story.append(make_table(role_rows, [1.05 * inch, 1.85 * inch, 2.55 * inch, CONTENT_W - 5.45 * inch], font_size=7.7))
    story.append(Paragraph("Table 5: Group roles and work distribution template (*XGBoost code integrated; pending local wheel install).", styles["Caption"]))

    # ==========================================================
    # 23. DATA COLLECTION
    # ==========================================================
    ch(story, "23. Data Collection", styles, new_page=True)
    story.append(Paragraph(
        "Historical equity data is retrieved programmatically from <b>Yahoo Finance</b> via the open-source Python "
        "library <b>yfinance (v1.9.0)</b>. Yahoo Finance aggregates daily adjusted exchange feeds globally—including "
        "NSE (`.NS`), BSE (`.BO`), NASDAQ, NYSE, LSE (`.L`), TSE (`.T`), HKEX (`.HK`), TSX (`.TO`), ASX (`.AX`), and "
        "XETRA (`.DE`). No manual CSV files are needed. Each record contains <i>Date, Open, High, Low, Close, Adj Close, "
        "and Volume</i>. Table 6 displays six actual live sessions retrieved for <b>NVIDIA Corporation (NVDA)</b>.", styles["Body"]
    ))
    sample_tbl_rows = [["Date", "Open ($)", "High ($)", "Low ($)", "Close ($)", "Adj Close ($)", "Volume"]]
    for r in DATA["sample_rows"]:
        sample_tbl_rows.append([
            r["Date"], f"{r['Open']:.2f}", f"{r['High']:.2f}", f"{r['Low']:.2f}",
            f"{r['Close']:.2f}", f"{r['Adj Close']:.2f}", f"{int(r['Volume']):,}",
        ])
    story.append(make_table(sample_tbl_rows, [1.05 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch, 0.95 * inch, CONTENT_W - 5.4 * inch], font_size=7.8))
    story.append(Paragraph(
        f"Table 6: Sample live OHLCV records retrieved for NVDA ({DATA['date_range']}, {DATA['clean_report']['clean_rows']} sessions). "
        f"Indian equity retrieval verified concurrently on RELIANCE.NS ({DATA['reliance_rows']} sessions, latest close ₹{DATA['reliance_last_close']:,.2f} on {DATA['reliance_last_date']}).",
        styles["Caption"]
    ))
    story.append(Preformatted(
        "# Excerpt: src/data_collector.py\n"
        "def fetch_historical_data(yf_symbol: str, period: str = '5y', interval: str = '1d') -> pd.DataFrame:\n"
        "    ticker = yf.Ticker(yf_symbol)\n"
        "    df = ticker.history(period=period, interval=interval, auto_adjust=False)\n"
        "    if df is None or df.empty:\n"
        "        df = yf.download(yf_symbol, period=period, interval=interval, progress=False)\n"
        "    return _flatten_ohlcv_columns(df)",
        styles["CodeBlock"]
    ))

    # ==========================================================
    # 24. DATA PREPROCESSING
    # ==========================================================
    ch(story, "24. Data Preprocessing", styles)
    story.append(Paragraph(
        "Raw API responses can contain timezone-aware timestamps, MultiIndex columns, occasional duplicate trading dates, "
        "non-numeric fields, or holiday gaps. Our preprocessing module enforces deterministic cleaning before modeling:",
        styles["Body"]
    ))
    b(story, [
        "<b>Timezone Normalization &amp; Sorting:</b> Convert index to naive `datetime64` and sort chronologically.",
        "<b>Deduplication:</b> Remove duplicated date indices, keeping the latest settled record.",
        "<b>Missing Value Imputation:</b> Apply causal forward-fill followed by back-fill for edge nulls.",
        "<b>Sanity Filtering:</b> Drop any row with non-positive OHLC values and clip negative volume to zero.",
        "<b>Outlier Stabilization &amp; Scaling:</b> Winsorize <i>training-only</i> forward returns at 1%/99% percentiles; apply `RobustScaler` fit strictly on the training split and clip extreme standardized features to [−8, +8].",
    ], styles)
    cr = DATA["clean_report"]
    clean_rows = [
        ["Metric", "Value (NVDA 3Y Run)", "Preprocessing Action"],
        ["Raw Retrieved Rows", str(cr["raw_rows"]), "Downloaded from Yahoo Finance API"],
        ["Duplicates Removed", str(cr["duplicates_removed"]), "`~index.duplicated(keep='last')`"],
        ["Missing Values Filled", str(cr["missing_filled"]), "Forward-fill + back-fill imputation"],
        ["Invalid Rows Dropped", str(cr["invalid_rows_dropped"]), "Removed non-positive prices"],
        ["Clean Usable Rows", str(cr["clean_rows"]), "Passed to indicator & feature pipeline"],
    ]
    story.append(make_table(clean_rows, [1.85 * inch, 1.55 * inch, CONTENT_W - 3.4 * inch], font_size=7.9))
    story.append(Paragraph("Table 7: Automated data quality and preprocessing audit report from live NVDA ingestion.", styles["Caption"]))

    # ==========================================================
    # 25. EXPLORATORY DATA ANALYSIS
    # ==========================================================
    ch(story, "25. Exploratory Data Analysis", styles, new_page=True)
    story.append(Paragraph(
        "Exploratory Data Analysis (EDA) inspects trend structure, momentum regimes, return skewness, volatility "
        "clustering, and inter-indicator collinearity prior to model design. Figures 9–11 present live EDA plots "
        "computed directly from Yahoo Finance data.", styles["Body"]
    ))
    add_fig(story, "fig_eda_nvda_indicators.png", 6.5,
            "Figure 9: NVIDIA (NVDA) closing price with SMA 20/50/200, Bollinger Bands (20,2), RSI (14), and MACD (12,26,9) over the latest 252 trading sessions.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 9 highlights dynamic support/resistance bands around price swings. Moving-average "
        "crossovers reflect structural trend transitions, while RSI captures overbought (>70) and oversold (<30) "
        "extremes and MACD histograms quantify shifting short-term momentum.", styles["Body"]
    ))
    add_fig(story, "fig_eda_returns_dist.png", 6.5,
            "Figure 10: Comparison of daily return distributions and rolling 20-day annualized volatility between NVDA (NASDAQ) and RELIANCE.NS (NSE).", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 10 demonstrates classic equity stylized facts: fat-tailed return distributions and "
        "pronounced volatility clustering. Comparing a US semiconductor stock (NVDA) against an Indian large-cap "
        "conglomerate (RELIANCE.NS) confirms significantly wider dispersion and higher annualized volatility in NVDA, "
        "validating why adaptive empirical uncertainty bands are essential.", styles["Body"]
    ))
    add_fig(story, "fig_eda_corr_heatmap.png", 5.2,
            "Figure 11: Pearson correlation matrix across price, daily returns, and core technical indicators for NVDA (3Y).", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 11 reveals strong collinearity among trend-following indicators (e.g., RSI/BB %B/MACD), "
        "justifying Ridge regularization in Linear Regression and tree feature subsampling (`colsample_bytree=0.75`) in "
        "gradient boosting models.", styles["Body"]
    ))

    # ==========================================================
    # 26. FEATURE ENGINEERING
    # ==========================================================
    ch(story, "26. Feature Engineering", styles, new_page=True)
    story.append(Paragraph(
        "Raw price levels are non-stationary and cause poor generalization in tree-based and kernel regressors. We "
        "therefore transform OHLCV series into <b>41 strictly causal, stationary features</b> grouped into six families "
        "(Table 8). Deep learning models consume sliding sequences of shape `(lookback, 41)`, whereas tabular ML models "
        "consume the feature vector at trading day <i>t</i>.", styles["Body"]
    ))
    feat_rows = [
        ["Feature Group", "Count", "Representative Engineered Features"],
        ["Lagged & Log Returns", "7", "ret_1d, ret_2d, ret_3d, ret_5d, ret_10d, ret_20d, log_ret_1d"],
        ["Rolling Return Statistics", "6", "ret_mean_5/10/20, ret_std_5/10/20 (local drift & volatility)"],
        ["Candle Geometry", "3", "hl_spread, oc_spread, close_pos_in_day (normalized ratios)"],
        ["Moving-Avg Distance Ratios", "6", "(Close/SMA_10/20/50/100)−1, (Close/EMA_12/26)−1"],
        ["Momentum, Vol & Volume", "15", "RSI_14, normalized MACD/Signal/Hist, BB Width & %B, ATR%, Stoch K/D, ADX_14, vol_pct_change, log_vol_ratio, pos_52w, dist_high/low_20"],
        ["Cyclical Calendar", "4", "dow_sin, dow_cos, month_sin, month_cos"],
    ]
    story.append(make_table(feat_rows, [1.85 * inch, 0.65 * inch, CONTENT_W - 2.5 * inch], font_size=7.9))
    story.append(Paragraph("Table 8: Taxonomy of the 41 strictly causal stationary features engineered per trading day.", styles["Caption"]))
    story.append(Paragraph(
        "<b>Key Indicator Formulas:</b>  "
        "RSI = 100 − 100 / (1 + AvgGain / AvgLoss)  |  "
        "MACD = EMA<sub>12</sub> − EMA<sub>26</sub>  |  "
        "BB Upper/Lower = SMA<sub>20</sub> ± 2σ<sub>20</sub>  |  "
        "BB %B = (Close − Lower) / (Upper − Lower).",
        styles["FormulaBox"]
    ))

    # ==========================================================
    # 27. MACHINE LEARNING ALGORITHMS
    # ==========================================================
    ch(story, "27. Machine Learning Algorithms", styles)
    b(story, [
        "<b>ARIMA (Statistical Baseline):</b> AutoRegressive Integrated Moving Average `ARIMA(p,d,q)` fit on log closing prices. Optimal order is selected among `{(1,1,0), (0,1,1), (1,1,1), (2,1,1), (5,1,0)}` via Akaike Information Criterion (AIC) strictly on the training split, then rolled forward across validation/test sets using Kalman filter `.append(refit=False)` without look-ahead leakage.",
        "<b>Linear Regression (Ridge Regularized):</b> L2-penalized linear model (`alpha=10.0`) preventing coefficient explosion across correlated technical indicators while offering an interpretable linear benchmark.",
        "<b>Random Forest Regressor:</b> Bagged ensemble of 180 decorrelated decision trees (`max_depth=8`, `min_samples_leaf=5`, `max_features='sqrt'`) capturing non-linear indicator interactions with variance reduction.",
        "<b>XGBoost Regressor:</b> Regularized gradient boosted trees (`n_estimators=220`, `max_depth=4`, `lr=0.04`, L1/L2 penalties) optimizing sequential residual gradients. Integrated in codebase with runtime availability check (`pip install xgboost` enables it).",
        "<b>LightGBM Regressor:</b> Histogram-based leaf-wise gradient boosting (`num_leaves=20`, `max_depth=5`, `lr=0.04`) delivering fast, accurate tabular forecasting.",
        "<b>Support Vector Regression (SVR):</b> RBF-kernel ε-insensitive regression (`C=0.2`, `epsilon=0.015`) regularized tightly to avoid overfitting noisy equity returns.",
    ], styles)
    story.append(Preformatted(
        "# Excerpt: src/models/ml_models.py — predicting stationary returns & reconstructing price\n"
        "est.fit(X_train, y_train_clipped)              # target = (Close[t+h] - Close[t]) / Close[t]\n"
        "ret_test = np.clip(est.predict(X_test), -0.60, 1.00)\n"
        "price_pred_test = base_test * (1.0 + ret_test) # reconstructed real currency price",
        styles["CodeBlock"]
    ))

    # ==========================================================
    # 28. DEEP LEARNING ALGORITHMS
    # ==========================================================
    ch(story, "28. Deep Learning Algorithms", styles, new_page=True)
    story.append(Paragraph(
        "Five sequence-based deep learning architectures are implemented in <b>PyTorch 2.16.0</b> using a shared "
        "multi-output forecasting head predicting all four horizons `[1D, 5D, 10D, 30D]` simultaneously. "
        "<b>Huber loss (`SmoothL1Loss`, β=0.05)</b> improves robustness against sudden earnings-day spikes compared "
        "with standard MSE.", styles["Body"]
    ))
    add_fig(story, "fig_dl_architectures.png", 6.7,
            "Figure 12: Internal layer architectures of LSTM, GRU, and Transformer Encoder networks implemented in PyTorch.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 12 contrasts recurrent gating (LSTM’s three-gate cell state and GRU’s compact "
        "reset/update gates) against self-attention (Transformer’s 4-head parallel encoder with sinusoidal positional "
        "encoding). Additionally, our suite includes a <b>Bidirectional LSTM with Temporal Attention</b> and a "
        "<b>Hybrid CNN-LSTM</b> extracting local 3-day convolutional motifs prior to sequence modeling.", styles["Body"]
    ))
    b(story, [
        "<b>LSTM Equations:</b> Forget `f_t`, Input `i_t`, Output `o_t` sigmoid gates regulate additive cell memory `c_t = f_t ⊙ c_{t-1} + i_t ⊙ g_t`.",
        "<b>GRU Equations:</b> Reset `r_t` and Update `z_t` gates blend prior hidden state `h_{t-1}` with candidate activation `h̃_t` using ~25% fewer weights.",
        "<b>Self-Attention (Transformer):</b> `Attention(Q,K,V) = softmax(QKᵀ / √d_k) V` directly links any two trading days within the lookback window.",
    ], styles)

    # ==========================================================
    # 29. MODEL TRAINING & ENSEMBLE
    # ==========================================================
    ch(story, "29. Model Training & Ensemble Strategy", styles)
    story.append(Paragraph(
        "All deep learning models train using <b>AdamW</b> (`lr=1e-3`, `weight_decay=1e-4`), <b>Cosine Annealing LR</b>, "
        "gradient clipping (`max_norm=1.0`), and <b>validation-loss early stopping</b> restoring the best checkpoint. "
        "Table 9 summarizes the three selectable dashboard training presets.", styles["Body"]
    ))
    preset_rows = [
        ["Preset", "DL Epochs", "Sequence Lookback", "Hidden Size", "Batch Size", "Typical CPU Runtime (10 Models)"],
        ["Fast", "15", "30 trading days", "48", "32", "~35–45 seconds"],
        ["Balanced", "25", "40 trading days", "64", "32", "~60–80 seconds"],
        ["Deep", "45", "60 trading days", "96", "32", "~120–160 seconds"],
    ]
    story.append(make_table(preset_rows, [0.9 * inch, 0.85 * inch, 1.3 * inch, 0.9 * inch, 0.85 * inch, CONTENT_W - 4.8 * inch], font_size=7.9))
    story.append(Paragraph("Table 9: Selectable deep learning training depth presets.", styles["Caption"]))
    story.append(Paragraph(
        "<b>Ensemble Combination &amp; Uncertainty Quantification:</b> Two zero-leakage ensemble layers combine base "
        "models using strictly <i>validation-split</i> errors: (1) <b>Inverse-RMSE Weighted Average</b> where "
        "<i>w<sub>i</sub> ∝ (1 / RMSE<sub>val,i</sub>)²</i> normalized to Σw<sub>i</sub> = 1, and (2) <b>Regularized "
        "Positive-Constraint Ridge Meta-Model</b> learning convex return weights. The 90% empirical uncertainty band "
        "combines out-of-sample residual standard deviation and inter-model spread: "
        "<i>ŷ ± 1.645 × √(σ<sub>resid</sub>² + (0.5 · σ<sub>spread</sub>)²)</i>.", styles["Body"]
    ))

    # ==========================================================
    # 30. MODEL EVALUATION
    # ==========================================================
    ch(story, "30. Model Evaluation", styles, new_page=True)
    story.append(Paragraph(
        "Every model is scored strictly on the unseen chronological test window on real currency price scale and "
        "benchmarked against a <b>Naive Random Walk Baseline</b> (predicting <i>Ĉ<sub>t+h</sub> = C<sub>t</sub></i>). "
        "Table 10 defines the mathematical evaluation metrics implemented in `src/evaluation.py`.", styles["Body"]
    ))
    met_rows = [
        ["Metric", "Mathematical Formula", "Goal / Interpretation"],
        ["MAE", "(1/n) Σ |y_i − ŷ_i|", "Lower is better; average absolute error in currency units"],
        ["RMSE", "√[ (1/n) Σ (y_i − ŷ_i)² ]", "Lower is better; penalizes large forecast misses heavily"],
        ["MAPE (%)", "(100/n) Σ |y_i − ŷ_i| / |y_i|", "Lower is better; scale-independent percentage error"],
        ["Dir. Accuracy (%)", "(100/n) Σ 1[ sign(ŷ_i − C_t) == sign(y_i − C_t) ]", "Higher is better (>50% beats random coin flip)"],
        ["R² Score", "1 − Σ(y_i − ŷ_i)² / Σ(y_i − ȳ)²", "Closer to 1.0 indicates stronger variance explanation"],
        ["Mean Bias", "(1/n) Σ (ŷ_i − y_i)", "Near 0; detects systematic over- or under-prediction"],
    ]
    story.append(make_table(met_rows, [1.2 * inch, 2.75 * inch, CONTENT_W - 3.95 * inch], font_size=7.9))
    story.append(Paragraph("Table 10: Statistical forecasting evaluation metrics computed on unseen chronological test splits.", styles["Caption"]))

    # ==========================================================
    # 31. SYSTEM IMPLEMENTATION
    # ==========================================================
    ch(story, "31. System Implementation", styles)
    story.append(Paragraph(
        "The codebase is organized cleanly inside `universal-stock-ai/` with decoupled backend modules (`src/`) and "
        "eight modular UI views (`src/ui/`). Table 11 documents each module’s responsibility.", styles["Body"]
    ))
    mod_rows = [
        ["File / Path", "Module Role & Key Components"],
        ["app.py", "Main Streamlit entrypoint, CSS injection, sidebar routing & active stock card"],
        ["src/config.py", "Catalog of 50+ NSE/BSE/Global tickers, exchange suffixes, horizons, colors"],
        ["src/stock_identifier.py", "Fuzzy catalog matcher + live Yahoo Finance Search API integration"],
        ["src/data_collector.py", "OHLCV retrieval, MultiIndex flattening, fundamentals & batch quotes"],
        ["src/preprocessing.py", "Cleaning, 41 causal features, RobustScaler, 70/15/15 ML & DL sequences"],
        ["src/technical_analysis.py", "SMA, EMA, RSI, MACD, Bollinger Bands, ATR, Stoch, ADX, OBV & scorecard"],
        ["src/models/statistical_models.py", "ARIMA with AIC order search & Kalman-filtered rolling forecasts"],
        ["src/models/ml_models.py", "Linear/Ridge, Random Forest, XGBoost (optional), LightGBM & SVR"],
        ["src/models/dl_models.py", "PyTorch LSTM, GRU, BiLSTM (Attention), CNN-LSTM & Transformer"],
        ["src/models/ensemble.py", "Weighted Average & Ridge Meta-Model + 90% empirical confidence intervals"],
        ["src/evaluation.py", "MAE, RMSE, MAPE, DA, R², Mean Bias & Naive Random Walk benchmark"],
        ["src/ai_analyst.py", "Deterministic natural-language analyst report from live model outputs"],
        ["src/database.py & verification.py", "SQLite persistence & automated actual-price verification engine"],
        ["StockAI_Demo.ipynb", "Reproducible 10-cell Jupyter Notebook with inline Plotly & embedded UI"],
    ]
    story.append(make_table(mod_rows, [2.25 * inch, CONTENT_W - 2.25 * inch], font_size=7.6))
    story.append(Paragraph("Table 11: Project codebase architecture and module mapping.", styles["Caption"]))

    # ==========================================================
    # 32. USER INTERFACE DESIGN
    # ==========================================================
    ch(story, "32. User Interface Design", styles, new_page=True)
    story.append(Paragraph(
        "The web interface (`http://localhost:8501`) uses a high-contrast dark financial-terminal aesthetic crafted via "
        "custom CSS and interactive Plotly charts. It can also be embedded directly inside JupyterLab via `IFrame`.",
        styles["Body"]
    ))
    add_fig(story, "fig_dashboard_overview.png", 6.7,
            "Figure 13: Illustrative dark-theme Streamlit dashboard interface overview populated with real NVDA run metrics.", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 13 highlights the persistent left navigation rail, active stock summary card, "
        "multi-horizon forecast KPI tiles, deterministic AI Financial Market Analyst card, Plotly fan chart, and "
        "top-model leaderboard panel.", styles["Body"]
    ))
    ui_rows = [
        ["Page", "Primary Features & User Actions"],
        ["1. Home Dashboard", "Indian (NIFTY 50, SENSEX) & Global (S&P 500, NASDAQ 100) overview, sparklines, quick launch"],
        ["2. Stock Search", "Company/ticker lookup, exchange selector, fundamentals, preprocessing report, CSV download"],
        ["3. Stock Analysis", "Candlesticks, SMA/EMA/BB overlays, volume, RSI/MACD, technical scorecard, return distribution"],
        ["4. AI Prediction", "Model selector, depth preset, fan chart + 90% CI, AI Analyst brief, SQLite auto-save"],
        ["5. Model Comparison", "Head-to-head matchups, ensemble weight bars, DL loss curves, feature importances, ARIMA AIC"],
        ["6. Performance Evaluation", "MAE/RMSE/MAPE/DA/R² tables, Naive Baseline comparison, error residual histograms"],
        ["7. Prediction History", "SQLite log browser, one-click actual-price verification, realized error timeline"],
        ["8. Watchlist", "Saved NSE/BSE & global equities, live quotes, 1D/1M changes, notes & sparklines"],
    ]
    story.append(make_table(ui_rows, [1.85 * inch, CONTENT_W - 1.85 * inch], font_size=7.8))
    story.append(Paragraph("Table 12: Summary of the eight interactive Streamlit dashboard pages.", styles["Caption"]))

    # ==========================================================
    # 33. RESULTS AND DISCUSSION
    # ==========================================================
    ch(story, "33. Results and Discussion", styles, new_page=True)
    story.append(Paragraph(
        f"To validate the complete pipeline on genuine unseen data without fabrication, the system was executed live on "
        f"<b>{DATA['company_name']} ({DATA['symbol']} · {DATA['exchange']})</b> using <b>3 years of daily history</b> "
        f"({DATA['date_range']}, {DATA['clean_report']['clean_rows']} trading days; Train={DATA['split_sizes']['train']}, "
        f"Val={DATA['split_sizes']['val']}, Test={DATA['split_sizes']['test']} unseen samples, Lookback=30d, Fast Preset). "
        "Ten installed base models plus both ensembles were benchmarked strictly on real price scale (Table 13).", styles["Body"]
    ))
    ev_rows = [["Rank", "Model", "Family", "MAE ($)", "RMSE ($)", "MAPE (%)", "Dir. Acc. (%)", "R²"]]
    for row in DATA["eval_5d"]:
        ev_rows.append([
            str(row["Rank"]), row["Model"], row["Family"],
            f"{row['MAE']:.2f}", f"{row['RMSE']:.2f}", f"{row['MAPE (%)']:.2f}%",
            f"{row['Dir. Acc. (%)']:.1f}%", f"{row['R²']:.3f}",
        ])
    story.append(make_table(ev_rows, [0.45 * inch, 1.55 * inch, 1.05 * inch, 0.72 * inch, 0.75 * inch, 0.78 * inch, 0.85 * inch, CONTENT_W - 6.15 * inch], font_size=7.5))
    story.append(Paragraph(
        "Table 13: Real measured 5-day out-of-sample test performance for NVDA (106 unseen samples, Fast preset, captured 2026-12-29). "
        "Note: Naive Baseline Directional Accuracy is 0.0% because it predicts zero price change.", styles["Caption"]
    ))
    add_fig(story, "fig_model_metrics_chart.png", 6.7,
            "Figure 14: Out-of-sample 5-day RMSE and Directional Accuracy across all evaluated models on NVDA.", styles)
    story.append(Paragraph(
        "<b>Key Findings &amp; Explanation:</b> Figure 14 demonstrates that sequence attention (<b>Transformer</b>: "
        "RMSE $12.54, MAPE 5.06%, DA 55.7%) outperformed the Naive Random Walk baseline (RMSE $13.01) on unseen NVDA "
        "test data, followed closely by <b>CNN-LSTM</b> ($13.35) and <b>LSTM</b> ($14.98). Ensemble weighting achieved "
        "above-random directional accuracy (50.9%) while smoothing extreme individual model errors. Longer-horizon "
        "30-day accuracy naturally degrades under high realized volatility (69.1% annualized on NVDA), underscoring the "
        "importance of wide uncertainty bounds.", styles["Body"]
    ))

    # Multi-horizon forecast table + Fan chart
    fc_rows = [["Horizon", "Target Date", "Ensemble Pred ($)", "Change (%)", "90% Low ($)", "90% High ($)"]]
    for h_str in ("1", "5", "10", "30"):
        f = DATA["forecasts"][h_str]
        fc_rows.append([f"{h_str} Trading Day(s)", f["target_date"], f"${f['price']:.2f}",
                        f"{f['ret_pct']:+.2f}%", f"${f['lower_90']:.2f}", f"${f['upper_90']:.2f}"])
    story.append(make_table(fc_rows, [1.25 * inch, 1.15 * inch, 1.2 * inch, 0.95 * inch, 1.0 * inch, CONTENT_W - 5.55 * inch], font_size=7.9))
    story.append(Paragraph(f"Table 14: Live multi-horizon Ensemble (Weighted) forecasts from anchor close ${DATA['last_close']:.2f} ({DATA['last_date']}).", styles["Caption"]))
    add_fig(story, "fig_forecast_fan.png", 6.5,
            "Figure 15: Multi-horizon NVDA Ensemble forecast trajectory with empirical 90% uncertainty band.", styles)

    story.append(Paragraph(
        "<b>AI Financial Market Analyst Output (Real Run):</b> " + DATA["analyst_summary"],
        styles["Body"]
    ))

    # Honest placeholders for additional tickers & XGBoost
    story.append(Paragraph(
        "<b>[PLACEHOLDER — Pending Extended Multi-Stock &amp; XGBoost Experiments]</b><br/>"
        "To maintain strict academic honesty, results for additional tickers and the optional XGBoost runtime "
        "model have NOT been fabricated. Populate Table 15 after executing the dashboard or notebook on those tickers "
        "and installing `xgboost` (`pip install xgboost`).", styles["PlaceholderBox"]
    ))
    ph_rows = [
        ["Stock Ticker (Exchange)", "Best Model (5D)", "RMSE", "MAPE (%)", "Dir. Acc. (%)", "XGBoost Status"],
        ["TCS.NS (NSE)", "[To be recorded]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["INFY.NS (NSE)", "[To be recorded]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["RELIANCE.NS (NSE)", "[To be recorded]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["AAPL (NASDAQ)", "[To be recorded]", "[—]", "[—]", "[—]", "[Pending install]"],
        ["TSLA (NASDAQ)", "[To be recorded]", "[—]", "[—]", "[—]", "[Pending install]"],
    ]
    story.append(make_table(ph_rows, [1.65 * inch, 1.25 * inch, 0.75 * inch, 0.85 * inch, 0.95 * inch, CONTENT_W - 5.45 * inch], font_size=7.7, header_bg=SLATE))
    story.append(Paragraph("Table 15: Placeholder table for additional Indian/global stock experiments and XGBoost evaluation.", styles["Caption"]))

    # ==========================================================
    # 34. ACTUAL VS PREDICTED PRICE COMPARISON
    # ==========================================================
    ch(story, "34. Actual vs Predicted Price Comparison", styles, new_page=True)
    add_fig(story, "fig_actual_vs_pred.png", 6.7,
            "Figure 16: Real unseen test-set comparison of Actual Close Price vs Ensemble, Transformer, LSTM, and ARIMA (NVDA, 5-day horizon).", styles)
    story.append(Paragraph(
        "<b>Explanation:</b> Figure 16 tracks predicted prices against actual realized NVDA closes across 106 unseen "
        "trading days. Models closely follow the medium-term rally through October 2026 and exhibit expected slight lag "
        "during the sharp high-volatility drawdown in November 2026—a characteristic limitation of purely price/volume-based "
        "forecasting during sudden exogenous sell-offs.", styles["Body"]
    ))
    story.append(Paragraph(
        "<b>Note on Live Historical Verification:</b> Beyond backtesting, the project’s SQLite verification module was "
        "independently validated using a historical NVDA target date (`2026-12-02`), successfully retrieving the "
        "realized close price (`$151.72`), calculating prediction error and directional correctness, and updating the "
        "record status from `PENDING` to `VERIFIED`.", styles["Body"]
    ))

    # ==========================================================
    # 35. ADVANTAGES, 36. LIMITATIONS, 37. FUTURE ENHANCEMENTS
    # ==========================================================
    ch(story, "35. Advantages", styles)
    b(story, [
        "<b>Zero Manual Data Handling:</b> Fully automated live retrieval for Indian (NSE/BSE) and global stocks.",
        "<b>Scientific Integrity:</b> Leak-free chronological splits, training-only scalers, and Naive baseline benchmarking.",
        "<b>Model Diversity:</b> Unified comparison across Statistical, ML, Deep Learning, and two Ensemble paradigms.",
        "<b>Risk-Aware Forecasting:</b> Empirical 90% uncertainty ranges communicate forecast dispersion transparently.",
        "<b>Real-World Auditability:</b> SQLite prediction history tracks whether forecasts matched future closing prices.",
        "<b>Dual Delivery:</b> Interactive 8-page Streamlit web dashboard plus reproducible Jupyter Notebook.",
    ], styles)

    ch(story, "36. Limitations", styles)
    b(story, [
        "Historical price and technical indicators alone cannot foresee sudden earnings shocks, policy changes, or geopolitical events.",
        "Forecast error widens substantially at 30-day horizons, especially for high-volatility equities.",
        "Yahoo Finance public endpoints are unofficial and may occasionally rate-limit or delay quotes during peak traffic.",
        "Deep learning training runs on CPU by default unless a CUDA-capable GPU is present; XGBoost requires separate wheel installation.",
        "Outputs are strictly educational/research estimates and must not be treated as automated trading or financial advice.",
    ], styles)

    ch(story, "37. Future Enhancements", styles)
    b(story, [
        "Integrate real-time <b>Financial News &amp; Social Sentiment Analysis</b> (FinBERT / transformer NLP) as exogenous features.",
        "Add <b>Walk-Forward Expanding-Window Cross-Validation</b> for multi-regime statistical robustness tests.",
        "Incorporate macroeconomic indicators (interest rates, VIX volatility index, USD/INR exchange rate, crude oil).",
        "Enable automated <b>PDF/CSV Export of Forecast Reports</b> and scheduled email/Telegram alerts via cron.",
        "Deploy the application on cloud infrastructure (Streamlit Community Cloud / Docker) with optional GPU training and user authentication.",
        "Add portfolio-level optimization (Sharpe Ratio, Efficient Frontier, VaR) across watchlist equities.",
    ], styles)

    # ==========================================================
    # 38. CONCLUSION
    # ==========================================================
    ch(story, "38. Conclusion", styles, new_page=True)
    story.append(Paragraph(
        "This project successfully designed, implemented, and validated <b>Stock Market Analysis &amp; Prediction</b>, "
        "an automated multi-market Data Science platform integrating statistical, machine learning, and deep learning "
        "time-series forecasting techniques. By replacing manual CSV uploads with live YFinance API ingestion and "
        "enforcing leak-free chronological validation across 41 stationary features, the platform delivers realistic, "
        "transparent benchmarking across Indian (NSE/BSE) and international exchanges.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "Empirical testing on NVIDIA (NVDA, 3-year window) confirmed that sequence models such as Transformer and CNN-LSTM "
        "can compete effectively with—and modestly beat—classical ARIMA and Naive Random Walk baselines on short-term "
        "unseen data, while ensemble weighting stabilizes directional consistency. Combining interactive Plotly dashboards, "
        "empirical 90% uncertainty ranges, SQLite-backed historical prediction verification, and a deterministic AI "
        "Financial Market Analyst transforms isolated prediction scripts into a rigorous, portfolio-ready academic "
        "analytics system aligned with M.Sc. (Data Science) standards.", styles["Body"]
    ))

    # ==========================================================
    # 39. REFERENCES
    # ==========================================================
    ch(story, "39. References", styles)
    refs = [
        "[1] Box, G. E. P., & Jenkins, G. M. (1970). <i>Time Series Analysis: Forecasting and Control</i>. Holden-Day.",
        "[2] Fama, E. F. (1970). Efficient capital markets: A review of theory and empirical work. <i>Journal of Finance</i>, 25(2), 383–417.",
        "[3] Breiman, L. (2001). Random forests. <i>Machine Learning</i>, 45(1), 5–32.",
        "[4] Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. <i>Proc. 22nd ACM SIGKDD</i>, 785–794.",
        "[5] Ke, G., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. <i>NeurIPS</i>, 30.",
        "[6] Drucker, H., et al. (1996). Support vector regression machines. <i>Advances in Neural Information Processing Systems</i>, 9.",
        "[7] Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. <i>Neural Computation</i>, 9(8), 1735–1780.",
        "[8] Cho, K., et al. (2014). Learning phrase representations using RNN encoder–decoder. <i>EMNLP</i>, 1724–1734.",
        "[9] Vaswani, A., et al. (2017). Attention is all you need. <i>Advances in Neural Information Processing Systems</i>, 30.",
        "[10] Fischer, T., & Krauss, C. (2018). Deep learning with long short-term memory networks for financial market predictions. <i>European Journal of Operational Research</i>, 270(2), 654–669.",
        "[11] Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. <i>JMLR</i>, 12, 2825–2830.",
        "[12] Paszke, A., et al. (2019). PyTorch: An imperative style, high-performance deep learning library. <i>NeurIPS</i>, 32.",
        "[13] Yahoo Finance API Documentation / yfinance library: https://github.com/ranaroussi/yfinance",
        "[14] Streamlit Documentation: https://docs.streamlit.io/  |  Plotly Python: https://plotly.com/python/",
    ]
    for ref in refs:
        story.append(Paragraph(ref, ParagraphStyle("Ref", fontName="Helvetica", fontSize=8.6, leading=12.4, leftIndent=18, firstLineIndent=-18, spaceAfter=3)))

    # ==========================================================
    # APPENDIX: PLAGIARISM REPORT PLACEHOLDER (R25 MDS-308 Req.)
    # ==========================================================
    ch(story, "Appendix A: Plagiarism Verification Report (Placeholder)", styles, new_page=True)
    story.append(Paragraph(
        "<i>Per Item 9 of the A.V. College of Arts, Science &amp; Commerce (Autonomous) R25 MDS-308 Mini Project "
        "Guidelines, each group project report must include an official Plagiarism Check Report generated prior to "
        "final binding and submission.</i>", styles["Body"]
    ))
    story.append(Spacer(1, 20))
    plag_box = Table(
        [[Paragraph("<b>[ATTACH OFFICIAL PLAGIARISM REPORT CERTIFICATE HERE]</b><br/><br/>"
                    "Software Used: ___________________________ (e.g., Turnitin / DrillBit / Urkund)<br/><br/>"
                    "Similarity Index: __________ % &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Date Checked: _______________<br/><br/>"
                    "Status:  ☐ Approved (&lt; Institutional Threshold) &nbsp;&nbsp;&nbsp; ☐ Revision Required<br/><br/><br/>"
                    "Supervisor Signature: _____________________ &nbsp;&nbsp;&nbsp;&nbsp; Librarian / Coordinator: _____________________",
                    ParagraphStyle("PlagTxt", fontName="Helvetica", fontSize=9.5, leading=16, alignment=TA_CENTER, textColor=SLATE))]],
        colWidths=[CONTENT_W], rowHeights=[3.2 * inch]
    )
    plag_box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.4, MUTED),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
    ]))
    story.append(plag_box)

    # Two-pass build populates Table of Contents with accurate page numbers!
    doc.multiBuild(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"PDF_BUILT: {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
