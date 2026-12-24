# WP5 — Implementation Report (Phase 4 v1)

Authoritative run: `models/phase4_abs_v1/run_20261122b/` (`run_20261122/` is the first run, before the cosine-clipping
fix; identical metrics for C1, C2, C3-classifier and all AUCs; kept unchanged). All results:
**EXPERIMENTAL — NOT VALIDATED** (targets are AI-assisted labels).

Evaluation: 5-fold CV grouped by content cluster (seed 20261122), hyperparameters fixed a priori; majority-class
baseline per fold; 95 % CIs by cluster bootstrap (1,000 resamples); leave-one-event-out (LOEO) on the 6 events with
≥ 20 units. Macro-F1 is over classes present in the data.

## C1 Sensationalism — TF-IDF + logistic regression (544 units)
| | Accuracy | Macro-F1 [95 % CI] | QWK [95 % CI] |
|---|---|---|---|
| Model (CV) | 0.566 | 0.327 [0.292, 0.441] | 0.420 [0.316, 0.520] |
| Majority baseline | 0.551 | 0.142 | — |
| LOEO mean (6 events) | — | 0.246 | per event 0.02–0.48 |

Per-class F1: 0 = 0.54, 1 = 0.64, 2 = 0.46, 3 = 0.00 (n 10), 4 = 0.00 (n 1). On held-out E008 accuracy 0.31 vs
majority 0.66. **Accuracy barely exceeds the majority baseline; the model does not generalise across events.**

## C2 Framing intensity — TF-IDF + logistic regression (542 units)
| | Accuracy | Macro-F1 [95 % CI] | QWK [95 % CI] |
|---|---|---|---|
| Model (CV) | 0.555 | 0.428 [0.383, 0.470] | 0.536 [0.451, 0.608] |
| Majority baseline | 0.434 | 0.121 | — |
| LOEO mean | — | 0.213 | per event 0.05–0.27 |

Best within-pool agreement of the components, but it falls sharply on held-out events, indicating event/topic
learning. Construct withdrawn in draft-0.5.

## C3 Headline–body alignment (545 units)
(a) Label-free similarity proxy vs v0 D (AUC for D ≥ 1 vs 0, lower similarity predicting misalignment):

| Proxy | Spearman ρ with D | AUC [95 % CI] |
|---|---|---|
| TF-IDF cosine headline–lead | 0.000 | 0.499 [0.418, 0.575] |
| TF-IDF cosine headline–body | 0.029 | 0.478 [0.409, 0.548] |
| SBERT cosine headline–lead | −0.051 | 0.541 [0.469, 0.605] |
| SBERT cosine headline–body | 0.008 | 0.494 [0.419, 0.566] |

**No proxy tracks D (all AUC CIs include 0.5).** Similarity does not operationalise the D construct in this corpus.

(b) TF-IDF + logistic regression on v0 D: accuracy 0.776 (below the majority baseline 0.848), macro-F1 0.258
[0.227, 0.369] vs baseline 0.184, QWK 0.250 [0.134, 0.372]; LOEO QWK = 0.00 for every event (predicts the majority
class on unseen events). **Not usable.**

## C4 Presentation formatting (label-free, 544 units)
Features computed for all units. Rare in this corpus (units with a non-zero value): headline exclamation 4, emoji 1,
repeated punctuation 0 (no variation), question 30, urgency terms 50, all-caps words 42 (includes acronyms).
Association with v0 S (Spearman): headline length ρ = 0.17, question ρ = 0.15, exclamations ρ = 0.12, all-caps words
ρ = −0.13 (acronyms), urgency terms ρ = −0.00, **device count ρ = 0.007** (Kruskal across S levels p = 0.043).
**Implemented as a descriptive feature set; it is not an engagement model and shows no meaningful convergence with S.**

## Composite
Not implemented (researcher decision; WP4). `composite()` raises an error.

## Comparison with the earlier S models
The 19 Nov S models (accuracy 0.540 / 0.534, macro-F1 0.321 / 0.323) used a different unit pool (137 groups) and, for
the "eligible" model, post-hoc eligibility rules; their training code is not in the repository. They are not directly
comparable with v1 and are left unchanged.
