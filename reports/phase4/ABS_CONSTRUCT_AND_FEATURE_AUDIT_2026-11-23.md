# ABS — Construct, Feature, Model and Error-Analysis Audit (2026-11-23)

Scope: the Phase 4 v1 prototype as implemented. The authoritative run is `models/phase4_abs_v1/run_20261122b`.
Nothing was refitted or re-thresholded, and no feature was removed.

New evidence:
- `models/phase4_abs_v1/audit_20261123b/`, from `scripts/phase4_abs/audit_feature_diagnostics_20261123.py`. The
  first run, `audit_20261123`, is superseded.
- Phase 6 results in `models/phase6_v1/run_20261123c/`.

Every label referred to below is a v0 **AI-assisted** label. Nothing here is human validation.

Problem types are kept separate: **[SW]** software defect; **[ST]** statistical weakness; **[CV]** construct-validity
weakness; **[HV]** no human-validation evidence.

## 1. Construct audit (P4-1)

### What ABS claims to measure
"Attention-oriented news presentation", as four separate indicators with **no composite** (WP1). The four are
sensationalism (C1), framing intensity (C2), headline–body alignment (C3) and presentation formatting (C4).

### What it measures operationally
| Component | What it actually computes |
|---|---|
| C1, C2, C3b | the **predicted v0 AI-assisted label** for each article, from a bag-of-words classifier on headline + body |
| C3a | lexical (TF-IDF) and semantic (SBERT) **similarity** between headline and lead/body |
| C4 | counts of surface typographic devices |

### Alignment between construct and implementation
| Component | Theory → operation | Verdict |
|---|---|---|
| C1 | presentation devices → word n-grams predicting an AI label | **[CV]** The model learns event vocabulary and length as well as devices. Its predictions depend on event about twice as strongly as the labels do (η²_H 0.150 vs 0.079). It is a proxy for the AI labeller's S, not for presentation devices. |
| C2 | framing strength → n-grams predicting AI F | **[CV]** The construct was withdrawn by the codebook (DP-F1). Predictions depend on event far more than the labels do (η²_H **0.602** vs 0.167). C2 mostly encodes **which event an article is about**. |
| C3b | headline–body misalignment → n-grams of headline and body **concatenated** | **[CV], by design:** a bag of words over the concatenation has no notion of which words come from the headline, so it **cannot represent a headline–body relation**. Phase 6 confirms this: removing the headline changes nothing (Δ macro-F1 −0.000 [−0.003, 0.003]). Predictions also depend on event and outlet much more than the labels do (event η²_H 0.228 vs 0.035; domain η²_H 0.165 vs 0.001). |
| C3a | alignment → similarity | **[CV]** Similarity is not alignment. It does not separate v0 D > 0 from D = 0 (AUC 0.48–0.54, every CI includes 0.5), and it depends strongly on outlet (domain η²_H 0.38–0.46: house headline styles). |
| C4 | attention-oriented typography | **[CV]/[ST]** The devices are rare in this mainstream corpus: exclamation in 0.7 % of headlines, emoji in 0.2 %, repeated punctuation in 0 %. Device count vs v0 S: ρ = 0.007. The features are interpretable but barely vary. |

**Is ABS interpretable?** Each C4 feature and each C3a value is interpretable as what it literally is. C1, C2 and C3b
can be read only as "what the AI labeller would probably have said", and they carry a strong event signal. **None of
them measures attention bias as theorised.**

**Is the operationalisation defensible?** As an exploratory prototype that is clearly labelled, yes. As a measure of
the construct, no.

## 2. Feature-level audit (P4-2)
Columns:
- ρ_len = Spearman ρ with body length (95 % CI, content-cluster bootstrap);
- ρ_hl = Spearman ρ with headline length;
- η²_ev = event dependence (single events with ≥ 20 units);
- η²_dom = outlet dependence (domains with ≥ 5 units).

The source is `audit_20261123b/feature_diagnostics.csv`.

