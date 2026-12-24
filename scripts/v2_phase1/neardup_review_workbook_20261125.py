"""Convert PAIR_REVIEW_SHEET.csv into an Excel review workbook with a fixed label list (Command 9, 2026-11-25).

Needs openpyxl (.venv). Reads only the review sheet (never the key file, which holds the similarity values).
Usage: .venv/Scripts/python.exe -I -B scripts/v2_phase1/neardup_review_workbook_20261125.py
"""
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

REPO = Path(__file__).resolve().parents[2]
D = REPO / "data" / "processed" / "v2_phase1_dedup_review_20261125"
LABELS = ["1_EXACT_DUPLICATE", "2_SAME_SYNDICATED_OR_SUBSTANTIALLY_SAME_STORY", "3_RELATED_BUT_DISTINCT_ARTICLE",
          "4_UNCERTAIN"]
GUIDE = [
    ("Purpose", "Label each article pair. Labels are used later to set near-duplicate review rules; nothing is "
                "merged until labels exist and the researcher approves the procedure."),
    ("1_EXACT_DUPLICATE", "Same text (trivial differences only: whitespace, punctuation, boilerplate lines)."),
    ("2_SAME_SYNDICATED_OR_SUBSTANTIALLY_SAME_STORY", "The same underlying story/copy from the same originator "
     "(e.g. a wire story), possibly edited, trimmed, re-headlined or with a localised lead."),
    ("3_RELATED_BUT_DISTINCT_ARTICLE", "Different articles that cover the same event or topic, share wording or "
     "quotes, but were written separately; or different updates/versions of a developing story."),
    ("4_UNCERTAIN", "Cannot decide from the texts; add a note."),
    ("Do not", "Do not merge pairs merely because they share an event, subject, quotes or wording. The similarity "
               "score is intentionally not shown. Outlet, URL and dates are not shown (bylines in the text may "
               "be used as evidence)."),
]


def main():
    src = D / "PAIR_REVIEW_SHEET.csv"
    out = D / "PAIR_REVIEW_SHEET.xlsx"
    if out.exists():
        sys.exit(f"{out} exists; not overwriting")
    with src.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    wb = Workbook()
    g = wb.active
    g.title = "Instructions"
    for r in GUIDE:
        g.append(list(r))
    g.column_dimensions["A"].width = 48
    g.column_dimensions["B"].width = 120
    for row in g.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws = wb.create_sheet("Pairs")
    fields = list(rows[0]) if rows else []
    ws.append(fields)
    for r in rows:
        ws.append([r[f] for f in fields])
    for c in ws[1]:
        c.font = Font(bold=True)
    widths = {"text_a": 80, "text_b": 80, "headline_a": 40, "headline_b": 40, "notes": 40}
    for i, f in enumerate(fields, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = widths.get(f, 14)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    if rows:
        col = ws.cell(1, fields.index("label") + 1).column_letter
        dv = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col}2:{col}{len(rows) + 1}")
    ws.freeze_panes = "B2"
    wb.save(out)
    print(f"wrote {out} ({len(rows)} pairs)")


if __name__ == "__main__":
    main()
