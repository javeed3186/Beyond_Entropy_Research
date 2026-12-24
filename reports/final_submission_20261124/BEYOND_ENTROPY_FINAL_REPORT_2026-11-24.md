# Measuring News Presentation Features for Reliability-Aware Learning: A Pilot Measurement and Exploratory Modelling Study

**Beyond Entropy Research — Stage 1 report (submission version, 24 November 2026)**

---

## Abstract

Entropy-based selection of pseudo-labels in test-time adaptation assumes that confident predictions are usually
correct. The project behind this report proposes that journalistic presentation features might help identify confident
errors that entropy misses. Before that proposition can be tested, the presentation features themselves must be
measurable. This report presents Stage 1 of that work: a measurement and exploratory modelling study of three
article-level constructs.
- **Sensationalism (S):** attention-intensifying presentation.
- **Framing (F).**
- **Headline–body misalignment (D).**

**Corpus.** 759 English-language online news articles about nine news events were collected through GDELT. 733 were
eligible for analysis. All corpus labels are AI-assisted decisions approved by the researcher. They are not
independent human annotations.

**Human agreement.** Agreement was examined in two separate exercises.
- A pilot (two annotators, 40 items, unapproved codebook draft-0.4) showed high agreement: Krippendorff's α of 1.00,
  0.88 and 0.92 for headline S, body S and D. The pilot has provenance limitations.
- The first calibration round of the revised codebook (draft-0.5; two annotators, 40 units; provisional) showed low
  agreement: α 0.25, 0.28 and 0.10. Only one framing item (F1, α 0.84) reached a minimal level. No construct met the
  pre-specified reliability criterion.

**Event comparisons** of the AI-assisted labels showed differences across six events. The sensationalism difference
largely disappeared after syndicated duplicates were removed (η²_H 0.23 → 0.04). The framing difference remained
(about 0.15–0.18).

**Computational proxies.** Four separately evaluated text-based components (the Attention-Bias Score, ABS) reproduced
the AI-assisted labels only weakly (macro-F1 0.26–0.43). They failed on held-out events and relied on event-specific
content. They were almost unrelated to five-rater human clickbait judgments in an external corpus (ρ ≤ 0.09). A feature-only prototype of a Reason Score (RS) was implemented, but no score was defined.

**Conclusion.** The constructs and their computational proxies are not yet validated. The study contributes a
documented, reproducible measurement pipeline, an explicit account of where measurement fails, and a reduced validation
design for the next stage.

---

## 1. Introduction

### 1.1 Background and motivation
Test-time adaptation methods such as Tent update a model at deployment by minimising prediction entropy. They rest on
the assumption that more confident predictions are more often correct (Wang et al., 2021). Under distribution shift,
calibration degrades (Ovadia et al., 2019), so low-entropy predictions can still be wrong. Models trained for
veracity classification may also rely on shortcuts (Geirhos et al., 2020). Stylistic properties of news text are a
plausible shortcut, since fake and real news differ systematically in title and body style (Horne & Adalı, 2017). If
a model is confidently wrong where style and truth disagree, entropy cannot flag those cases.

The broader project therefore asks whether journalistic presentation features help locate confident pseudo-label
errors that entropy misses. Testing that proposition requires presentation features that are defined and measured
independently of veracity, and measured reliably. This report covers that prerequisite.

### 1.2 Problem statement
- **Sensationalism** separates sensational form from content (Grabe et al., 2001).
- **Framing** concerns problem definition, causal interpretation, moral evaluation and remedy (Entman, 1993).
- **Headline–body incongruity** is an established construct in misinformation research (Yoon et al., 2019).

Each requires an operational definition that annotators can apply consistently, without judging the truth of the
article. Without that, any later association between these features and model errors cannot be interpreted.

### 1.3 Objectives and research questions
The study pursues four questions within a fixed pilot corpus:

- **RQ1 (measurement).** Can S, F and D be applied by independent human annotators with acceptable agreement?
- **RQ2 (description).** How are the AI-assisted S, F and D labels distributed, and do they differ between news events
  once syndicated duplicates are accounted for?
