# S Targeted Error Review ? Consolidated Findings

## Scope and provenance

- Source file: `models/phase4/S_baseline/S_targeted_error_review_fulltext.csv`
- Model-error input groups: **63**
- Unique content clusters: **53**
- Publication records represented by the source rows: **101**
- Unique representative record IDs: **63**
- Rows with `needs_review=True`: **45**
- Qualitative findings are review observations, not new annotations or replacement labels.
- The review was not independent multi-annotator validation.
- No accepted S score was changed by this consolidation.

## Model error distribution

| Error type | Input groups |
|---|---:|
| S0_PREDICTED_AS_S1 | 19 |
| S1_PREDICTED_AS_S2 | 17 |
| S2_PREDICTED_AS_S1 | 15 |
| S0_PREDICTED_AS_S2 | 6 |
| S3_PREDICTED_AS_S2 | 4 |
| S3_PREDICTED_AS_S1 | 1 |
| S1_PREDICTED_AS_S0 | 1 |

## Qualitative review findings

| Finding | Representative input groups |
|---|---:|
| Defensible overprediction | 20 |
| Plausible underprediction | 12 |
| Borderline / syndicated cluster | 7 |
| Borderline | 6 |
| Input-type confound | 4 |
| Incomplete text | 3 |
| Label ambiguity | 3 |
| Confirmed text contamination | 2 |
| Borderline / plausible underprediction | 1 |
| Text-quality concern | 1 |
| Borderline / input confound | 1 |
| Borderline / defensible overprediction | 1 |
| Borderline / short text | 1 |
| Defensible overprediction / low confidence | 1 |

## Repeated content clusters

Repeated clusters must not be treated as independent examples.

| Content cluster | Input groups | Publication records |
|---|---:|---:|
| `d900927a4bd982f5e1934739a2f314fe09a470d109c558fb36ea82d818328b29` | 2 | 2 |
| `0a92cbef25bcbc316efed1f134b418b51d663214ebc1069ae715f2d757db2b45` | 3 | 3 |
| `4f47bd56e2d3b1df39826bf58b73842b12749a11fab72c2a35c7cb86b1367e7e` | 2 | 3 |
| `966491d6054a629280226ce4aa8a74d45c604c3b98c6d05211e503c0f383d289` | 7 | 7 |

## Text-quality and input-type findings

- Confirmed contaminated-text representatives: **2** (459, 461)
- Incomplete-text representatives: **3** (521, 545, 683)
- Mixed/aggregator/newsletter input confounds: **4** (388, 446, 487, 615)
- Confirmed contamination is not a reason to delete or rescore the original source record.
- Any exclusion from model input must follow a documented eligibility rule and preserve the original record.

## Interpretation

The qualitative review suggests several recurring error mechanisms:

1. Breaking-news and disaster vocabulary can be mistaken for sensational presentation.
2. Weather alerts and official safety language can trigger overprediction.
3. Short factual summaries and results lists can be over-scored.
4. Newsletters, aggregators and mixed-topic pages may not be comparable to single-article inputs.
5. Sustained competitive, danger or uncertainty framing may be under-detected.
6. Adjacent S categories (especially S0/S1 and S1/S2) are difficult to distinguish reliably.

These are qualitative diagnostic patterns, not proof that every accepted score is correct.

## Model decision

**Decision: retain the TF-IDF + Logistic Regression model as a weak baseline; do not approve it as a final S model.**

The baseline outperformed the most-frequent dummy classifier, but its reported macro-F1 was approximately 0.321 and it did not correctly identify S3 examples. There were no S4 examples in the evaluation set. These limitations prevent a claim of robust ordinal performance.

**Do not tune hyperparameters solely to increase the current score.** First establish text eligibility rules and a defensible handling strategy for borderline labels, then compare a new model under the same leakage-safe grouped evaluation design.

## Research qualification

The target scores are researcher-accepted AI-assisted proposals, not independently verified human gold labels. The qualitative error review is also not independent inter-annotator validation. Report this limitation wherever model performance is presented.

## Preservation and audit

- Original source CSV was read only.
- Original prediction files and fitted model were not modified.
- This consolidated CSV adds review metadata; it does not replace original scores.
- `score_changed_by_review` is false for every row.
- `review_is_independent_annotation` is false for every row.
