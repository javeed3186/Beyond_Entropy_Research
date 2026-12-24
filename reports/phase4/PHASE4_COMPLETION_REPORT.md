# Phase 4 — Attention-Bias Score (ABS): Completion Report (2026-11-23)

**Closure status: EXPERIMENTAL PROTOTYPE — implemented, tested, reproducible, but not human-validated.**
ABS is not a validated measurement instrument and has no composite score.

## Evidence checked at closure (2026-11-23)
| Check | Result |
|---|---|
| Test suite `python -I -B -m unittest discover -s scripts/phase4_abs/tests` | 21 / 21 pass (re-run today) |
| Code identical to the authoritative run | SHA-256 of all 4 modules equals `models/phase4_abs_v1/run_20261122b/RUN_MANIFEST.json` |
| Reproducibility | full re-run byte-identical, 25 / 25 files (2026-11-22) |
| Leakage audit | 0 content clusters in two folds; 0 cross-event units (`run_20261122b/leakage_audit.json`) |
| Ledger | P4-01 → IMPLEMENTED (exploratory AI-label targets); P4-SCOPE-01, P4-CONSTRUCT-01, P4-DATA-01, P4-NAME-01 added; 224 rows; 218 untouched rows identical; backups in `reports/Phase2/ledger_backups/` |
| Name | Attention-Bias Score (P4-NAME-01) |

## Required closure documents
| Item | Document |
|---|---|
| ABS methodology | `WP1_ABS_CONCEPTUAL_FRAMEWORK.md`, `WP4_SCORING_NORMALISATION_COMPOSITE.md` |
| Construct and component definitions | `WP1_ABS_CONCEPTUAL_FRAMEWORK.md` §4 |
| Implementation specification | `WP2_ABS_SYSTEM_ARCHITECTURE.md`, `WP5_IMPLEMENTATION_REPORT.md` |
| Inputs and dependencies | `WP3_INPUTS_AND_DEPENDENCIES.md` |
| Reproducibility | `PHASE4_REPRODUCIBILITY.md` |
| Test report | `WP6_TESTING_VALIDATION_REPORT.md` |
| Limitations | `PHASE4_LIMITATIONS_AND_VALIDITY.md` |
| Technical summary | `ABS_FINAL_TECHNICAL_REPORT.md` |
| Initial audit | `PHASE4_INITIAL_AUDIT.md` |

## Prototype development vs empirical validation
| | Prototype development | Empirical validation |
|---|---|---|
| C1 Sensationalism | done (CV macro-F1 0.33, QWK 0.42 vs AI labels) | not done — no human labels; fails across events |
| C2 Framing intensity | done (macro-F1 0.43, QWK 0.54) | not done; construct withdrawn in draft-0.5 |
| C3 Alignment proxy / D classifier | done | proxy does not track D (AUC ≈ 0.5); classifier below baseline accuracy |
| C4 Presentation formatting | done (label-free features) | not done; not an engagement measure |
| Composite ABS | not built (decision) | — |

## Work-package order (corrected in the roadmap audit)
Framework → inputs → target-label decision (P4-01) → architecture → scoring → implementation → 6a software tests
(done) → **6b human validation (BLOCKED: no independent human labels)**.

## Carried forward
No independent human labels exist; the A4 Calibration Round 1 return is compromised (CAL1-A4-01); A3 is a provisional
reference only. All Phase 6 uses of ABS outputs are exploratory.

## Addendum 2026-11-23 (evening): audit and validation readiness
New documents:
- `ABS_CONSTRUCT_AND_FEATURE_AUDIT_2026-11-23.md`
- `ABS_HUMAN_VALIDATION_PROTOCOL_v1.md` (prepared, not executed)
- `ABS_VALIDATION_READINESS_CHECKLIST_2026-11-23.md`

New code:
- `scripts/phase4_abs/audit_feature_diagnostics_20261123.py`, with output in `models/phase4_abs_v1/audit_20261123b/`
- `scripts/phase4_abs/validate_against_human.py`, plus 10 synthetic tests (31 / 31 Phase 4 tests pass)

Findings:
- **No software defect was found.** The prototype rerun reproduces every output.
- **C3b cannot represent a headline–body relation, by design.** It uses a bag of words over the concatenated text,
  which explains why removing the headline makes no difference.
- **Predictions depend on event more strongly than their AI targets.** Event η²_H: S 0.150 vs 0.079; F 0.602 vs 0.167;
  D 0.228 vs 0.035. This is evidence of event/topic shortcut learning.
- **The C3a similarities and headline-style features depend strongly on outlet.** Domain η²_H is 0.38–0.46 for the
  similarities, and 0.42 for the capital-letter ratio.
- **One C4 feature is constant** (repeated punctuation), and several are very rare.

Status (WP-based):
- **Implementation: COMPLETE.**
- **Scientific evaluation** (construct, feature, model and error audits): **COMPLETE as a documented assessment.**
- **Validation readiness: COMPLETE.**
- **Human validation: BLOCKED.** The trigger is set out in the readiness checklist.

No score, threshold, feature or model was changed.
