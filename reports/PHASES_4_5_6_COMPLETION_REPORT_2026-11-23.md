# Beyond Entropy Research — Phases 4, 5 and 6 Completion Report (2026-11-23)

## Executive summary
Phase 4 (Attention-Bias Score) is closed as an **experimental prototype** — implemented, tested, reproducible, not
human-validated. Phase 5 (Reason Score) is a **feature-only prototype** — implemented and tested, not validated, no
score. Phase 6 produced **exploratory** results under a plan frozen and hashed before analysis. Nothing in Phases 4–6
is validated against independent human annotation: none exists (A3 is a provisional single annotator; the A4
Calibration Round 1 return is compromised by an accidental paste of A3 content, ledger CAL1-A4-01).

## Phase status
| Phase | Status | Evidence | Remaining blockers |
|---|---|---|---|
| 1 Data | Complete (10-event pilot corpus; 9 with records) | `reports/final_evidence/task5_report_facts/` | none for pilot scope |
| 2a v0 release | Complete — AI-assisted labels | Phase 2 v0 reports; RB-04 | not human-validated |
| 2b Human reliability | Infrastructure complete; Calibration Round 1 **unusable for agreement** | ledger CAL1-A4-01; `returned_ORIGINAL/` | genuine independent A4 return; self-declarations; reliability round; adjudicator |
| 3 Statistics | Complete; S event effect not robust to deduplication | `Phase3_Analysis/`; `reports/final_evidence/task3_*` | supervisor review |
| 4 ABS | **Experimental prototype** | `reports/phase4/PHASE4_COMPLETION_REPORT.md`; 21/21 tests; ledger P4-* | human validation |
| 5 RS | **Feature-only prototype** | `reports/phase5/`; 14/14 tests | RS definition/codebook, labels, validation; supervisor approval |
| 6 Analysis | **Exploratory results** | `reports/phase6/PHASE6_EXPLORATORY_RESULTS.md` | validated measures; engagement/medium/veracity data |

## Key results
- Phase 4: within-pool agreement with AI-assisted labels is weak (S macro-F1 0.33, F 0.43, D 0.26); fails across events.
- Phase 5: 13 features for 548 input groups; several sparse (inferential connectives 97 % zero).
- Phase 6: ABS–RS associations small (max |ρ| = 0.30; 17/66 stable); input ablation shows the body carries all the
  signal — including for the D classifier, which therefore does not model headline–body misalignment; predictions
  regress to the middle; vs A3 (40 units) S ρ ≈ 0.31; D not estimable.

## Validation boundary
A3 is only a provisional reference; A3/A4 independence was compromised by accidental duplication (researcher-reported);
A3/A4 agreement is not usable as calibration evidence; ABS and RS are not human-validated; exploratory analyses are
not confirmatory; engagement, cross-medium and P1–P5 questions remain untested (no data).

## Reproducibility (repository root)
```
python -I -B -m unittest discover -s scripts/phase4_abs/tests
python -I -B scripts/phase4_abs/run_phase4_abs.py <new_dir> --sbert models/phase4_abs_v1/C3_sbert_similarity_input.csv
python -I -B -m unittest discover -s scripts/phase5_rs/tests
python -I -B scripts/phase5_rs/run_phase5_rs.py <new_dir>
python -I -B scripts/phase6/run_phase6_exploratory.py <new_dir>
```
Verified: Phase 4 re-run 25/25, Phase 5 5/5, Phase 6 11/11 files byte-identical (timestamps excluded).

## Files created on 2026-11-23 (all new; no tracked file modified)
- `reports/PROJECT_ROADMAP_AUDIT_AND_RECONCILED_PLAN_2026-11-23.md` (audit + §5a refinements)
- `reports/phase4/PHASE4_COMPLETION_REPORT.md`; naming/limitation notes added to WP1, initial audit, limitations, final report (Phase 4 documents created 2026-11-22)
- `reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md`, `RS_SPEC_v1.sha256`, `PHASE5_RS_PROTOTYPE_REPORT.md`
- `scripts/phase5_rs/` (`rs_features.py`, `run_phase5_rs.py`, `tests/`); `models/phase5_rs_v1/` (run + test evidence)
- `reports/phase6/PHASE6_ANALYSIS_PLAN_v1.md`, `.sha256`, `PHASE6_EXPLORATORY_RESULTS.md`
- `scripts/phase6/run_phase6_exploratory.py`; `models/phase6_v1/run_20261123c/` (two empty stopped-run folders were removed)
- `phase2_v1/09_calibration_round1/returned_ORIGINAL/` (preserved returns, receipts, manifests) and `A4/CLARIFICATION_2026-11-23.md`
- `phase2_v1/09_calibration_round1/analysis_PROVISIONAL_20261123/` (provisional analysis + READ_FIRST finding)
- Ledger: 219 → 225 rows (P4-01 updated; P4-SCOPE-01, P4-CONSTRUCT-01, P4-DATA-01, P4-NAME-01, CAL1-A4-01, P6-PLAN-01 added); backups in `reports/Phase2/ledger_backups/`

## Git audit
HEAD `6cbdadd`; nothing staged or committed. No tracked file is modified; all new work is untracked
(`reports/`, `models/`, `phase2_v1/`, `scripts/phase4_abs/`, `scripts/phase5_rs/`, `scripts/phase6/` and others).
Risk to note: `reports/Phase2/`, `data/processed/` are git-ignored, so the ledger and Phase 4 eligibility files have no
version history unless the commit scope is changed.

## Items requiring the researcher (found during this work)
1. The preserved Calibration Round 1 returns were **renamed** outside the pipeline to `…-completed.xlsx` (content
   unchanged, hashes verified); their `MANIFEST.sha256` files still list the original names.
2. A **new filled workbook** was saved over the issued A4 packet at 07:58 on 2026-11-23 (SHA-256 `01a43a3f…`). It shares
   most content with A3 (rationales/notes identical in 28/40 items). It has not been used. If it is meant as the genuine
   A4 return, it needs preserving and a fresh provenance and independence check.
3. Staged Phase 2 tool changes (provisional declaration route, C09/C11, unit subsets) remain **uninstalled**.
4. Supervisor approval of the scope (RS prototype, no composite, untestable questions).

**Update 21:40:**
- Item 1: the A3 name was restored, and its manifest passes. The A4 original `bbf6b156…` was later replaced by
  `d312bc26…`, so the A4 manifest fails and the file was not renamed.
- Item 2 is superseded by ledger CAL1-A4-02: the evidence is contradictory to independence, and reliability was not
  computed. See `phase2_v1/09_calibration_round1/independence_reassessment_20261123/`.
- Item 3: the tools were installed, and 60/60 tests plus the end-to-end run pass.
- The ledger now has 226 rows.

Nothing in Phases 4–6 changes.

**Update 22:10:** the Phase 4 audit and validation-readiness work is recorded in the `reports/phase4/` addendum and in
ledger P4-AUDIT-01 and P4-VALPROT-01. Results, scores and thresholds are unchanged.

Phase 6 note: S class 3 was predicted once (§6.3a wording corrected by a dated note).
