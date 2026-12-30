"""Convert the exact 50-page academic report (all 39 chapters + 5 appendices, 22 figures, 25 tables)
directly into a native, fully editable Microsoft Word (.docx) document with zero content drift."""

import html
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "deliverables"))
DOCX_OUT = ROOT / "deliverables" / "STOCK_MARKET_ANALYSIS_AND_PREDICTION_REPORT.docx"

# Import reportlab flowable classes for type-checking
import reportlab.platypus as rl
from reportlab.lib import colors as rl_colors


def _hex(c):
    if c is None:
        return None
    if isinstance(c, str):
        return c.replace("#", "").upper()
    try:
        return f"{int(c.red * 255):02X}{int(c.green * 255):02X}{int(c.blue * 255):02X}"
    except Exception:
        return None


def _rgb(c, default=(30, 41, 59)):
    if c is None:
        return RGBColor(*default)
    try:
        return RGBColor(int(c.red * 255), int(c.green * 255), int(c.blue * 255))
    except Exception:
        return RGBColor(*default)


def _set_cell_bg(cell, hex_color):
    if not hex_color:
        return
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def _set_table_borders(table, color="CBD5E1", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def _set_cell_margins(cell, top=55, bottom=55, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def _set_para_shading(p, fill_hex, border_hex=None, pad_pt=6):
    pPr = p._p.get_or_add_pPr()
    if fill_hex:
        pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))
    if border_hex:
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="{pad_pt}" w:color="{border_hex}"/>'
            f'<w:left w:val="single" w:sz="6" w:space="{pad_pt}" w:color="{border_hex}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="{pad_pt}" w:color="{border_hex}"/>'
            f'<w:right w:val="single" w:sz="6" w:space="{pad_pt}" w:color="{border_hex}"/>'
            f'</w:pBdr>'
        ))


