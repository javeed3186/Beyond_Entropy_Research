"""Render the comprehensive project report: resolve placeholders -> Markdown, then Markdown -> DOCX (python-docx).

Usage (repository root; any Python with python-docx, e.g. a throwaway venv):
  python -I -B scripts/report_20261124/render_report.py
Inputs : reports/project_report_20261124/_source/REPORT_SOURCE.md, report_tables.md, figures/, included repo files
Outputs: reports/project_report_20261124/BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.{md,docx}
Placeholders: {{TABLE:<name>}} -> generated markdown table; {{INCLUDE:<path>:<from>:<to>}} -> verbatim lines (headings
demoted by two levels). PDF export is done afterwards with Microsoft Word (see the companion PowerShell command).
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

REPO = Path(__file__).resolve().parents[2]
R = REPO / "reports" / "project_report_20261124"
BASE = "BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24"

# ------------------------------------------------------------------------------------------------ resolve markdown
src = (R / "_source" / "REPORT_SOURCE.md").read_text(encoding="utf-8")
tables = {}
for blk in (R / "report_tables.md").read_text(encoding="utf-8").split("<!-- ")[1:]:
    name, body = blk.split(" -->", 1)
    tables[name.strip()] = body.strip()


def table_sub(m):
    return tables[m.group(1)]


def include_sub(m):
    path, a, b = m.group(1), int(m.group(2)), int(m.group(3))
    lines = (REPO / path).read_text(encoding="utf-8").splitlines()[a - 1:b]
    out = []
    for ln in lines:
        if re.match(r"^#{1,4} ", ln):
            ln = "##" + ln  # demote two levels under the appendix heading
        out.append(ln)
    return "\n".join(out)


md = re.sub(r"\{\{TABLE:([A-Za-z0-9_]+)\}\}", table_sub, src)
md = re.sub(r"\{\{INCLUDE:([^:}]+):(\d+):(\d+)\}\}", include_sub, md)
assert "{{" not in md, "unresolved placeholder"
(R / f"{BASE}.md").write_text(md, encoding="utf-8")

# ------------------------------------------------------------------------------------------------ docx helpers
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.0))
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].font.size = Pt(10.5)
st["Normal"].paragraph_format.space_after = Pt(4)
for lvl, size in ((1, 16), (2, 13), (3, 11.5), (4, 10.5), (5, 10), (6, 10)):
    h = st[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    h.paragraph_format.keep_with_next = True
    h.paragraph_format.space_before = Pt(12 if lvl <= 2 else 8)
    h.paragraph_format.space_after = Pt(4)

TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")


def add_inline(par, text, size=None, bold=False):
    text = text.replace("\\*", "∗").replace("\\|", "|")
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = par.add_run(part[2:-2].replace("∗", "*"))
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt((size or 10.5) - 1)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1].replace("∗", "*"))
            run.italic = True
        else:
            run = par.add_run(part.replace("∗", "*"))
        if size:
            run.font.size = Pt(size)
        if bold:
            run.bold = True


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def add_table(rows):
    cells = [[c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    cells = [c for i, c in enumerate(cells) if not (i == 1 and all(re.fullmatch(r":?-{2,}:?", x or "--") for x in c))]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    fs = 8 if ncol <= 6 else (7 if ncol <= 9 else 6.5)
    for i, r in enumerate(cells):
        for j in range(ncol):
            c = t.cell(i, j)
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            add_inline(c.paragraphs[0], r[j] if j < len(r) else "", size=fs, bold=(i == 0))
            if i == 0:
                shade(c, "DCE6F0")
    trPr = t.rows[0]._tr.get_or_add_trPr()  # repeat the header row when a table breaks across pages
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    trPr.append(hdr)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_toc():
    p = doc.add_paragraph()
    r = p.add_run()
    for tag, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
            r._r.append(el)
            if tag == "separate":
                t = OxmlElement("w:t")
                t.text = "Table of contents — updated automatically on export."
                r._r.append(t)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)


# ------------------------------------------------------------------------------------------------ title page
body = md
if body.startswith("---"):
    body = body.split("---", 2)[2]
lines = body.splitlines()
title_done = False
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp.paragraph_format.space_before = Pt(140)
run = tp.add_run("Beyond Entropy")
run.bold, run.font.size = True, Pt(30)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
for txt, size in (("Presentation Signals and Confident Model Errors", 18),
                  ("Comprehensive Project Report", 14),
                  ("V1 pilot results and V2 research programme — status at 24 November 2026", 11),
                  ("Beyond Entropy Research · Internal academic project report", 10)):
    q = doc.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = q.add_run(txt)
    rr.font.size = Pt(size)
q = doc.add_paragraph()
q.alignment = WD_ALIGN_PARAGRAPH.CENTER
q.paragraph_format.space_before = Pt(60)
rr = q.add_run("Data status: V1 complete and frozen · V2 Phase 1 collection in progress (interim snapshot "
               "2026-11-24 11:24 UTC). All numbers are computed from project artefacts; see Appendix C.")
rr.italic, rr.font.size = True, Pt(9)
doc.add_page_break()
h = doc.add_paragraph("Table of contents", style="Heading 1")
add_toc()
doc.add_page_break()

# ------------------------------------------------------------------------------------------------ body
i, in_code, code_buf, skip_title = 0, False, [], True
fig_root = R
while i < len(lines):
    ln = lines[i]
    if skip_title:
        # skip the markdown title block (rendered as the title page) up to the first '---'
        if ln.strip() == "---" and i > 0:
            skip_title = False
        i += 1
        continue
    if ln.strip().startswith("```"):
        if in_code:
            p = doc.add_paragraph()
            r_ = p.add_run("\n".join(code_buf))
            r_.font.name, r_.font.size = "Consolas", Pt(8.5)
            p.paragraph_format.left_indent = Cm(0.5)
            code_buf, in_code = [], False
        else:
            in_code = True
        i += 1
        continue
    if in_code:
        code_buf.append(ln.strip())
        i += 1
        continue
    s = ln.rstrip()
    if not s.strip() or s.strip() == "---":
        i += 1
        continue
    m = re.match(r"^(#{1,6}) (.*)$", s)
    if m:
        level = len(m.group(1))
        text = m.group(2).strip()
        if level == 1 and (text.startswith("Chapter") or text.startswith("Beyond Entropy")):
            doc.add_page_break()
        if level == 2 and text.startswith("Appendix"):
            doc.add_page_break()
        hp = doc.add_paragraph(style=f"Heading {min(level, 6)}")
        add_inline(hp, re.sub(r"\*\*(.*?)\*\*", r"\1", text))
        i += 1
        continue
    m = re.match(r"^!\[(.*?)\]\((.*?)\)", s.strip())
    if m:
        cap, path = m.group(1), m.group(2)
        # natural size at 300 dpi (figures are drawn at report scale), capped at the 16 cm text width
        from struct import unpack
        with open(fig_root / path, "rb") as fh_:
            wpx = unpack(">I", fh_.read(24)[16:20])[0]
        doc.add_picture(str(fig_root / path), width=min(Cm(16.0), int(Cm(2.54) * wpx / 300)))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(cp, cap, size=9)
        for r_ in cp.runs:
            r_.italic = True
        i += 1
        continue
    if s.strip().startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            rows.append(lines[i])
            i += 1
        add_table(rows)
        continue
    m = re.match(r"^(\s*)[-*] (.*)$", s)
    if m:
        lvl = len(m.group(1)) // 2
        p = doc.add_paragraph(style="List Bullet" if lvl == 0 else "List Bullet 2")
        p.paragraph_format.space_after = Pt(1)
        text_, i = m.group(2), i + 1
        # absorb wrapped continuation lines (indented, not a new list item / table / heading)
        while i < len(lines) and lines[i].startswith(" ") and lines[i].strip() and \
                not re.match(r"^\s*([-*] |\d+\. |\||```)", lines[i]):
            text_ += " " + lines[i].strip()
            i += 1
        add_inline(p, text_)
        continue
    m = re.match(r"^(\s*)(\d+)\. (.*)$", s)
    if m:
        # literal numbers keep each list's own numbering (Word list styles would continue across lists)
        p = doc.add_paragraph()
        indent = 0.6 + 0.6 * (len(m.group(1)) // 2)
        p.paragraph_format.left_indent = Cm(indent)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(1)
        text_, i = m.group(3), i + 1
        while i < len(lines) and lines[i].startswith(" ") and lines[i].strip() and \
                not re.match(r"^\s*([-*] |\d+\. |\||```)", lines[i]):
            text_ += " " + lines[i].strip()
            i += 1
        add_inline(p, f"{m.group(2)}.\t" + text_)
        continue
    if s.startswith(">"):
        p = doc.add_paragraph(style="Intense Quote")
        add_inline(p, s.lstrip("> ").strip())
        i += 1
        continue
    # paragraph: join wrapped continuation lines
    buf = [s.strip()]
    i += 1
    while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6} |\||!\[|\s*[-*] |\s*\d+\. |>|```|---)",
                                                                  lines[i]):
        buf.append(lines[i].strip())
        i += 1
    p = doc.add_paragraph()
    add_inline(p, " ".join(buf))

# footer page numbers
for s_ in doc.sections:
    fp = s_.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_ = fp.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
            r_._r.append(el)
        else:
            it = OxmlElement("w:instrText")
            it.text = txt
            r_._r.append(it)
out = R / f"{BASE}.docx"
doc.save(out)
n_tab, n_img = len(doc.tables), len(doc.inline_shapes)
n_head = sum(1 for p in doc.paragraphs if p.style.name.startswith("Heading"))
print(f"md: {len(md.splitlines())} lines; docx: {n_head} headings, {n_tab} tables, {n_img} figures -> {out}")
