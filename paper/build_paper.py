"""Build the APA 7 student-paper DOCX from paper.md, then export a PDF with MS Word.

Markup in paper.md
  # Title            -> APA level-1 heading (centred, bold)
  ## Title           -> level-2 heading (flush left, bold)
  ### Title          -> level-3 heading (flush left, bold italic)
  [PAGEBREAK]
  [FIG path | Figure title | note]
  [TABLE csv_path | Table title | note]   (csv must already be formatted for print)
  - bullet text
  1. numbered text
  plain paragraphs (blank-line separated); **bold** and *italic* inline
  [REFS] ... lines until [/REFS] -> hanging-indent reference list
"""
import csv
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DOCX = os.path.join(ROOT, "..", "CSCI450_Final_Research_Paper.docx")
FONT = "Times New Roman"


def set_base(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    for s in doc.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Inches(1)
    for name in ["Heading 1", "Heading 2", "Heading 3"]:
        h = doc.styles[name]
        h.font.name = FONT
        h.font.size = Pt(12)
        h.font.bold = True
        h.font.color.rgb = None
        h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        h.element.rPr.rFonts.set(qn("w:ascii"), FONT)
        h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        for att in ["w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"]:
            h.element.rPr.rFonts.attrib.pop(qn(att), None)
        h.element.rPr.rFonts.set(qn("w:cs"), FONT)
        h.paragraph_format.space_before = Pt(0)
        h.paragraph_format.space_after = Pt(0)
        h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
        h.paragraph_format.keep_with_next = True
    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.styles["Heading 3"].font.italic = True


def page_number_header(section):
    p = section.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    for tag, text in [("begin", None), (None, "PAGE"), ("end", None)]:
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)
    run.font.name = FONT
    run.font.size = Pt(12)


def add_runs(p, text):
    # **bold**, *italic*
    text = text.replace("`", "")  # inline code shown as plain text
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2])
            r.bold = True
        elif part.startswith("*"):
            r = p.add_run(part[1:-1])
            r.italic = True
        else:
            r = p.add_run(part)
        r.font.name = FONT
        r.font.size = Pt(12)


def para(doc, text, indent=True, align=None, size=None):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if align is not None:
        p.alignment = align
    add_runs(p, text)
    if size:
        for r in p.runs:
            r.font.size = Pt(size)
    return p


def caption(doc, kind, n, title):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{kind} {n}")
    r.bold = True
    p2 = doc.add_paragraph()
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(title)
    r2.italic = True


def note(doc, text):
    if not text:
        return
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("Note. ")
    r.italic = True
    r.font.size = Pt(10)
    add_runs(p, text)
    for r in p.runs[1:]:
        r.font.size = Pt(10)


def table_from_csv(doc, path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.first_line_indent = Inches(0)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            r.font.name = FONT
            if i == 0:
                r.bold = True
    # APA style: horizontal rules only
    tbl = t._tbl
    borders = OxmlElement("w:tblBorders")
    for edge, val in [("top", "single"), ("bottom", "single"), ("left", "nil"), ("right", "nil"), ("insideH", "nil"), ("insideV", "nil")]:
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), "6")
        borders.append(el)
    tbl.tblPr.append(borders)
    trPr = t.rows[0]._tr.get_or_add_trPr()  # repeat header row on each page
    h = OxmlElement("w:tblHeader")
    h.set(qn("w:val"), "true")
    trPr.append(h)
    for row in t.rows:  # keep each row on one page
        cs = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cs)
    for c in t.rows[0].cells:  # rule under header
        tcPr = c._tc.get_or_add_tcPr()
        b = OxmlElement("w:tcBorders")
        bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single")
        bt.set(qn("w:sz"), "6")
        b.append(bt)
        tcPr.append(b)
    return t


def build(md_path):
    doc = Document()
    set_base(doc)
    page_number_header(doc.sections[0])
    lines = open(md_path, encoding="utf-8").read().split("\n")
    fig_n = tab_n = 0
    buf = []
    in_refs = False

    def flush():
        if buf:
            para(doc, " ".join(s.strip() for s in buf))
            buf.clear()

    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        i += 1
        if in_refs:
            if ln.strip() == "[/REFS]":
                in_refs = False
                continue
            if ln.strip():
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.5)
                p.paragraph_format.first_line_indent = Inches(-0.5)
                add_runs(p, ln.strip())
            continue
        if ln.startswith("%%"):  # comment
            continue
        if ln.startswith("[TITLEPAGE]"):
            flush()
            block = []
            while lines[i].strip() != "[/TITLEPAGE]":
                block.append(lines[i])
                i += 1
            i += 1
            for _ in range(3):
                doc.add_paragraph()
            for k, b in enumerate(block):
                p = para(doc, b.strip(), indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
                if k == 0:
                    for r in p.runs:
                        r.bold = True
                    doc.add_paragraph()
            continue
        if not ln.strip():
            flush()
            continue
        if ln == "[PAGEBREAK]":
            flush()
            doc.add_page_break()
            continue
        if ln.startswith("[REFS]"):
            flush()
            in_refs = True
            continue
        m = re.match(r"^\[(FIG|TABLE) (.+)\]$", ln)
        if m:
            flush()
            kind, body = m.groups()
            path, title, nt = [x.strip() for x in (body.split("|") + ["", ""])[:3]]
            path = os.path.normpath(os.path.join(HERE, path))
            if kind == "FIG":
                fig_n += 1
                caption(doc, "Figure", fig_n, title)
                doc.add_picture(path, width=Inches(6.0))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                note(doc, nt)
            else:
                tab_n += 1
                caption(doc, "Table", tab_n, title)
                table_from_csv(doc, path)
                note(doc, nt)
            continue
        if ln.startswith("### "):
            flush()
            doc.add_heading(ln[4:], level=3)
            continue
        if ln.startswith("## "):
            flush()
            doc.add_heading(ln[3:], level=2)
            continue
        if ln.startswith("# "):
            flush()
            doc.add_heading(ln[2:], level=1)
            continue
        if re.match(r"^(- |\d+\. )", ln):
            flush()
            numbered = not ln.startswith("- ")
            text = re.sub(r"^(- |\d+\. )", "", ln)
            if numbered:  # literal numbers so every list restarts at its own 1
                num = re.match(r"^(\d+)\. ", ln).group(1)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.75)
                p.paragraph_format.first_line_indent = Inches(-0.25)
                p.add_run(f"{num}.	")
                p.paragraph_format.tab_stops.add_tab_stop(Inches(0.75))
            else:
                p = doc.add_paragraph(style="List Bullet")
            add_runs(p, text)
            continue
        if ln.startswith("[NOINDENT]"):
            flush()
            para(doc, ln[len("[NOINDENT]"):].strip(), indent=False)
            continue
        buf.append(ln)
    flush()
    doc.save(OUT_DOCX)
    return OUT_DOCX


def to_pdf(docx_path):
    import subprocess
    pdf = docx_path[:-5] + ".pdf"
    ps = (
        "$w=New-Object -ComObject Word.Application; $w.Visible=$false; "
        f"$d=$w.Documents.Open('{os.path.abspath(docx_path)}'); $d.Fields.Update() | Out-Null; "
        f"$d.SaveAs2('{os.path.abspath(pdf)}', 17); $d.Close($false); $w.Quit()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return pdf


if __name__ == "__main__":
    out = build(os.path.join(HERE, "paper.md"))
    print("wrote", out)
    if "--pdf" in sys.argv:
        print("wrote", to_pdf(out))