- **RQ3 (computational proxies).** Can text-based components reproduce the labels, and do they generalise to news
  events not seen in training?
- **RQ4 (exploratory).** How do presentation-oriented proxies (ABS) relate to surface indicators of sourcing and
  argument structure (the RS feature prototype)?

Out of scope, and treated as future work (§9):
- the hypotheses about entropy-based pseudo-label selection under distribution shift;
- engagement and cross-medium analyses.

These need a veracity benchmark and data that the pilot corpus does not contain.

### 1.4 Contributions
1. A reproducible collection, deduplication and labelling pipeline for a 759-article multi-event news corpus, with
   hashed, frozen data.
2. Codebook draft-0.5. It defines sensationalism by observable presentation devices rather than by truth, splits
   headline from body sensationalism, recasts framing as Entman's four functions plus one-sidedness, and uses a
   three-level misalignment scale.
3. Human-agreement evidence from a pilot and a first calibration round, with an analysis of where disagreement
   occurs.
4. A statistical description of the labels that is robust to syndication, with effect-size uncertainty.
5. A transparent negative result for automated proxies, including a diagnosis of event-shortcut learning and of a
   structural limitation of the misalignment component.

---

## 2. Data

### 2.1 Event selection and collection
- **Events.** Ten events were selected across policy, conflict and security, health, disasters, technology,
  entertainment and religion. Each had a documented anchor date.
- **Collection.** Articles were collected from GDELT within a fixed window from the anchor date to seven days later.
  Full text was then extracted.
- **E004** (WHO Global Status Report on Cancer) returned no records, so nine events have data.

| Event | Description | Records | Eligible |
|---|---|---:|---:|
| E001 | US federal government shutdown ends | 171 | 169 |
| E002 | Red Fort car blast in Old Delhi | 144 | 144 |
| E003 | WHO declares Ebola (Bundibugyo virus) PHEIC | 6 | 6 |
| E005 | 2025 Cebu earthquake | 24 | 24 |
| E006 | Hurricane Genevieve reaches Category 5 | 104 | 104 |
| E007 | Nvidia physical-AI keynote at CES 2026 | 11 | 11 |
| E008 | Google I/O 2026 (Gemini 3.5 / Omni) | 148 | 144 |
| E009 | *One Battle After Another* wins Best Picture | 137 | 117 |
| E010 | Sarah Mullally installed as Archbishop of Canterbury | 14 | 14 |
| **Total** | | **759** | **733** |

### 2.2 Eligibility and quality control
- **Eligible: 733 records.** 726 eligible, plus 7 eligible with a quality caveat.
- **Excluded: 26 records**, for off-event content, corrupted or unreadable bodies, or bodies unrelated to the headline.
  Excluded records carry no scores.
- **Missing scores:** no score was imputed. One eligible record lacks a D score (n = 733 for S and F, 732 for D).

### 2.3 Syndication and units of analysis
- **Syndication.** News agencies distribute the same article to many outlets, so records are not independent.
- **Content clusters.** Records with identical normalised body text form a content cluster; records with identical
  headline and body form an input group.
- **Counts.** The 733 eligible records form 548 input groups and 517 content clusters.
- **Concentration.** Syndication is uneven: in E001, 169 records reduce to 50 clusters.
- **Use.** All modelling folds and bootstrap procedures in this report resample or group by content cluster.

### 2.4 Labels
- **Who assigned them.** The S, F and D labels (each 0–4) were assigned by AI-assisted review and approved by the
  researcher (October 2026), under the working codebook of that period. The dataset does not record which codebook
  version applied to each record.
- **Not human annotations.** They are not independent human annotations, and no inter-annotator reliability exists
  for them. Every analysis in §5–§7 that uses them is an analysis of these AI-assisted labels.
- **Frozen dataset.** The dataset was frozen and hashed (SHA-256 `3f9c81f0…`) before any analysis in this report.

---

## 3. Measurement instrument

