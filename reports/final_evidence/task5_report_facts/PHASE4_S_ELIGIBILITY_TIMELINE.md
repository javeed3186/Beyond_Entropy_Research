# Phase 4 S input-eligibility timeline (forensic reconstruction, read-only, 2026-11-22)

Sources: file modification and creation times (local time, 2026-11-19 unless stated), file contents. `models/` and
`data/processed/` are git-ignored (`.gitignore` line 9 for `/data/processed/`), so there is no git history for these files.
File times can change when files are copied; here creation and modification times are equal for every file listed,
which is consistent with (but does not prove) creation at those times. No file was modified.

| Time | File | Evidence |
|---|---|---|
| 11-13 18:30 | `data/processed/phase4_reconciliation/phase4_abs_S_baseline_candidate.csv`, `phase4_reconciliation_input_groups.csv` | S candidate built by `scripts/reconcile_phase4_labels.py` (conflicting S input groups / clusters excluded; no text-eligibility rule) |
| 11-19 11:30 | `PHASE4_S_BASELINE_EVALUATION_PROTOCOL.md`, `phase4_S_three_fold_assignments_seed20261255.csv` | Evaluation protocol: exclusions only for label conflicts (lines 50–52); no input-eligibility rule |
| 11-19 13:41–13:44 | `models/phase4/S_baseline/S_baseline_evaluation_results.json`, predictions, dummy baseline | Original model, 137 input groups |
| 11-19 13:49–14:03 | `S_baseline_error_analysis.csv`, `S_targeted_error_review_fulltext.csv/.xlsx` | Error analysis of misclassified groups |
| 11-19 17:55 | `S_53_independent_cluster_review.txt` | Qualitative review of 53 clusters |
| 11-19 18:22 / 18:31 | `S_TARGETED_ERROR_REVIEW_FINDINGS.md`, `_v2.md`, `S_targeted_error_review_consolidated.csv` | Findings include "Confirmed text contamination" (records 459, 461), "Incomplete text" (e.g. 683, ~426 characters). Next steps listed: "1. Define S text-input eligibility rules. 2. Create a documented eligible-data derivative …" (v2 lines 159–161) |
| 11-19 18:49 | `PHASE4_S_INPUT_ELIGIBILITY_POLICY.md`, `phase4_S_input_eligibility_register.csv` | **First eligibility rules**: 459, 461 excluded (contamination); 396, 419, 683 held (incomplete); 59 held (non-article); 36, 275 retained with flags; "Other quality flags are metadata, not automatic exclusion rules" |
| 11-19 18:53 | `PHASE4_S_ELIGIBLE_ALLOCATION_AUDIT.md`, `phase4_S_eligible_three_fold_assignments.csv` | 137 → 131 input groups (6 held/excluded), labels and folds unchanged |
| 11-19 18:55 | `models/phase4/S_baseline_eligible/*` (`S_ELIGIBLE_BASELINE_REPORT.md`) | Eligible model retrained on 131 groups |
| 11-19 19:02 | `S_PAIRED_MODEL_COMPARISON.md` | Both models on the same 131 groups: original accuracy 0.5496 / macro-F1 0.3293; eligible 0.5344 / 0.3228; predictions changed 4 of 131 |

Overlap of the eligibility decisions with the error review (from `S_targeted_error_review_consolidated.csv` and
`S_baseline_error_analysis.csv`): of the 6 held/excluded representative records, **4 (59, 459, 461, 683) were
misclassified cases in the error review** (findings: borderline/plausible underprediction; confirmed contamination ×2;
incomplete text). 396 and 419 were not misclassified; they appear in the register through manual-review metadata.

**Findings supported by the records**
- The S input-eligibility rules were defined **after** the targeted error review (18:49 vs 18:22–18:31) and the
  error-review findings explicitly recommend defining them; the rules are therefore informed by model errors.
- Two thirds of the removed groups were model errors, so the eligible evaluation set is not independent of the error
  review (a selection-bias risk for any metric computed on the eligible subset).
- The recorded paired comparison on the common 131 groups does **not** show improved metrics for the eligible model
  (accuracy 0.5496 → 0.5344), so no performance gain from the post-hoc rule is evidenced in that comparison.
- All labels involved are researcher-accepted AI-assisted proposals, not independent human gold labels.

This answers the open research-design item (§H "[E] Carried-over integrity check"): the Phase 4 S eligibility rules
were defined after the error review. Nothing here was modified or rerun.