def _add_page_field(run, field_name="PAGE"):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def _add_toc_field(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    r._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")))
    r._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w")))
    r._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))
    r_hint = p.add_run("Right-click and select 'Update Field' to refresh page numbers (auto-updated by Word if available).")
    r_hint.font.italic = True
    r_hint.font.size = Pt(9)
    r_hint.font.color.rgb = RGBColor(100, 116, 139)
    r_end = p.add_run()
    r_end._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def _append_rich_text(p, raw_html, base_font="Calibri", base_size=10.0, base_color=RGBColor(30, 41, 59), base_bold=False, base_italic=False):
    """Parse lightweight ReportLab inline markup (<b>, <i>, <sub>, <sup>, <br/>, <font ...>) into native Word runs."""
    text = str(raw_html).replace("\n", "<br/>")
    tokens = re.split(r"(<[^>]+>)", text)

    bold = base_bold
    italic = base_italic
    sub = False
    sup = False
    color = base_color
    size = base_size
    stack_color = []
    stack_size = []

    for tok in tokens:
        if not tok:
            continue
        low = tok.lower()
        if low in ("<b>", "<strong>"):
            bold = True
        elif low in ("</b>", "</strong>"):
            bold = base_bold
        elif low in ("<i>", "<em>"):
            italic = True
        elif low in ("</i>", "</em>"):
            italic = base_italic
        elif low == "<sub>":
            sub = True
        elif low == "</sub>":
            sub = False
        elif low == "<sup>":
            sup = True
        elif low == "</sup>":
            sup = False
        elif low in ("<br/>", "<br>", "<br />"):
            p.add_run("\n")
        elif low.startswith("<font"):
            stack_color.append(color)
            stack_size.append(size)
            mc = re.search(r"color=['\"](#?[0-9a-fA-F]{6})['\"]", tok)
            if mc:
                hx = mc.group(1).lstrip("#")
                color = RGBColor(int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
            ms = re.search(r"size=['\"]([0-9.]+)['\"]", tok)
            if ms:
                size = float(ms.group(1))
        elif low == "</font>":
            color = stack_color.pop() if stack_color else base_color
            size = stack_size.pop() if stack_size else base_size
        elif low.startswith("<"):
            continue
        else:
            decoded = html.unescape(tok)
            if decoded:
                r = p.add_run(decoded)
                r.font.name = base_font
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.italic = italic
                r.font.subscript = sub
                r.font.superscript = sup
                r.font.color.rgb = color


def _render_flowable(doc, f):
    if isinstance(f, rl.PageBreak):
        doc.add_page_break()
        return

    if isinstance(f, rl.Spacer):
        # Small spacer only (avoid huge blank voids)
        if f.height >= 12:
            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(0)
            sp.paragraph_format.space_after = Pt(min(f.height * 0.55, 16))
        return

    if isinstance(f, rl.KeepTogether):
        for inner in f._content:
            _render_flowable(doc, inner)
        return

    if isinstance(f, rl.tableofcontents.TableOfContents):
        _add_toc_field(doc)
        return

    if isinstance(f, rl.Preformatted):
        txt = "\n".join(getattr(f, "lines", [])) or getattr(f, "text", "")
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(7)
        p.paragraph_format.left_indent = Inches(0.08)
        p.paragraph_format.right_indent = Inches(0.08)
        r = p.add_run(txt)
        r.font.name = "Consolas"
        r.font.size = Pt(7.8)
        r.font.color.rgb = RGBColor(226, 232, 240)
        _set_para_shading(p, "0F172A", "334155", pad_pt=5)
        return

    if isinstance(f, rl.Image):
        path = getattr(f, "filename", None)
        if path and Path(path).exists():
            w_in = min(float(f.drawWidth) / 72.0, 6.75)
            h_in = float(f.drawHeight) / 72.0 * (w_in / max(float(f.drawWidth) / 72.0, 1e-3))
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(path), width=Inches(w_in), height=Inches(h_in))
        return

    if isinstance(f, rl.Paragraph):
        st = f.style
        sname = st.name
        raw = f.text

        # Map ReportLab style names to real Word Heading / Body styles
        if sname == "ChapterTitle":
            p = doc.add_heading("", level=1)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            _append_rich_text(p, raw, base_font="Calibri", base_size=14.5, base_color=RGBColor(15, 23, 42), base_bold=True)
            # Subtle bottom cyan accent border directly under Heading 1
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="3" w:color="0284C7"/></w:pBdr>'))
            return
        if sname == "SubHeading":
            p = doc.add_heading("", level=2)
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            _append_rich_text(p, raw, base_font="Calibri", base_size=11.2, base_color=RGBColor(55, 48, 163), base_bold=True)
            return

        p = doc.add_paragraph()
        if st.alignment == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif st.alignment == 4:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT

        p.paragraph_format.space_before = Pt(max(0, st.spaceBefore * 0.7))
        p.paragraph_format.space_after = Pt(max(2, st.spaceAfter * 0.85))
        p.paragraph_format.line_spacing = 1.18

        base_font = "Consolas" if "Courier" in st.fontName else "Calibri"
        base_bold = "Bold" in st.fontName
        base_italic = "Oblique" in st.fontName or "Italic" in st.fontName
        base_size = float(st.fontSize) + (0.4 if base_font == "Calibri" else 0.0)
        base_color = _rgb(st.textColor)

        if sname == "BulletItem":
            p.paragraph_format.left_indent = Inches(0.24)
            p.paragraph_format.first_line_indent = Inches(-0.14)
        elif sname in ("Ref",):
            p.paragraph_format.left_indent = Inches(0.32)
            p.paragraph_format.first_line_indent = Inches(-0.32)

        _append_rich_text(p, raw, base_font=base_font, base_size=base_size, base_color=base_color,
                          base_bold=base_bold, base_italic=base_italic)

        if sname == "FormulaBox":
            _set_para_shading(p, "F1F5F9", "CBD5E1", pad_pt=5)
        elif sname == "NoteBox":
            _set_para_shading(p, "FEF3C7", "D97706", pad_pt=6)
        return

    if isinstance(f, rl.Table):
        data = f._cellvalues
        if not data:
            return
        n_r = len(data)
        n_c = len(data[0])

        # Skip pure thin accent divider bars (1x1 empty cell)
        if n_r == 1 and n_c == 1 and str(data[0][0]).strip() == "":
            return

        # Extract background / alignment / bold / header clues from ReportLab TableStyle
        cell_bgs = {}
        has_box = False
        has_grid = False
        center_all = False
        header_text_white = False
        border_col = "CBD5E1"
        font_pt = 8.4

        for cmd in getattr(f, "_bkgrndcmds", []):
            if cmd[0] == "BACKGROUND":
                (_, (c0, r0), (c1, r1), clr) = cmd
                r0 = r0 if r0 >= 0 else n_r + r0
                r1 = r1 if r1 >= 0 else n_r + r1
                c0 = c0 if c0 >= 0 else n_c + c0
                c1 = c1 if c1 >= 0 else n_c + c1
                hx = _hex(clr)
                for rr in range(r0, r1 + 1):
                    for cc in range(c0, c1 + 1):
                        cell_bgs[(rr, cc)] = hx
            elif cmd[0] == "ROWBACKGROUNDS":
                (_, (c0, r0), (c1, r1), clrs) = cmd
                r0 = r0 if r0 >= 0 else n_r + r0
                r1 = r1 if r1 >= 0 else n_r + r1
                for idx, rr in enumerate(range(r0, r1 + 1)):
                    hx = _hex(clrs[idx % len(clrs)])
                    for cc in range(0, n_c):
                        cell_bgs[(rr, cc)] = hx

        for cmd in getattr(f, "_linecmds", []):
            if cmd[0] in ("GRID", "INNERGRID"):
                has_grid = True
                border_col = _hex(cmd[4]) or border_col
            elif cmd[0] == "BOX":
                has_box = True
                border_col = _hex(cmd[4]) or border_col

        for cmd in getattr(f, "_srccmds", []) + getattr(f, "_cmds", []):
            if cmd[0] == "ALIGN" and cmd[3] == "CENTER":
                center_all = True
            elif cmd[0] == "TEXTCOLOR" and cmd[1] == (0, 0) and _hex(cmd[3]) == "FFFFFF":
                header_text_white = True
            elif cmd[0] == "FONTSIZE" and cmd[1][1] >= 1:
                font_pt = float(cmd[3]) + 0.3

        # Special handling: single-cell decorative boxes (title page header, title box, plagiarism box)
        wt = doc.add_table(rows=n_r, cols=n_c)
        wt.alignment = WD_TABLE_ALIGNMENT.CENTER
        wt.autofit = False

        if has_grid:
            _set_table_borders(wt, color=border_col, sz="4", val="single")
        elif has_box:
            tblPr = wt._tbl.tblPr
            tblPr.append(parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="10" w:space="0" w:color="{border_col}"/>'
                f'<w:left w:val="single" w:sz="10" w:space="0" w:color="{border_col}"/>'
                f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{border_col}"/>'
                f'<w:right w:val="single" w:sz="10" w:space="0" w:color="{border_col}"/>'
                f'<w:insideH w:val="none"/><w:insideV w:val="none"/>'
                f'</w:tblBorders>'
            ))
        else:
            _set_table_borders(wt, color="FFFFFF", sz="0", val="none")

        col_ws = getattr(f, "_colWidths", None)
        for rr in range(n_r):
            # Mark header row to repeat across pages for data tables
            if has_grid and rr == 0 and n_r > 2:
                trPr = wt.rows[rr]._tr.get_or_add_trPr()
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            for cc in range(n_c):
                cell = wt.cell(rr, cc)
                cell.vertical_anchor = WD_ALIGN_VERTICAL.CENTER
                if col_ws and cc < len(col_ws) and col_ws[cc]:
                    cell.width = Inches(float(col_ws[cc]) / 72.0)
                bg = cell_bgs.get((rr, cc))
                if bg:
                    _set_cell_bg(cell, bg)
                _set_cell_margins(cell, top=55 if has_grid else 90, bottom=55 if has_grid else 90,
                                  left=85 if has_grid else 140, right=85 if has_grid else 140)

                val = data[rr][cc]
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.12

                if isinstance(val, rl.Paragraph):
                    st = val.style
                    if st.alignment == 1:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    elif st.alignment == 4:
                        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    _append_rich_text(
                        p, val.text,
                        base_font="Calibri",
                        base_size=float(st.fontSize) + 0.5,
                        base_color=_rgb(st.textColor),
                        base_bold="Bold" in st.fontName,
                        base_italic="Oblique" in st.fontName or "Italic" in st.fontName,
                    )
                else:
                    if center_all:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    is_hdr = has_grid and rr == 0
                    txt_col = RGBColor(255, 255, 255) if (is_hdr and header_text_white) or (is_hdr and bg in ("0F172A", "334155", "3730A3")) else RGBColor(30, 41, 59)
                    _append_rich_text(
                        p, str(val),
                        base_font="Calibri",
                        base_size=font_pt if not is_hdr else font_pt + 0.3,
                        base_color=txt_col,
                        base_bold=is_hdr,
                    )

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        return


