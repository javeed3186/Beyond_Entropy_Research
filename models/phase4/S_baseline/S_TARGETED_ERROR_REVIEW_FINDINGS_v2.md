# S Targeted Error Review - Consolidated Findings (v2)

## 1. Scope and provenance

Source dataset:
`S_targeted_error_review_fulltext.csv`

Consolidated register:
`S_targeted_error_review_consolidated.csv`

The model-error source contains:

- 63 misclassified input groups.
- 53 unique content clusters.
- 101 publication records represented.
- 63 unique representative record IDs.
- 45 input groups flagged `needs_review=True`.
- 18 input groups flagged `needs_review=False`.

The qualitative review process inspected 64 publication-record entries across submitted review batches. This is a review-history count, not a count of independent content clusters. Repeated publications and previously reviewed examples must not be treated as independent observations.

The 64-entry review history and the 63 representative model-error rows are different units of accounting. The source rows represent 101 publication records in total.

## 2. Cluster-level audit

The 63 input groups resolve to 53 unique content clusters:

- 49 clusters have one input group.
- 4 clusters have multiple input groups.
- No content cluster has conflicting qualitative findings across its input groups.

Repeated clusters:

| Content group | Input groups | Publication records |
|---|---:|---:|
| Hurricane Genevieve, records 37-39 | 3 | 3 |
| Oscars coverage, records 646/652 and 702 | 2 | 3 |
| NBC Oscars syndicated coverage, records 628-634 | 7 | 7 |
| Oscars coverage, records 693 and 700 | 2 | 2 |

These repeated cases must not be counted as independent content examples.

## 3. Qualitative findings by input group

| Finding | Input groups |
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

## 4. Qualitative findings by unique content cluster

| Finding | Unique clusters |
|---|---:|
| Defensible overprediction | 19 |
| Plausible underprediction | 11 |
| Borderline | 6 |
| Input-type confound | 4 |
| Incomplete text | 3 |
| Confirmed text contamination | 2 |
| Label ambiguity | 1 |
| Borderline / syndicated cluster | 1 |
| Borderline / plausible underprediction | 1 |
| Text-quality concern | 1 |
| Borderline / input confound | 1 |
| Borderline / defensible overprediction | 1 |
| Borderline / short text | 1 |
| Defensible overprediction / low confidence | 1 |
| **Total** | **53** |

The cluster-level distribution uses one finding per unique content cluster. The four repeated clusters have consistent findings across their input groups.

## 5. Text-quality and input-type concerns

Confirmed text contamination:
- Record 459: Daisy Chain festival title with unrelated article material in the body.
- Record 461: Cheap dates title with multiple unrelated articles in the body.

Incomplete or truncated text:
- Record 521: approximately 596 characters.
- Record 545: approximately 946 characters.
- Record 683: approximately 426 characters.

Mixed-content or input-type confounds:
- Record 388: multi-topic news aggregator.
- Record 446: mixed-topic newsletter.
- Record 487: radio/news aggregation format.
- Record 615: mixed-topic technology newsletter.

Other text-quality concern:
- Record 354: inconsistent death counts and confusing body details.

These findings do not authorize deletion or rescoring. Any model-input exclusion must be implemented in a separate derivative dataset with explicit reasons and preserved source records.

## 6. Main diagnostic patterns

The qualitative review suggests:

1. Breaking-news and disaster vocabulary can be mistaken for sensational presentation.
2. Weather alerts and official safety language can trigger overprediction.
3. Short factual summaries and results lists can be over-scored.
4. Newsletters, aggregators and mixed-topic pages can be unsuitable inputs for a single-article construct.
5. Sustained competitive, danger or uncertainty framing may be under-detected.
6. Adjacent S categories, particularly S0/S1 and S1/S2, are difficult to distinguish.

These are diagnostic observations, not proof that every accepted score is correct.

## 7. Baseline model decision

Retain TF-IDF + Logistic Regression as the first S baseline, but do not approve it as the final S model.

Reported first-run results:

- Input-group accuracy: approximately 0.540.
- Input-group macro-F1: approximately 0.321.
- Cluster-level macro-F1: approximately 0.275.
- Dummy baseline accuracy: approximately 0.321.
- No correctly identified S3 examples.
- No S4 examples in the evaluation set.

The model shows signal beyond the dummy baseline but has weak and uneven class performance.

Do not tune parameters merely to increase the reported metrics. First establish defensible input eligibility rules, then conduct the next controlled experiment using leakage-safe content-cluster grouping.

## 8. Research limitations

The target labels are researcher-accepted AI-assisted proposals, not independently verified human gold labels.

The qualitative error review is not independent multi-annotator validation. Review confidence describes confidence in the qualitative observation, not certainty that the accepted score is correct.

Performance claims must retain these qualifications.

## 9. Preservation and audit

- Original model-error source CSV was not modified.
- Original model predictions were not modified.
- Original accepted S scores were not modified.
- The consolidated register adds qualitative metadata only.
- No independent human annotation is claimed.
- No cluster has conflicting qualitative findings in the completed cluster-level audit.
- The original report and CSV remain preserved.

## 10. Decision and next work

The S targeted error-review consolidation is structurally complete and the cluster consistency check passed.

Next:
1. Define S text-input eligibility rules.
2. Create a documented eligible-data derivative without deleting source records.
3. Re-evaluate the eligible sample and its class distribution.
4. Run the next S model experiment under grouped evaluation.
5. Compare it against the original TF-IDF and dummy baselines.
6. Report per-class metrics, confusion matrices and limitations.

The S model remains a research baseline, not a validated final classifier.