### 3.1 Codebook development
The working codebook was revised into draft-0.5, which separates presentation from truth:
- **S_head (0–2) and S_body (0–4):** counts observable devices (intensifiers, alarm vocabulary, urgency markers,
  dramatised narration, typographic emphasis, curiosity gaps). Plain description of severe facts scores 0.
- **D (0–2):** compares the headline's central claim with the supplied body only (aligned; overstated or qualification
  omitted; unsupported or contradicted).
- **F1–F5:** problem definition, causal attribution, moral evaluation, remedy (each present or absent), and
  one-sidedness (0–2).
- **Quotation rule (common to S and F):** quoted wording counts only when the outlet adopts it.
- **Evidence:** each construct has its own evidence field, and evidence spans are required for higher scores.

### 3.2 Annotation protocol
The protocol specifies:
1. training;
2. up to three calibration rounds, each followed by disagreement review and codebook revision;
3. a codebook freeze;
4. a fully crossed reliability round with at least two external annotators, blind to the AI labels and to each other;
5. adjudication.

**Pass criterion.** Reliability is judged with Krippendorff's α (ordinal for ordinal items, nominal for binary items)
with bootstrap confidence intervals. The pre-specified pass criterion for S_head, S_body and D is α ≥ 0.800 with a
95 % CI lower bound ≥ 0.667.

**Annotator materials.** Annotators receive headline and body only, with item order randomised per annotator.

---

## 4. Human agreement results (RQ1)

### 4.1 Stage 1 pilot (draft-0.4)
- **Design.** Two annotators independently scored the same 40 items: 30 randomly sampled content clusters plus 10
  enriched for high AI-assisted S or D.
- **Scales.** S_head 0–2, S_body 0–4, D.
- **Codebook.** The codebook (draft-0.4) was never approved, and no acceptance threshold was fixed in advance.

**Table 1. Pilot agreement, pooled 40 items.**

| Construct | Exact agreement | Krippendorff's α (ordinal) | 95 % bootstrap CI |
|---|---:|---:|---|
| S_head | 40 / 40 (100 %) | 1.00 | 1.00 – 1.00 |
| S_body | 34 / 40 (85.0 %) | 0.88 | 0.75 – 0.97 |
| D | 39 / 40 (97.5 %) | 0.92 | 0.69 – 1.00 |

All seven disagreements were one-point differences. The values were recomputed independently, with two
implementations, from the returned workbooks.

**Limitations of the pilot:**
- The pooled set includes the 10 enriched items, so it is not a representative estimate.
- Under the protocol, pilot items are excluded from formal reliability assessment.
- Human origin and independence rest on the annotators' verbal statements. File metadata and recorded times are not
  fully consistent with those statements, and the discrepancy is unresolved.

### 4.2 Calibration Round 1 (draft-0.5)
- **Design.** Two different annotators independently scored 40 calibration units under draft-0.5.
- **Status.** The analysis is provisional, because annotator self-declarations have not been verified. The provenance
  of the second annotator's file rests on the researcher's statement.

**Table 2. Calibration Round 1 agreement (40 units; 10,000 bootstrap resamples).**

| Construct | Metric | α | 95 % CI | Raw agreement | Outcome |
|---|---|---:|---|---:|---|
| S_head | ordinal | 0.25 | −0.10 – 0.55 | 60 % | fails criterion |
| S_body | ordinal | 0.28 | −0.04 – 0.55 | 40 % | fails criterion |
| D | ordinal | 0.10 | −0.16 – 0.48 | 80 % | fails criterion |
| F1 | nominal | 0.84 | 0.64 – 1.00 | 92.5 % | 0.667 floor only |
| F2 | nominal | 0.34 | −0.01 – 0.63 | 72.5 % | below floor |
| F3 | nominal | 0.11 | −0.20 – 0.43 | 72.5 % | below floor |
| F4 | nominal | 0.10 | −0.16 – 0.48 | 80 % | below floor |
| F5 | ordinal | 0.30 | −0.04 – 0.59 | 62.5 % | below floor |

**Disagreement.** 96 of the 320 cells disagree, across 36 of the 40 units.

