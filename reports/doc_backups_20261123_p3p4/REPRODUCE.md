# Reproducing the report's numerical outputs

Scope: only outputs used in the final report. Run every command from the repository root with
`python -I -B` (Python 3.14.7; numpy 2.5.3, pandas 3.0.6, scipy 1.18.1, matplotlib 3.11.2, openpyxl 3.1.5).
Each script writes only into a NEW output folder or file that must not exist; inputs are read only.

Frozen input dataset: `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`
(SHA-256 `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7`). All S/F/D corpus labels in it are
AI-assisted, researcher-approved labels, not independent human annotation.

| Report output | Script (SHA-256, 12) | Inputs | Output | Parameters / seed | Status |
|---|---|---|---|---|---|
| Phase 3 six-event Kruskal–Wallis and Holm-adjusted pairwise tests (original, Analysis A) | `phase3_event_inferential_analysis.py` (1e7f29f1d410); recomputed by `scripts/phase3_dedup_sensitivity_20261122.py` (821ed95380d3), which loads its `holm_adjust()` | frozen dataset | `Phase3_Analysis/tables/event_kruskal_wallis_tests.csv`, `event_pairwise_mann_whitney_tests.csv` | events E001, E002, E005, E006, E008, E009; Holm over 3 omnibus and over 45 pairwise tests | **Executed and verified**: recomputation equals the existing tables (max abs. diff H 7e-15, U 0, Holm p 9e-17; same 45 pairs). The original script itself was not executed because it overwrites its output tables. |
| Deduplication sensitivity (Analyses A, B, C): main table and full pairwise results | `scripts/phase3_dedup_sensitivity_20261122.py` (821ed95380d3) | frozen dataset; `data/processed/pilot_text_dataset_review_ready.csv` (6cebb5b054e8); cluster definition from `scripts/reconcile_phase4_labels.py` (2c70a537ecdb) `normalize()`/`digest()`, lines 19–24, 151–153 | `reports/final_evidence/task3_phase3_dedup_sensitivity/` (`MAIN_TABLE_dedup_sensitivity.csv`, `pairwise_all_analyses.csv`, `omnibus_all_analyses.csv`, `RUN_METADATA.json`, …) | B: `numpy.random.default_rng(20261122)`; same six events | **Executed and verified**: second run into a new folder is byte-identical for all 8 files |
| Figure 1 (S/F/D distributions) and Figure 2 (by event) | `scripts/report_figures_20261122.py` (d3caf83201a5) | frozen dataset | `reports/final_evidence/task4_figures_v2/` (PNG 300 dpi + plotted-data CSV + metadata) | none (no randomness) | **Executed and verified**: rerun byte-identical (PNG and CSV); Figure 1 counts equal `Phase3_Analysis/tables/final_*_frequency.csv`. The superseded first render (`task4_figures/`, identical data, label overlap) was removed on 2026-11-23 |
| Event sources, collection windows, observed dates (E001–E010) | `scripts/event_sources_and_windows_20261122.py` (f0194cd88aaa) | `event_list.csv` (ee6d86a052c3), raw `data/raw/online/*_gdelt.json`, `data/raw/online/mediacloud/*_mediacloud.csv`, `pilot_text_dataset_review_ready.csv`, `data/processed/source_comparison/event_summary.csv` | `reports/final_evidence/task5_report_facts/EVENT_SOURCES_AND_WINDOWS.csv` | window = anchor_date to +7 days (rule read from `collect_gdelt.py`, `collect_mediacloud.py`) | **Executed and verified**: rerun byte-identical. The collection scripts were inspected, not executed (no API calls) |
| Human-return preservation and classification (training, calibration search, pilot provenance fields) | `scripts/preserve_and_classify_human_returns_20261122.py` (267916375af2) | scratchpad training returns; repository; user folders | `phase2_v1/08_training_part2/returned_ORIGINAL/`; `reports/final_evidence/task1_human_returns/` | — | **Executed once** (it copies with exclusive creation and cannot be rerun into the same destination); copies verified by SHA-256 |
| Phase 3 descriptive tables and original charts | `phase3_initial_analysis.py` (0b34850b5270) and the other Phase 3 scripts listed in `Phase3_Analysis/PHASE3_METHODS_AND_OUTPUTS.md` | frozen dataset | `Phase3_Analysis/tables/`, `charts/` | — | **Inspected but not executed** (they write into existing output folders). Frequency tables cross-checked against Figure 1 data |
| Stage 1 pilot α (A1/A2, preliminary, provenance caveated) | `scripts/phase2_v1_runC_krippendorff_alpha.py` (e7816ba3ad73) | `stage1_pilot_reliability/reliability_pilot_01/pilot_annotations_long.csv` (40c386222158) | `stage1_pilot_reliability/reliability_pilot_01/PILOT_RELIABILITY_REPORT.md` | 10,000 bootstrap resamples, seed 20261121 | **Not verified in this pass** (not re-executed) |
| Calibration Round 1 results | — | `phase2_v1/09_calibration_round1/returned_ORIGINAL/` | `analysis_PROVISIONAL_20261123/` | — | **Not usable for agreement** (updated 2026-11-23): returns were received, but the A4 return contains A3 content pasted by accident (researcher-reported; ledger CAL1-A4-01). No A3/A4 reliability is reported |
| Calibration Round 1 independence reassessment (A3 vs every available A4 file, by item_id) | `scripts/phase2_cal1_independence_reassessment_20261123.py` | A3 return (`1bf9b780…`); A4 files `d312bc26…`, `01a43a3f…`; provisional A4 CSVs (record of the replaced `bbf6b156…` file) | `phase2_v1/09_calibration_round1/independence_reassessment_20261123/` | none (no randomness) | **Executed** 2026-11-23 (read-only; hashes checked before and after). Evidence contradicts independent completion; reliability not computed (ledger CAL1-A4-02) |

Commands:
```
python -I -B scripts/phase3_dedup_sensitivity_20261122.py <new_dir>
python -I -B scripts/report_figures_20261122.py <new_dir>
python -I -B scripts/event_sources_and_windows_20261122.py <new_file.csv>
```
