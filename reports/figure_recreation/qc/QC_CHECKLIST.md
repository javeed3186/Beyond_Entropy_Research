# Figure QC record (2026-11-24)

**Automated checks** (`automated_qc.csv`, produced by `scripts/make_figures.py` on every run):
- **Data assertions inside the script:**
  - recomputed V1 counts equal the stored figure data (Figures 2–3);
  - URL totals are 20 and 8 (Figure 6);
  - the interim table equals the raw snapshot (Figures 7–8);
  - component n values (Figure 12);
  - 17 stable associations (Figure 17).
- **Text-overlap test:** every pair of rendered text elements. The final run found **0 overlaps in all 17 figures**.
  Earlier runs found and fixed collisions in Figures 3, 4, 5, 7, 8, 12 and 14. Rotated tick-label pairs are excluded
  and were checked visually.
- **Resolution:** all PNGs are 300 dpi, 1,500–2,118 px wide, and inserted in the report at natural size (at most
  16 cm), so the fonts appear at their designed 7–9.5 pt.

**Visual inspection** (by viewing the exported PNGs: review sheets `review_sheet_1..6.png`, then `recheck_a..c.png`,
then the final Figure 1):

| Figure | Inspected | Issues found → fixed |
|---|---|---|
| 1 | yes (final PNG) | box text touching borders → wider and taller boxes; arrows box-to-box; hyphen break removed |
| 2, 3, 4 | yes | none after the first run (Figure 3 legend/footnote positions fixed by the automated check) |
| 5 | yes (twice) | footnote spacing |
| 6 | yes (twice) | legend spacing |
| 7 | yes (twice) | legend hid the E009/E010 value labels; grey point unexplained → legends added and moved |
| 8, 9 | yes | none |
| 10 | yes (twice) | value labels on range lines → white label backing |
| 11, 12, 13 | yes | none after the automated fixes |
| 14 | yes (twice) | legend crowding the axis labels; 100/200 log ticks collided |
| 15 | yes (twice) | empty first row / last column removed (strict lower triangle) |
| 16 | yes | none |
| 17 | yes (twice) | footnote spacing |

**In the report:**
- **Placement:** PDF pages with Figures 1, 7, 8, 14 and 15 were rendered and inspected; figures sit with their
  captions and interpretations, and nothing is distorted.
- **Embedding:** all 17 images in the DOCX are byte-identical to `png/figure_*.png` (SHA-256); no old figure remains.
- **Numbering:** PDF captions run 1–17 in order of appearance.
- **Spelling and terminology:** checked against the report vocabulary (Sensationalism / Framing / Misalignment;
  η²_H; Krippendorff's α; Okabe–Ito colours used consistently: S blue, F orange, D green).