**Direction.** The disagreement is strongly directional. One annotator used higher categories in 80 of the 96
disagreeing cells; for example, S_body ≥ 2 occurs 15 times for one annotator and twice for the other. The exceptions are
problem definition (F1) and one-sidedness (F5), where the direction reverses.

**Why D and F4 have low α despite 80 % raw agreement.** One annotator assigned D = 0 to 39 of 40 units. With such a
concentrated distribution, raw agreement is high while α, which corrects for chance agreement, is low.

**Robustness and rules.**
- Excluding units whose text names the outlet did not change any conclusion.
- Under the protocol's final-round rules, F would be dropped entirely if this were the last round, because none of
  F2–F4 reaches 0.667.

**Where the disagreements fall.** They concentrate on:
- adjacent-category thresholds ("one mild device" vs "a strong device");
- whether a passage counts as a device at all, where only the higher-scoring annotator cited evidence;
- for F, whether a causal statement, evaluation or remedy is the outlet's own or a reported view.

The codebook gives no worked examples for D or F. A disagreement-review packet (78 protocol-required cells) has been
prepared. The review itself has not yet taken place.

### 4.3 Answer to RQ1
Draft-0.5 did not reach acceptable agreement in its first calibration round for any primary construct. The high pilot
agreement cannot offset this result: it was obtained under a different, unapproved codebook, on a partly enriched
sample, with provenance limitations.

**The constructs are therefore not yet reliably measured.** On the evidence so far, F1 is the only framing item that
might survive calibration.

---

## 5. Statistical description of the labels (RQ2)

### 5.1 Distributions
| Construct | n | Mean | Median | Key feature |
|---|---:|---:|---:|---|
| S (0–4) | 733 | 0.98 | 1 | 76.5 % at 0–1; 11 records at 3–4 |
| F (0–4) | 733 | 1.89 | 2 | mode 2 (44.9 %); 9 records at 4 |
| D (0–4) | 732 | 0.18 | 0 | 87.6 % at 0 |

Figure 1 (`../final_evidence/task4_figures_v2/figure1_SFD_distributions.png`) shows the full distributions. Figure 2
(`../final_evidence/task4_figures_v2/figure2_SFD_by_event.png`) shows them by event.

![Figure 1. Distributions of AI-assisted S, F and D labels (733 eligible records).](../final_evidence/task4_figures_v2/figure1_SFD_distributions.png)

![Figure 2. AI-assisted S, F and D labels by event.](../final_evidence/task4_figures_v2/figure2_SFD_by_event.png)

### 5.2 Event comparisons
**Method.**
- **Scope.** Events with at least 20 eligible records were compared: E001, E002, E005, E006, E008 and E009 (702
  records).
- **Tests.** Kruskal–Wallis tests (rank-based, suitable for ordinal scores with ties), with Holm correction across
  the three constructs. Pairwise Mann–Whitney U tests, Holm-corrected across all 45 pairs.
- **Effect sizes.** η²_H = (H − k + 1)/(n − k) (Tomczak & Tomczak, 2014).
- **Uncertainty.** Percentile 95 % CIs from an event-stratified cluster bootstrap (2,000 resamples), resampling either
  content clusters or media domains.
- **Robustness to syndication.** The tests were repeated with one random record per (event, content cluster) and with
  cluster means (486 units).

**Table 3. Event differences in the AI-assisted labels.**

| | Records: η²_H [CI, cluster / domain resampling] | Significant pairs / 15 | Deduplicated η²_H (one record / cluster mean) | Significant pairs after deduplication |
|---|---|---:|---|---:|
| S | 0.232 [0.046–0.459 / 0.176–0.307] | 9 | 0.044 / 0.043 | 2 |
| F | 0.154 [0.102–0.262 / 0.109–0.221] | 8 | 0.174 / 0.175 | 8 |
| D | 0.045 [0.019–0.094 / 0.020–0.081] | 4 | 0.027 / 0.023 | 0 |

**Results.**
- **Omnibus tests.** All three record-level tests are significant after Holm correction. The p-values assume
  independent articles and therefore overstate the evidence.