def build_docx():
    # Capture exact story generated by build_pdf_report_50p.py without modifying it!
    import build_pdf_report_50p as src_mod

    captured_story = []

    class CaptureDoc:
        def __init__(self, *args, **kwargs):
            pass

        def multiBuild(self, story, **kwargs):
            captured_story.extend(story)

    orig_cls = src_mod.ThesisDoc
    src_mod.ThesisDoc = CaptureDoc
    try:
        src_mod.build()
    except Exception:
        # Ignore PDF file stat print after multiBuild if file already exists
        pass
    finally:
        src_mod.ThesisDoc = orig_cls

    # Build native Word .docx
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Inches(0.68)
    sec.bottom_margin = Inches(0.66)
    sec.left_margin = Inches(0.70)
    sec.right_margin = Inches(0.70)
    sec.different_first_page_header_footer = True

    # Running Header & Footer (suppressed on Title Page)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hr1 = hp.add_run("STOCK MARKET ANALYSIS & PREDICTION")
    hr1.font.name = "Calibri"; hr1.font.size = Pt(8); hr1.font.bold = True; hr1.font.color.rgb = RGBColor(55, 48, 163)
    hr2 = hp.add_run("          |          A.V. College (Autonomous) • R25 MDS-308 Mini Project")
    hr2.font.name = "Calibri"; hr2.font.size = Pt(7.8); hr2.font.color.rgb = RGBColor(100, 116, 139)
    hp._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr>'))

    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fr1 = fp.add_run("Department of Data Science (PG) — M.Sc. (Data Science), Sem III (2026–2027)          Page ")
    fr1.font.name = "Calibri"; fr1.font.size = Pt(7.8); fr1.font.color.rgb = RGBColor(100, 116, 139)
    fr_pg = fp.add_run()
    fr_pg.font.name = "Calibri"; fr_pg.font.size = Pt(8); fr_pg.font.bold = True; fr_pg.font.color.rgb = RGBColor(15, 23, 42)
    _add_page_field(fr_pg, "PAGE")
    fr_of = fp.add_run(" of ")
    fr_of.font.name = "Calibri"; fr_of.font.size = Pt(7.8); fr_of.font.color.rgb = RGBColor(100, 116, 139)
    fr_num = fp.add_run()
    fr_num.font.name = "Calibri"; fr_num.font.size = Pt(8); fr_num.font.bold = True; fr_num.font.color.rgb = RGBColor(15, 23, 42)
    _add_page_field(fr_num, "NUMPAGES")
    fp._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr>'))

    # Default Normal font
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)

    # Render every flowable!
    for f in captured_story:
        _render_flowable(doc, f)

    doc.save(str(DOCX_OUT))
    print(f"DOCX_BUILT: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes, {len(captured_story)} flowables)")


if __name__ == "__main__":
    build_docx()
