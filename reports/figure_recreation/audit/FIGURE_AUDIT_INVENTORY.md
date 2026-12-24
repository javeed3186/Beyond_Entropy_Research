# Figure audit inventory — comprehensive project report (audited 2026-11-24)

**Report audited (authoritative):**
`reports/project_report_20261124/BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.{md,docx,pdf}`, built from
`_source/REPORT_SOURCE.md` by `scripts/report_20261124/render_report.py`.

**Figures found:** 17.

**Visual evidence of the old figures:** `contact_sheet_1..3.png` in this folder.

**A report-level defect.** Figure numbers did not follow the order of appearance: Figures 7–10 appeared in Chapter 4,
before Figures 5–6. They have been renumbered by order of appearance (old 5→9, 6→10, 7→5, 8→6, 9→7, 10→8), and all
in-text references and the list of figures were updated in the same pass.

| New No. (old) | Caption (short) | Old type | Data source (verified) | Problems in the old figure | Replacement | Data verified |
|---|---|---|---|---|---|---|
| 1 (1) | Dataset construction flow | text boxes | verified report facts (V1 dataset, QC, registry) | 6.5 pt text; unequal box widths; cramped arrows | two-column flowchart, equal boxes, 7.6 pt wrapped text | yes (text) |
| 2 (2) | V1 S/F/D label distributions | copied image | frozen dataset `Phase2_Final/…759….csv` (`final_S/F/D`); cross-checked against `final_evidence/task4_figures_v2/figure1_…_data.csv` | in-image title "Figure 1." contradicted the report numbering; small text; "Distortion" vs "Misalignment" terminology | 3-panel bar of % with counts, recomputed from the frozen data | yes (recomputed = stored) |
| 3 (3) | V1 labels by event | copied image | frozen dataset; cross-checked against `figure2_…_data.csv` | in-image "Figure 2." title; tiny unreadable labels and footnote; grey stacks hard to distinguish | horizontal 100 % stacked bars, sequential blue scale, n per event, † for n < 20 | yes (recomputed = stored) |
| 4 (4) | V1 records vs content clusters | grouped bar | `final_evidence/task3_phase3_dedup_sensitivity/event_records_and_clusters.csv` | **missing values drawn as zero** (E003, E007, E010); in-figure title | dumbbell plot for the 6 events with data; missing events not plotted; caption corrected | yes |
| 5 (7) | Discovery volume by source | log grouped bar | T1 summary CSV; T1.1 recovery log (E010); `QUERY_CHOICES.json` | missing values indistinguishable from absent bars; legend over the data; 10^x tick style | log-scale dot plot, explicit "n/a" markers, title-query asterisk, footnote | yes |
| 6 (8) | Retrieval + archive fallback | single bar list | T2 `EXTRACTION_SAMPLE_RESULTS.csv`; T3 `ARCHIVE_RECOVERY_RESULTS.csv` | mixed non-nested stages in one chart (misleading "funnel"); ASCII "≥" | two stacked bars (publisher n = 20; fallback n = 8), counts in segments, total annotated | yes (assertions on totals) |
| 7 (9) | V2 interim discovery + outlets | bar + scatter | `tables/T23…csv`, cross-checked against `v2_snapshot/discovery_hits_snapshot.csv` | event labels run together; overlapping point labels; grey in-progress point unexplained | horizontal bars (hatched = in progress) + scatter with placed labels and legend | yes (cross-checked) |
| 8 (10) | Repeated-headline share | bar | `tables/T23…csv` | title collided with the y-label; y-label clipped | horizontal bars with % labels; in-progress hatched | yes |
| 9 (5) | Human agreement forest | forest | `A1_A2_AGREEMENT_SUMMARY.csv`; `alpha_by_construct.csv` | cramped title; abbreviations "Cal. 1"; thresholds not labelled | forest with group labels, labelled 0.667 / 0.800 lines, metric shown per row | yes |
| 10 (6) | Event effects, syndication control | grouped bar | `MAIN_TABLE_dedup_sensitivity.csv` | "η²_H" shown with a literal underscore; legend over the bars | dot plot (3 analyses per construct) with values; proper η²_H | yes |
| 11 (11) | ABS CV vs held-out | dots + bars | `run_20261122b/*/metrics.json`, `leave_one_event_out.csv` | legends overlapping data; small labels | interval plot + per-event dot plot; legends outside | yes |
| 12 (12) | ABS predicted vs label | grouped bars | `audit_20261123b/predicted_vs_label_distribution.csv` | super-title overlapped panel titles; legend over the bars | 3 panels, two-line titles with n, legend below | yes (n asserted) |
| 13 (13) | ABS input ablation | forest | `phase6_v1/run_20261123c/6_2_input_ablation.csv` | ambiguous labels ("headline only" = body removed) | forest with explicit "body removed / headline removed" labels | yes |
| 14 (14) | RS feature distributions | 10 histograms | `phase5_rs_v1/run_20261123/rs_features.csv` | overlapping panel titles and ticks; unreadable | boxplots in two panels (shares; per-1k rates on a log(+1) axis), zero-share in labels, dimension colours | yes |
| 15 (15) | RS correlation matrix | heatmap | `rs_features.csv` (Spearman recomputed) | 5 pt annotations unreadable; full redundant matrix | strict lower triangle, 6.8 pt values, readable feature names | yes |
| 16 (16) | RS event effects | grouped bar | `tables/T15_v1_rs_event_tests.csv` | literal "η²_H"; features not grouped by dimension | dumbbell dot plot ordered and tagged by dimension | yes |
| 17 (17) | ABS × RS correlations | heatmap | `phase6_v1/run_20261123c/6_1_stability_classification.csv` | raw variable names (`D_oof`, `cos_headline_lead`); stable results not identified | readable component names; values; • for the 17 stable associations (count asserted) | yes |

**Data verification.** All 17 figures have **verified sources**. No figure required **DATA SOURCE UNVERIFIED**
status. No value was read from an image.