- **Sensitivity to single outlets.** Removing any single outlet (394 domains, one at a time) changed η²_H by at most
  0.007.
- **Outlet overlap.** Too few outlets cover more than one event for a source-adjusted comparison: only six of 15 event
  pairs share any outlet with at least two articles.

**Answer to RQ2.**
- The AI-assisted framing labels differ robustly between events.
- Misalignment differences are small.
- The apparent sensationalism differences are driven largely by syndicated duplicates.
- None of these differences can be separated from outlet composition.
- They describe the AI-assisted labels, not human judgements of the articles.

---

## 6. Computational proxies: the Attention-Bias Score (RQ3)

### 6.1 Design
ABS is evaluated as four separate components. **No composite score is built**: no theory justifies combining them, no
target exists for weighting, and S and F overlap (ρ = 0.54).

| Component | Method | Target |
|---|---|---|
| C1 sensationalism | TF-IDF (word 1–2-grams) + multinomial logistic regression | AI-assisted S |
| C2 framing intensity | same | AI-assisted F |
| C3a alignment proxy | TF-IDF and sentence-embedding cosine, headline vs lead/body | none (label-free) |
| C3b misalignment classifier | TF-IDF + logistic regression | AI-assisted D |
| C4 presentation formatting | counts of capitals, punctuation, urgency terms, emoji | none (label-free) |

**Evaluation.**
- Units are input groups: 544 for S, 542 for F and 545 for D. Groups whose identical copies carry conflicting labels
  were excluded.
- Performance comes from five-fold cross-validation grouped by content cluster, with cluster-bootstrap CIs.
- Generalisation was tested with leave-one-event-out evaluation on the six larger events.
- Hyperparameters were fixed in advance.

### 6.2 Results

**Table 4. ABS component performance against the AI-assisted labels.**

| Component | Cross-validated (95 % CI) | Leave-one-event-out |
|---|---|---|
| C1 S | macro-F1 0.33 [0.29–0.44]; QWK 0.42 [0.32–0.52]; accuracy 0.57 vs majority baseline 0.55 | mean macro-F1 0.25; e.g. E008 accuracy 0.31 vs baseline 0.66 |
| C2 F | macro-F1 0.43 [0.38–0.47]; QWK 0.54 [0.45–0.61] | mean macro-F1 0.21 |
| C3a similarity | AUC for D > 0 between 0.48 and 0.54; every CI includes 0.5 | — |
| C3b D | accuracy 0.78, below the majority baseline of 0.85; QWK 0.25 [0.13–0.37] | QWK 0 on every event (predicts only "aligned") |
| C4 formatting | headline device count vs S: ρ = 0.007 | — |

### 6.3 Diagnosis
**Event-shortcut learning.**
- The classifiers' predictions depend on event far more than their targets do (η²_H of predictions vs labels):
  - S: 0.15 vs 0.08;
  - F: 0.60 vs 0.17;
  - D: 0.23 vs 0.04.
- The models therefore learn which event an article is about.
- This is consistent with the failure on held-out events.

**Input ablation.**
- Removing the headline leaves performance unchanged (Δ macro-F1 between −0.005 and 0.000).
- Removing the body reduces it (Δ −0.05, −0.10 and −0.04 for S, F and D).

**Structural limit of C3b.** The misalignment classifier reads headline and body as a single bag of words. It cannot
represent a relation between them, so it cannot model headline–body misalignment by design.

**Source dependence and feature quality.**
- The similarity proxies and the headline capitalisation feature depend strongly on outlet (η²_H by domain
  0.38–0.46), which reflects house styles.
- Most formatting devices are rare: exclamation marks in 0.7 % of headlines, and no repeated punctuation at all.

**Errors.**
- Errors move extreme labels toward the middle categories.
- Labels of S = 4, F = 4 and D = 3–4 are never predicted.
- S = 3 is predicted once, incorrectly.

### 6.4 External criterion check
The only public dataset found with verified item-level, multi-rater human judgments on a construct adjacent to S was
the Webis Clickbait Corpus 2017 (Potthast et al., 2018), labelled release of 2,459 posts. Each post has five crowd
ratings of clickbait strength (0–1), and the linked article's headline and body are included.

