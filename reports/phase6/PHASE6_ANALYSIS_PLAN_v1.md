# Phase 6 — Exploratory Analysis Plan (v1, frozen 2026-11-23)

Frozen and hashed (`PHASE6_ANALYSIS_PLAN_v1.sha256`) **before** any Phase 6 statistic was computed. The hash is an
integrity safeguard; it does not make the methods valid. **Every analysis here is EXPLORATORY.** No confirmatory
hypothesis exists for this corpus (the research design's P1–P5 belong to Stage 2 on a veracity benchmark).
Any analysis not listed here will not be reported as a Phase 6 finding.

## 0. Prerequisites (checked by the analysis script; any failure stops the affected analysis)
| # | Check |
|---|---|
| P1 | this plan's SHA-256 equals the recorded hash |
| P2 | frozen dataset SHA-256 `3f9c81f0…`; Phase 4 run `models/phase4_abs_v1/run_20261122b` manifest present; Phase 5 run `models/phase5_rs_v1/run_20261123` manifest present with RS spec hash `03c2df70…` |
| P3 | every ABS/RS row keyed by an `input_group_id` that exists in the Phase 4 unit definition; no duplicate keys |
| P4 | ABS supervised outputs used are **out-of-fold** predictions only (never the final all-unit models) |
| P5 | A3 comparisons use only `returned_ORIGINAL/A3` (SHA-256 `1bf9b780…`); the compromised A4 file is never read |

## 1. Data and variables
- Units: Phase 4 input groups (548; content clusters 517; 9 events). S/F/D ABS outputs exist for 544 / 542 / 545 units
  (label-conflict groups excluded in Phase 4).
- ABS indicators (6): `S_oof` (C1), `F_oof` (C2), `D_oof` (C3b), `cos_headline_lead` (C3a TF-IDF),
  `sbert_cos_headline_lead` (C3a SBERT), `headline_device_count` (C4).
- RS features (11): all RS features except the size counts `n_words`, `n_sentences`.
- Provisional human reference: A3 Calibration Round 1 return (40 units, draft-0.5 scales; provenance and
  self-declaration unverified; not ground truth).
- Missing data: pairwise-complete cases per analysis; no imputation; counts reported.

## 2. Analyses (executed in this order)

**6.1 ABS–RS associations (exploratory association).** For each of 6 ABS indicators × 11 RS features (66 pairs):
Spearman ρ over input groups; 95 % CI by content-cluster bootstrap (1,000 resamples, seed 20261122); asymptotic
p-value with Holm adjustment across the 66 pairs (secondary only: units within clusters/events are not independent).
Interpretation by effect size and CI, not by p. No causal interpretation.

**6.2 Input ablation (exact specification in the roadmap §5a).** C1, C2, C3b; variants headline+body (reference),
headline-only, body-only; the Phase 4 v1 model and its identical 5 content-cluster folds; out-of-fold accuracy,
macro-F1 (present classes), QWK; paired content-cluster bootstrap (1,000, seed 20261122) of the difference variant −
reference for macro-F1 and QWK. Component ablation and RS feature-group sensitivity are **not performed** (§5a).

**6.3 Error analysis.**
- (a) Phase 4 out-of-fold predictions vs v0 AI-assisted labels for C1, C2, C3b: error rate and signed error
  (over-/under-prediction) by true class, by event (events ≥ 20 units), by body-length tertile (`n_words`), and by
  syndication (`n_records` > 1 vs = 1). These are discrepancies from AI-assisted labels, not errors against truth.
- (b) Discrepancies relative to the provisional A3 reference on the 40 calibration units (each unit mapped to the
  input group containing its representative record): `S_oof` vs A3 `S_body` and vs A3 `S_head`; `D_oof` vs A3 `D`;
  `cos_headline_lead` vs A3 `D`; `headline_device_count` vs A3 `S_head`. Reported as cross-tabulations; Spearman ρ only
  where each variable has ≥ 5 units outside its modal value, otherwise "not estimable". F is not compared (v0 F
  intensity and draft-0.5 F1–F5 are different constructs). Scale differences (v0 0–4 vs draft-0.5) are stated.
- (c) Label-source discrepancy on the same 40 units: v0 AI-assisted `final_S` vs A3 `S_body`, `final_D` vs A3 `D`
  (same reporting rule). Descriptive only; neither source is ground truth.
- Cases are listed by item/unit ID **in full** for (b) and (c) (no cherry-picking); for (a) only aggregate tables.

**6.4 Robustness / sensitivity (of 6.1 only).**
- (a) Content-cluster level: one input group per content cluster (lowest representative record ID).
- (b) Excluding very short bodies (`n_words` < 100), where per-1,000-word rates are unstable.
- (c) Event stability: Spearman ρ within each event with ≥ 20 units; median and range reported.
No other robustness variants. A 6.1 association is called "stable" only if its sign is the same and its CI excludes 0
in the main analysis and in both (a) and (b).

**6.5 Untestable questions matrix** (engagement regression, cross-medium, held-out generalisation of RS, weight
sensitivity, P1–P5, independent reliability, human validation) with reasons.

## 3. Reporting
Effect sizes with 95 % CIs; counts of units per analysis; all 66 associations reported (not only notable ones);
exploratory label on every table. Seeds: 20261122. Output: `models/phase6_v1/run_<date>/`; report
`reports/phase6/PHASE6_EXPLORATORY_RESULTS.md`.

## 4. Limitations fixed in advance
ABS outputs are predictions of AI-assisted labels and are not validated; RS features are unvalidated surface indicators;
A3 is a single provisional annotator on 40 units; units are clustered by event and syndication; many comparisons
(66) — findings are hypothesis-generating only.
