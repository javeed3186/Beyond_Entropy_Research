# Phase 6 — Exploratory Results (2026-11-23)

**All results are EXPLORATORY and hypothesis-generating. ABS outputs are predictions of AI-assisted labels; RS features
are unvalidated surface indicators; A3 is a single provisional annotator, not ground truth.**

Plan: `PHASE6_ANALYSIS_PLAN_v1.md` (SHA-256 `3ddd03e0…`, frozen and recorded in ledger P6-PLAN-01 before analysis).
Run: `models/phase6_v1/run_20261123c/` (12 / 12 prerequisites passed; second run byte-identical, 11 / 11 files).
Command: `python -I -B scripts/phase6/run_phase6_exploratory.py <new_dir>`.
Note: two earlier attempts (`run_20261123`, `run_20261123b`) were stopped by prerequisite checks before any statistic
was computed (a path-format bug in a check; the renamed A3 file); their empty folders were removed.

## 6.1 ABS–RS associations (66 pairs, Spearman, content-cluster bootstrap CIs; n = 542–545)
- 23 / 66 pairs have a 95 % CI excluding 0; **17 / 66 are "stable"** by the plan's rule (same sign, CI excludes 0 in the
  main analysis, at content-cluster level and without short bodies). Full table: `6_1_and_6_4_associations.csv`.
- **All associations are small: maximum |ρ| = 0.30.**
- Largest stable associations: `S_oof` × hedged-sentence share ρ = 0.30 [0.19, 0.41]; `cos_headline_lead` × attributed-
  sentence share 0.25 [0.16, 0.34]; `F_oof` × hedged share 0.24 [0.16, 0.32]; `D_oof` × quoted spans −0.21 [−0.28, −0.14].
- Event stability (6.4c, `6_4c_event_stability_summary.csv`): only `S_oof`/`F_oof`/`D_oof` × hedged share and the
  similarity proxies × "according to" keep the same sign in every event analysed; the others change sign across events.
- *Suggested interpretation (for researcher review):* the ABS and RS indicators are largely distinct (weak overlap);
  the few consistent links (model-predicted sensationalism and framing with hedging language) may reflect topic or
  outlet style rather than any construct relationship.

## 6.2 Input ablation (out-of-fold, identical folds; difference vs headline + body with paired cluster-bootstrap CI)
| Component | Headline + body macro-F1 / QWK | Headline only: Δ macro-F1 / Δ QWK | Body only: Δ macro-F1 / Δ QWK |
|---|---|---|---|
| C1 S | 0.327 / 0.420 | −0.046 [−0.090, −0.016] / −0.198 [−0.301, −0.102] | −0.005 [−0.016, 0.003] / −0.020 [−0.051, 0.003] |
| C2 F | 0.428 / 0.536 | −0.096 [−0.137, −0.055] / −0.115 [−0.186, −0.044] | −0.002 [−0.016, 0.008] / +0.001 [−0.007, 0.009] |
| C3b D | 0.258 / 0.250 | −0.036 [−0.075, −0.010] / −0.130 [−0.216, −0.051] | −0.000 [−0.003, 0.003] / +0.009 [−0.045, 0.073] |

- The body carries essentially all the signal; removing the headline changes nothing (CIs include 0).
- *Suggested interpretation:* even the D classifier — meant to reflect **headline**–body misalignment — performs
  identically without the headline, so it does not model the headline–body relation; it predicts the AI D label from
  body content. This is a construct-validity problem for C3b.
- Not supported: anything about component contributions to a composite (none exists) or about human judgements.

## 6.3 Error analysis
**(a) vs v0 AI-assisted labels** (`6_3a_error_analysis_vs_v0_labels.csv`): systematic regression to the middle —
low classes over-predicted, high classes under-predicted (S class 0: 43 % over-predicted; S class 2: 53 % under-predicted;
S 3–4 and F 4 never predicted; D 1: 89 % discrepant). Discrepancy rises with body length for S and D; event
discrepancy ranges: S 0.29–0.56, F 0.33–0.53, D 0.06–0.43.

**(b) vs the provisional A3 reference (40 calibration units; all units listed in `6_3bc_A3_unit_level_all_40.csv`)**
| Comparison | n | Spearman ρ | Exact agreement |
|---|---|---|---|
| `S_oof` (v0 0–4) vs A3 S_body (draft-0.5 0–4) | 40 | 0.31 | 0.38 |
| `S_oof` vs A3 S_head (0–2) | 40 | 0.31 | 0.23 |
| `headline_device_count` vs A3 S_head | 40 | 0.19 | — |
| `D_oof` vs A3 D; proxy vs A3 D | 40 | not estimable (A3 D: 1 non-zero unit) | 0.85 |

**(c) label-source discrepancy:** v0 AI `S` vs A3 S_body ρ = 0.50 (exact 0.43); v0 AI `D` vs A3 D not estimable
(exact 0.88, driven by zeros). Small n, one annotator, different scale versions: descriptive only.

*Note added 2026-11-23 (Phase 4 audit, `models/phase4_abs_v1/audit_20261123b/predicted_vs_label_distribution.csv`):*
"S 3–4 … never predicted" is imprecise.
- S class 3 was predicted once, incorrectly (recall 0 / 10).
- S 4, F 4, D 3 and D 4 are never predicted.
- The "regression to the middle" is conditional: per-class errors move toward the middle, but the overall predicted
  shares of classes 0–2 match the label shares.

The statistics above are unchanged.

## 6.4 Robustness
See 6.1 (cluster-level and short-text variants; event stability). No other variants were run.

## 6.5 Questions that cannot be tested now
| Research question | Data available? | Analysis possible? | Status | Reason |
|---|---|---|---|---|
| ABS–RS relationship | ABS predictions, RS features | yes | **Exploratory only** | neither ABS nor RS is validated |
| Ablation (input) | yes | yes | **Exploratory only** | done (6.2) |
| Component ablation / weight sensitivity | no composite | no | **Not testable with current design** | no composite ABS (P4-SCOPE-01), no outcome |
| Error analysis | v0 labels; A3 (40) | yes | **Exploratory only** | AI labels and one provisional annotator are not ground truth |
| Engagement regression (ABS, RS → engagement) | no engagement variables | no | **Requires additional data collection** | dataset has no shares/likes/comments/views |
| Cross-medium analysis | online news only | no | **Requires additional data collection** | no social/TV data |
| Held-out generalisation of ABS | leave-one-event-out | yes | done in Phase 4 (fails) | — |
| Held-out generalisation of RS | no RS labels | no | **Requires independent human annotation** | RS has no target |
| Research design P1–P5 (entropy, veracity, TTA) | no benchmark, labels or classifier | no | **Requires additional data collection** (Stage 2) | — |
| Independent inter-annotator reliability | A3 only; A4 compromised | no | **Requires independent human annotation** | CAL1-A4-01 |
| Human validation of ABS / RS | none at scale | no | **Requires independent human annotation** | — |