Three associations with the mean human rating were pre-specified (2,343 posts with article text):

| Test | Spearman ρ | 95 % CI |
|---|---:|---|
| C4 headline-device count on the post text (primary) | 0.04 | 0.00–0.08 |
| C4 on the article headline | 0.01 | −0.03–0.05 |
| C1 prediction | 0.09 | 0.05–0.13 |

Agreement among the five human raters was itself low (ordinal α = 0.30; 6 % of posts rated unanimously).

The rated unit (a social-media post) and the construct (clickbait) differ from S_head. This is therefore an
exploratory external association, not validation. It confirms that the formatting component carries almost no
human-relevant signal.

### 6.5 Answer to RQ3
The components reproduce the AI-assisted labels only weakly within the training events and do not generalise to new
events.
- The misalignment classifier cannot, in its current form, measure the construct it targets.
- None of the components has been compared with reliable human labels.

ABS is therefore an exploratory prototype, not a measurement instrument.

---

## 7. Reason Score features and exploratory associations (RQ4)

### 7.1 Reason Score feature prototype
**Specification.** No theoretical definition, codebook or labels exist for a Reason Score. A feature specification was
therefore written and frozen before computation, covering observable surface indicators in the article body:
- attribution verbs;
- "according to";
- quoted spans;
- attributed and named-attribution sentence shares;
- numeric and hedged sentence shares;
- causal, contrastive and inferential connectives;
- sentence structure.

**Outputs.** The features were computed for 548 input groups. Selected medians:
- attributed sentence share 0.24;
- numeric sentence share 0.29;
- hedged sentence share 0.05.

Inferential connectives are absent from 97 % of articles.

**What the features are not.** These are not measures of reasoning quality or evidential support, and no aggregate RS
score was produced.

### 7.2 Exploratory associations
**Method.** Six ABS outputs were correlated with 11 RS features (66 Spearman correlations), with content-cluster
bootstrap CIs. The analysis plan was frozen before analysis.

**Results.**
- **Size.** All associations are small (maximum |ρ| = 0.30).
- **Stability.** 17 of 66 are stable across cluster-level and short-text variants. The largest stable association is
  between predicted sensationalism and the share of hedged sentences: ρ = 0.30 [0.19, 0.41].
- **Events.** Only a few associations keep the same sign in every event.

**Comparison with one human annotator.** On the 40 calibration units, the C1 predictions correlated with the first
calibration annotator's S_body scores at ρ = 0.31. This is descriptive only: one annotator, different scale versions.

### 7.3 Answer to RQ4
Within this corpus, presentation-oriented proxies and sourcing indicators are largely distinct. The few consistent
links may reflect topic or outlet style. Because neither set of measures is validated, no construct-level relation can
be inferred.

---

## 8. Discussion

### 8.1 Principal findings
1. **Measurement is the bottleneck.**
   - Under the revised codebook, independent annotators did not agree on sensationalism, misalignment or most framing
     functions.
   - The disagreements are concentrated at category thresholds, in the treatment of quoted material, and in constructs
     without worked examples.
   - These are addressable through the calibration process the protocol already specifies.
2. **Syndication matters.** One apparently strong finding — event differences in sensationalism — is largely an
   artefact of duplicated agency copy. Any analysis of online news should treat content clusters, not records, as the
   unit of independence.
3. **Text classifiers learn the event, not the construct.**
   - The ABS components amplify event dependence relative to their targets and fail on unseen events.
   - The misalignment classifier cannot represent the relation it is meant to measure.
   - These are informative negative results: a misalignment model must take headline and body as a pair, and
     evaluation must hold out events.
4. **The labels used for analysis are AI-assisted.** The descriptive and modelling results characterise these labels,
   not human judgements. The low human agreement in calibration means that the AI-assisted labels cannot be assumed to
   represent a stable human construct.

### 8.2 Implications for the broader project
- **Hypotheses not yet testable.** The motivating hypotheses — that presentation features identify confident
  pseudo-label errors beyond entropy — remain untested.
