# Phase 4 — S Model Comparison and Decision Report

**Project:** Beyond Entropy Research  
**Date:** 19 November 2026  
**Status:** Experimental comparison completed. No automated S model approved for final research scoring.

## 1. Purpose

This report consolidates the completed S (Sensationalism) modelling experiments and records the model-selection decision.

The objective is to identify the strongest available benchmark without overstating what the available dataset can establish.

## 2. Data and evaluation basis

The eligible S modelling dataset contains:

- 131 input groups
- 103 content clusters
- Three-fold content-cluster grouped evaluation
- Five S3 examples
- Zero S4 examples

The source-to-input connection audit passed:

- Prediction/allocation join: 131/131
- Fold matches: 131/131
- Label matches: 131/131
- Representative record ID matches: 131/131
- Exact source-title matches: 131/131
- Nonempty source texts: 131/131
- Mismatches: 0

The evaluation is not event-held-out and does not establish generalization to unseen events.

The accepted scores are researcher-accepted AI-assisted proposals, not independently verified human gold labels.

## 3. Experiments

### 3.1 Original TF-IDF Logistic Regression

Historical benchmark, evaluated on 137 inputs before eligibility exclusions.

| Metric | Result |
|---|---:|
| Input accuracy | 0.5401 |
| Input macro-F1 | 0.3213 |
| Input weighted-F1 | 0.5415 |
| Cluster accuracy | 0.5138 |
| Cluster macro-F1 | 0.2747 |

Retained as a historical benchmark, not the preferred current model.

### 3.2 Eligible-only TF-IDF Logistic Regression

Evaluated on the 131 eligible inputs.

| Metric | Result |
|---|---:|
| Accuracy | 0.5344 |
| Macro-F1 | 0.3228 |
| Weighted-F1 | 0.5399 |
| MAE | 0.5267 |
| Within-one accuracy | 0.9389 |
| Quadratic weighted kappa | 0.4666 |

Predicted distribution:

| Class | Count |
|---|---:|
| S0 | 22 |
| S1 | 65 |
| S2 | 44 |
| S3 | 0 |
| S4 | 0 |

This is the strongest current benchmark, but remains weak and unvalidated.

### 3.3 Ordinal TF-IDF

| Metric | Result |
|---|---:|
| Accuracy | 0.3588 |
| Macro-F1 | 0.1575 |
| Weighted-F1 | 0.2459 |
| MAE | 0.8397 |
| Within-one accuracy | 0.8168 |
| Quadratic weighted kappa | 0.1944 |

Predicted distribution:

| Class | Count |
|---|---:|
| S0 | 109 |
| S1 | 6 |
| S2 | 16 |
| S3 | 0 |
| S4 | 0 |

The model collapsed heavily toward S0. Rejected as the primary model.

### 3.4 Frozen sentence embeddings + Logistic Regression

Encoder: `sentence-transformers/all-MiniLM-L6-v2`

- Frozen 384-dimensional embeddings
- Logistic Regression, C=1.0
- Class weighting enabled
- Token-chunked article representation
- Token-count-weighted mean of chunk embeddings
- L2 normalization

The corrected experiment verified a maximum encoded chunk length of 165 tokens against the encoder's 256-token maximum.

| Metric | Result |
|---|---:|
| Accuracy | 0.3511 |
| Macro-F1 | 0.2515 |
| Weighted-F1 | 0.3260 |
| MAE | 0.7634 |
| Within-one accuracy | 0.8931 |
| Quadratic weighted kappa | 0.2725 |

Predicted distribution:

| Class | Count |
|---|---:|
| S0 | 10 |
| S1 | 67 |
| S2 | 47 |
| S3 | 7 |
| S4 | 0 |

Fold results:

| Fold | Training rows | Test rows | Accuracy | Macro-F1 |
|---|---:|---:|---:|---:|
| 1 | 79 | 52 | 0.2308 | 0.2014 |
| 2 | 92 | 39 | 0.4103 | 0.2671 |
| 3 | 91 | 40 | 0.4500 | 0.3219 |