| Feature | Operational definition | Non-zero | ρ_len | ρ_hl | η²_ev | η²_dom | Theoretically justified? | What it actually captures / confounds |
|---|---|---|---|---|---|---|---|---|
| *v0 S label (reference)* | AI-assisted | 80 % | 0.33 | 0.17 | 0.079 | 0.148 | — | the target already depends on length |
| `S_oof` (C1) | TF-IDF + LR prediction | 78 % | 0.29 [0.17, 0.41] | 0.21 | 0.150 | 0.177 | partly | AI-label proxy; event amplification; length |
| *v0 F label (reference)* | AI-assisted | 95 % | 0.45 | 0.03 | 0.167 | 0.025 | — | target depends on length |
| `F_oof` (C2) | TF-IDF + LR prediction | 95 % | 0.25 [0.15, 0.35] | −0.03 | **0.602** | 0.261 | no (construct withdrawn) | mainly **event identity** |
| *v0 D label (reference)* | AI-assisted | 15 % | 0.10 | 0.16 | 0.035 | 0.001 | — | — |
| `D_oof` (C3b) | TF-IDF + LR on concatenated text | 15 % | 0.11 [0.02, 0.19] | 0.27 | 0.228 | 0.165 | no (cannot relate headline to body) | event, outlet and headline length |
| `cos_headline_lead` (C3a) | TF-IDF cosine, headline vs first 3 sentences | — | −0.19 [−0.27, −0.10] | 0.24 | 0.151 | **0.462** | weakly | lexical overlap; outlet headline style; longer bodies → lower similarity |
| `cos_headline_body` | TF-IDF cosine, headline vs body | — | −0.32 | 0.36 | 0.186 | 0.380 | weakly | as above, more length-dependent |
| `sbert_cos_headline_lead` | SBERT cosine | — | −0.14 | 0.26 | 0.139 | 0.388 | weakly | semantic overlap; outlet style |
| `sbert_cos_headline_body` | SBERT cosine | — | −0.12 [−0.24, 0.03] | 0.36 | 0.198 | 0.225 | weakly | — |
| `headline_words` | word count | 100 % | −0.01 | — | 0.204 | 0.403 | as a covariate only | outlet style |
| `headline_upper_letter_ratio` | share of capitals | 100 % | −0.05 | −0.13 | 0.113 | **0.422** | weakly | **title-case house style** (outlet), not emphasis |
| `headline_allcaps_words_4plus` | words of 4+ capitals | 7.7 % | −0.18 | 0.01 | 0.099 | 0.009 | weakly | includes acronyms (NASA, GOOGLE); no acronym list |
| `headline_exclamations` | count of `!` | 0.7 % | — | — | 0.001 | 0.000 | yes | too rare to be informative |
| `headline_question` | `?` present | 5.5 % | 0.08 | 0.11 | 0.000 | 0.000 | partly | questions are also neutral explainers |
| `headline_repeated_punct` | `!!`, `?!` etc. | **0 %** | — | — | — | — | yes | **constant in this corpus**: carries no information |
| `headline_urgency_terms` | 13-term lexicon | 9.2 % | 0.08 | 0.10 | 0.053 | 0.000 | partly | context-free: "live" 18 headlines, "updates" 13 (live blogs and events, not urgency framing) |
| `headline_emoji` | Unicode So > U+2000 | 0.2 % | — | — | — | — | yes | too rare |
| `headline_digits` | any digit | 46 % | 0.00 | −0.11 | 0.150 | 0.063 | **no** | numbers, dates, product names |
| `body_exclamations_per_1k_words` | rate | 13.8 % | 0.20 | −0.15 | 0.193 | 0.178 | partly | quotations and genre (opinion, sport) |
| `body_allcaps_words_4plus_per_1k` | rate | 56 % | 0.03 | 0.04 | 0.156 | 0.231 | weakly | acronyms and tickers; outlet style |
| `body_emoji_per_1k_words` | rate | 2.4 % | 0.03 | — | 0.001 | 0.007 | yes | too rare |
| `headline_device_count` (C4 summary) | number of 6 headline flags > 0 | 21 % | −0.02 | 0.12 | 0.054 | 0.027 | unweighted, not validated | dominated by urgency terms, questions and acronyms |

Findings:
- **Redundancy.** No pair of C4 features has |ρ| ≥ 0.7. However, `headline_repeated_punct` is constant, and
  `headline_device_count` partly duplicates its inputs by construction.
- **Weakly justified features.**
  - `headline_digits` has no theory linking it to attention bias.
  - `headline_upper_letter_ratio` captures outlet capitalisation conventions.
  - The urgency lexicon is context-free.
- **Length.** C1, C2 and C3a are length-related, and so are the S and F labels themselves. A validation must control
  for length (protocol §6.3).