- **Why.** They require reliably measured features and a veracity benchmark with a documented distribution shift. The
  present results set the order of work: reliable human measurement first, then diagnostic tests on human labels, then
  automated proxies validated against those labels.
- **If calibration fails again.** If S and D still fail after further calibration, the project becomes a measurement
  study of why presentation features resist reliable annotation. That is itself a reportable contribution.

---

## 9. Limitations
1. **AI-assisted labels.** All corpus labels are AI-assisted and researcher-approved. None has been verified against
   independent human annotation. The researcher reviewed these labels and therefore cannot act as a blind annotator on
   this corpus.
2. **Limited human evidence.**
   - The pilot used an unapproved codebook, included enriched items, and has unresolved provenance discrepancies.
   - The calibration round is provisional (unverified self-declarations; researcher-reported provenance for one
     return).
   - Each exercise involved two annotators and 40 units, giving wide confidence intervals.
3. **No completed reliability study.** The disagreement review, further calibration rounds, codebook freeze, formal
   reliability round and adjudication were not completed. No construct is validated.
4. **Pilot corpus.**
   - Nine events, of very different sizes: three have fewer than 20 records and are described only.
   - GDELT-only collection.
   - Mainstream English online news, so high categories are rare (S ≥ 3 in 11 records; D ≥ 3 in 4).
   - E004 yielded no data.
5. **Non-independence and confounding.**
   - Syndication and shared outlets violate the independence assumption of the event tests.
   - Event and outlet effects cannot be separated.
6. **Computational proxies.**
   - Trained and evaluated on AI-assisted labels.
   - Hyperparameters fixed, not tuned.
   - No untouched external test set.
   - The framing-intensity construct (C2) was withdrawn from the revised codebook, so it cannot be validated against the
     new human scale.
7. **Reason Score.** Feature definitions follow a planning document, not a validated theory. Several features are
   sparse or proxy-based.
8. **Exploratory analyses.** Association and ablation analyses are exploratory and involve many comparisons. They are
   hypothesis-generating only.

---

## 10. Conclusion
This study built a reproducible pipeline for measuring presentation features in multi-event online news and subjected
it to human and computational scrutiny.
- **Measurement.** The constructs are conceptually grounded and operationally specified. A first calibration round
  shows they are not yet applied consistently by independent annotators.
- **Descriptive results.** Under the AI-assisted labels, framing differs robustly between events. Sensationalism
  differences are largely a syndication artefact.
- **Computational proxies.** They reproduce the labels weakly and learn event identity rather than presentation.

The contribution of this stage is therefore a clear, evidenced account of what is and is not yet measurable, and a
defined route to reliable measurement.

---

## 11. Future work
**1. Complete calibration.** Carry out the following on the reserved units of the existing sampling frame:
- a written disagreement review of the 78 protocol-required cells;
- a revised codebook with worked examples taken from agreed cases;
- one further calibration round of 20 fresh units.

**2. Reduced reliability round.** Two external annotators, blind to the AI labels and to each other, working
asynchronously:

| Sample | Approximate 95 % CI half-width for ρ = 0.3 | Krippendorff codings (2 annotators) |
|---|---|---|
| 30 units | ±0.33 | 60 |
| 50 units | ±0.26 | 100 |
| 75 units | ±0.21 | 150 |

- **Precision.** The ρ half-widths ignore clustering, so the true intervals are wider.
- **Coding count.** The commonly cited minimum of about 139 codings, for four equiprobable categories at α_min = 0.800,
  is reached at about 70 units. The skewed category distributions here argue for more units or collapsed categories.
- **Recommendation.** 75 units, drawn by event-stratified random sampling from the reserved reliability allocation.
  The protocol prescribes a calculation-based sample size, so this reduction requires supervisor approval.
- **Workload.** About 7.5 annotation hours per annotator, at the measured 5–7 minutes per unit.

**3. Human validation of ABS on the same frozen labels.** Use the pre-registered protocol:
- C1 vs human S_body (Spearman ρ);
- C3b vs human D (AUC);
- discriminant checks against length and event;
- the human–human agreement ceiling.

