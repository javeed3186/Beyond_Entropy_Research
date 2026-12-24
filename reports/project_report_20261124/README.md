# Comprehensive project report — deliverables index (2026-11-24)

The report is a single integrated document, in three formats. Each requested deliverable is a chapter, appendix or
file of that report, so that nothing exists in two diverging copies.

| # | Deliverable | Location |
|---|---|---|
| 1 | Comprehensive report, DOCX | `BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.docx` |
| 2 | Comprehensive report, Markdown | `BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.md` (resolved; source in `_source/`) |
| 3 | PDF | `BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.pdf` (exported by Microsoft Word) |
| 4 | Executive summary | report front matter; `EXECUTIVE_AND_PRESENTATION_SUMMARY.md` |
| 5 | Complete tables | `tables/*.csv` (T01–T25) and `report_tables.md` |
| 6 | Figures | `figures/figure_01…17_*.png` (17 figures, recreated 2026-11-24 by `reports/figure_recreation/scripts/make_figures.py`; the earlier `fig*.png` are kept as history) |
| 7 | Figure captions and interpretations | in the report, under each figure |
| 8 | Dataset characteristics report | Chapter 4 |
| 9 | Statistical analysis report | Chapter 6 (with §8.3) |
| 10 | ABS results report | Chapter 7 |
| 11 | RS results report | Chapter 8 |
| 12 | Experiment results report | Chapter 9 |
| 13 | Annotation methodology and codebook appendix | Chapter 5; Appendix A (codebook draft-0.5 Part A, verbatim) |
| 14 | Reproducibility appendix | Appendix C; `ASSET_MANIFEST.json` (input SHA-256, seed, script hash) |
| 15 | Limitations register | Chapter 11, Table 25 |
| 16 | Hypothesis and experiment status table | Chapter 9, Table 23 |
| 17 | Project completion tracker | Appendix D, Table 26; `reports/v2_execution/V2_EXECUTION_TRACKER.md` (status note); master protocol §10 |
| 18 | Presentation-ready summary | `EXECUTIVE_AND_PRESENTATION_SUMMARY.md` (slide-structured) |

## Regenerating
```
.venv/Scripts/python.exe -I -B scripts/report_20261124/build_report_assets.py   # tables, figures, V2 snapshot
<python with python-docx> -I -B scripts/report_20261124/render_report.py         # .md + .docx
# PDF: open the .docx in Word, update fields, Save As PDF (done via Word COM on 2026-11-24)
```
`build_report_assets.py` reads the live V2 tables only through a copied snapshot (`v2_snapshot/`). It never writes to
collection data.

**Content note:** `v2_snapshot/` contains discovery metadata (titles, URLs, outlets) but no article text.