The transformer predicted seven S3 cases, but that alone does not demonstrate correct S3 recognition. Its overall performance was worse than eligible-only TF-IDF on every reported comparison metric.

## 4. Side-by-side comparison

All three principal experiments use the same 131 eligible inputs and the same fold assignments.

| Metric | Eligible TF-IDF | Ordinal TF-IDF | Sentence embeddings |
|---|---:|---:|---:|
| Accuracy | **0.5344** | 0.3588 | 0.3511 |
| Macro-F1 | **0.3228** | 0.1575 | 0.2515 |
| Weighted-F1 | **0.5399** | 0.2459 | 0.3260 |
| MAE | **0.5267** | 0.8397 | 0.7634 |
| Within-one accuracy | **0.9389** | 0.8168 | 0.8931 |
| Quadratic weighted kappa | **0.4666** | 0.1944 | 0.2725 |

**Decision:** eligible-only TF-IDF is the strongest current benchmark. Neither the ordinal model nor sentence embeddings improves on it.

## 5. Error analysis and interpretation

The eligible-only TF-IDF model showed substantial confusion between adjacent classes:

- S1 predicted as S2: 19 cases
- S0 predicted as S1: 16 cases
- S2 predicted as S1: 13 cases
- S0 predicted as S2: 7 cases
- S3 predicted as S2: 4 cases
- S3 predicted as S1: 1 case

Feature inspection suggested substantial dependence on topic and surface vocabulary.

The model can overpredict S in factual breaking-news material, official boilerplate, short summaries, lists and mixed-topic pages. It can underpredict sustained presentation intensity in some technology, danger/rescue, weather-impact and competition coverage.

The sentence-embedding model did not resolve the classification problem.

These findings demonstrate model limitations; they do not prove that the construct itself is invalid.

## 6. Formal model decision

1. Retain eligible-only TF-IDF as the current S benchmark.
2. Retain original TF-IDF results as a historical comparison.
3. Reject ordinal TF-IDF as the primary model because of poor performance and collapse toward S0.
4. Reject frozen sentence embeddings plus Logistic Regression as the primary model because they underperformed eligible-only TF-IDF.
5. Do not describe any of these models as a validated automated S scoring system.
6. Do not use model predictions as replacements for researcher-accepted scores or independently verified human labels.
7. Preserve all experiment artifacts, source data, labels, eligibility decisions and fold assignments.

## 7. Limitations carried into later phases

- Accepted scores are researcher-accepted AI-assisted proposals, not independently verified human gold labels.
- The eligible sample is small.
- Only five S3 examples and no S4 examples are available.
- Evaluation is grouped by content cluster, not event-held-out.
- Rare-class estimates are unstable.
- The experiments do not establish construct validity or generalization to unseen events.
- The transformer used frozen embeddings and was not fine-tuned.
- Model performance cannot repair uncertainty in the underlying annotation process.

Phase 5 and Phase 6 must preserve these limitations. S must not be treated as a fully validated automated measurement.

## 8. Output artifact locations

**Eligible-only TF-IDF**

`models/phase4/S_baseline_eligible/`

**Ordinal TF-IDF**

`models/phase4/S_ordinal_baseline/`

**Sentence embeddings**

`models/phase4/S_sentence_embeddings/`

The sentence-embedding folder contains the embeddings, out-of-fold predictions, evaluation JSON, fold models and experiment report.

## 9. Closure statement

The S modelling comparison is complete as an experimental workstream.

Eligible-only TF-IDF is retained as a weak benchmark. Ordinal TF-IDF and frozen sentence embeddings are rejected as primary models.

**Automated S scoring remains unvalidated. This is an open research limitation, not a solved component.**

The next Phase 4 priority is completing F calibration, text-quality decisions and model evaluation while preserving the S decision.