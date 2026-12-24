# Report figure recreation (2026-11-24)

All 17 figures of the comprehensive project report were recreated with Matplotlib from verified project data and
inserted into the report.

## Layout
| Folder | Content |
|---|---|
| `png/` | final figures, `figure_NN_<topic>.png` (300 dpi), numbered by order of appearance in the report |
| `scripts/make_figures.py` | generates every figure; reads only project files; asserts key values against stored results |
| `scripts/update_report_figures.py` | one-off: pointed the report source at the new figures and renumbered them (already run) |
| `source_data/` | `figure_NN_*.csv` = the exact values plotted; `SOURCE_FILES_SHA256.json` = hashes of every input file |
| `audit/` | `FIGURE_AUDIT_INVENTORY.md` (per-figure problems, source and replacement); `contact_sheet_*.png` (the old figures) |
| `qc/` | `automated_qc.csv` (size, overlap test), `QC_CHECKLIST.md`, visual review sheets |

## Regenerate
```
.venv/Scripts/python.exe -I -B reports/figure_recreation/scripts/make_figures.py
copy reports\figure_recreation\png\figure_*.png reports\project_report_20261124\figures\
<python with python-docx> -I -B scripts/report_20261124/render_report.py   # .md + .docx
# PDF: open the .docx in Word, update fields, Save As PDF (done via Word COM)
```

## Style
- Arial throughout, 7–9.5 pt at the printed size.
- White background, Okabe–Ito colourblind-safe palette, with consistent construct colours.
- No in-image titles (the captions carry them); panel letters a/b.
- Missing data are marked explicitly ("n/a" or omitted, with a note) and never drawn as zero.

## Report backup
`reports/project_report_20261124/_backup_pre_figure_recreation_20261124/` holds the source, Markdown, DOCX and PDF as
they were before this change, with SHA-256 hashes. The old PNGs remain in `reports/project_report_20261124/figures/`
(`fig*.png`) as history.