The final-validation allocation stays untouched for any model later retrained on human labels.

**4. A pair-based misalignment model and evaluation on new events.**

**5. A theoretical definition and codebook for any Reason Score**, or its removal from scope.

**6. Stage 2:** a veracity benchmark with article-level labels and a documented shift, used to test whether
human-measured presentation features explain low-entropy pseudo-label errors.

---

## References
- Entman, R. M. (1993). Framing: Toward clarification of a fractured paradigm. *Journal of Communication, 43*(4),
  51–58.
- Geirhos, R., et al. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence, 2*, 665–673.
- Grabe, M. E., Zhou, S., & Barnett, B. (2001). Explicating sensationalism in television news. *Journal of
  Broadcasting & Electronic Media, 45*(4), 635–655.
- Hayes, A. F., & Krippendorff, K. (2007). Answering the call for a standard reliability measure for coding data.
  *Communication Methods and Measures, 1*(1), 77–89.
- Horne, B. D., & Adalı, S. (2017). This just in: Fake news packs a lot in title, uses simpler, repetitive content in
  text body, more similar to satire than real news. *Proceedings of ICWSM*.
- Krippendorff, K. (2019). *Content analysis: An introduction to its methodology* (4th ed.). SAGE.
- Ovadia, Y., et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset
  shift. *NeurIPS*.
- Potthast, M., et al. (2018). Crowdsourcing a large corpus of clickbait on Twitter. *Proceedings of COLING 2018*,
  1498–1507. Data: Webis Clickbait Corpus 2017, doi:10.5281/zenodo.5530410 (CC BY 4.0).
- Tomczak, M., & Tomczak, E. (2014). The need to report effect size estimates revisited. *Trends in Sport Sciences,
  1*(21), 19–25.
- Wang, D., Shelhamer, E., Liu, S., Olshausen, B., & Darrell, T. (2021). Tent: Fully test-time adaptation by entropy
  minimization. *ICLR*.
- Yoon, S., et al. (2019). Detecting incongruity between news headline and body text via a deep hierarchical encoder.
  *Proceedings of AAAI*.

---

## Appendix A. Evidence and reproducibility map
| Result | Source (repository) |
|---|---|
| Corpus, events, windows | `reports/final_evidence/task5_report_facts/EVENT_SOURCES_AND_WINDOWS.csv`; `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` |
| Table 1 | `reports/Phase2/PHASE2_SUBMISSION_CLOSURE_20261124/A1_A2_AGREEMENT_SUMMARY.csv` |
| Table 2 | `phase2_v1/09_calibration_round1/analysis_PROVISIONAL_20261124_A4_3dbb6e20/analysis_all_units/ROUND_ANALYSIS.json` |
| Disagreement patterns | `reports/Phase2/CAL1_DISAGREEMENT_REVIEW_20261124_v2/` |
| §5.1, Figures 1–2 | `Phase3_Analysis/tables/`; `reports/final_evidence/task4_figures_v2/` |
| Table 3 | `reports/final_evidence/phase3_audit_20261123/`; `reports/final_evidence/task3_phase3_dedup_sensitivity/` |
| Table 4, §6.3 | `models/phase4_abs_v1/run_20261122b/`; `models/phase4_abs_v1/audit_20261123b/`; `reports/phase4/ABS_CONSTRUCT_AND_FEATURE_AUDIT_2026-11-23.md` |
| §6.4 external check | `models/phase4_abs_v1/external_clickbait17_20261124/EXTERNAL_CLICKBAIT17_RESULTS.json`; `reports/final_submission_20261124/EXTERNAL_HUMAN_ANNOTATED_DATASET_INVESTIGATION_2026-11-24.md` |
| §6.3 ablation, §7.2 | `models/phase6_v1/run_20261123c/` (plan `reports/phase6/PHASE6_ANALYSIS_PLAN_v1.md`, frozen before analysis) |
| §7.1 | `models/phase5_rs_v1/run_20261123/`; `reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md` |
| Commands and seeds | `REPRODUCE.md` |