- **Event and topic.** C2, C3b and C1 amplify event dependence relative to their targets (above). This is shortcut
  learning, and it agrees with the leave-one-event-out failure (Phase 4 WP6).
- **Source.** The C3a similarities, the headline style features and the C3b predictions depend strongly on outlet.
- **Decision.** No feature was removed. Removing or redefining features is a methodological decision, to be made
  against **human** labels (readiness checklist, item M3). It is not made here.

## 3. Score and model audit (P4-3)
| Check | Result | Type |
|---|---|---|
| Composite / weighting / normalisation | none exists; `composite()` raises (tested) | — (by decision P4-SCOPE-01) |
| Leakage | TF-IDF is fitted inside each fold (pipeline); folds are grouped by content cluster; 0 clusters across folds; leave-one-event-out refuses shared clusters (tested) | none found |
| C3a vectoriser | fitted on all headlines and bodies with no labels (transductive, label-free) | acceptable; documented |
| Circularity | C1/C2/C3b targets are AI labels, and C1/C2/C3b "validation" uses the same labels | **[HV]** circular as evidence of validity: it measures agreement with the labeller, not with the construct |
| Target encoded in features | no label-derived feature; C4 `S_label` column is kept for association only and is not used as input | none |
| Boundary behaviour | cosine clipped to [0, 1] (fix from 2026-11-22); empty headline/body refused; no imputation | correct |
| Thresholds | none (argmax class prediction; class_weight balanced) | — |
| Collapse to the middle | **conditional**: low classes over-predicted, high classes under-predicted (S class 0 recall 0.57; S class 2 recall 0.48). **Marginal** distribution of classes 0–2 is preserved (S predicted 22 / 53 / 24 % vs labels 20 / 55 / 22 %) | [ST] |
| Classes never predicted | S 4; F 4; D 3 and 4. S 3 predicted once and never correctly (recall 0 / 10) | [ST]: too few training examples (S 3: 10; F 4: 9; D 3–4: 4) |
| Interpretation of output classes | the classes are v0 AI-label classes (0–4); draft-0.5 human scales differ (S_head 0–2, D 0–2) | [CV]/[HV]: no direct mapping; see protocol §5 |
| Software defects | **none found** in this audit. 31 / 31 tests pass (21 existing + 10 new for the validation harness); the rerun reproduces the outputs | — |

## 4. Error-analysis reassessment (P4-4)
| Earlier finding | Verified? | Precise statement |
|---|---|---|
| Regression to the middle (Phase 6 §6.3a) | **yes, conditionally** | errors move extreme labels toward 1–2; the overall prediction distribution of classes 0–2 matches the labels |
| "S 3–4 and F 4 never predicted" (Phase 6 §6.3a) | **slightly imprecise** | S 3 was predicted once (incorrectly); S 4, F 4, D 3 and D 4 are never predicted. Recall is 0 for all of them |
| Body carries all signal (Phase 6 §6.2) | yes | headline-only loses macro-F1 0.05 (S) / 0.10 (F) / 0.04 (D); body-only loses ≈ 0 |
| D classifier cannot model headline–body misalignment | **yes, and explained by the implementation** | the concatenated bag of words has no headline/body distinction (§1) |
| Event-specific failure | yes | leave-one-event-out fails for every supervised component (e.g. C1 E008 accuracy 0.31 vs baseline 0.66; C3b QWK 0 on every event) |
| Event shortcut | **new, quantified** | prediction event η²_H exceeds label event η²_H: S 0.150 / 0.079, F 0.602 / 0.167, D 0.228 / 0.035 |

## 5. What ABS can and cannot currently do
- **Can:** produce reproducible, clearly labelled exploratory indicators:
  - predicted AI labels, which are weak and event-bound;
  - headline–body similarity values;
  - surface typography counts.
- **Cannot:**
  - measure attention bias, sensationalism, framing or misalignment as human readers would judge them;
  - generalise to new events;
  - model headline–body relations (C3b);
  - support a composite score.

## 6. Status
| Item | Status |
|---|---|
| Construct audit | COMPLETED (documented assessment) |
| Feature audit | COMPLETED (documented assessment with diagnostics) |
| Score and model audit | COMPLETED |
| Error-analysis reassessment | COMPLETED |
| Empirical construct validation | **BLOCKED**: no valid independent human labels |
