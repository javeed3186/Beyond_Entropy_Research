---
title: "Beyond Entropy: Presentation Signals and Confident Model Errors"
subtitle: "Comprehensive Project Report — V1 Pilot Results and V2 Research Programme (status at 24 November 2026)"
---

# Beyond Entropy: Presentation Signals and Confident Model Errors

**Comprehensive Project Report — V1 pilot results and V2 research programme**

Beyond Entropy Research · Internal academic project report · 24 November 2026

**Report type:** a progress and completion report covering all work to date. It is not a publication manuscript.

**Data status:**
- **V1 (pilot):** complete and frozen.
- **V2:** Phase 1 data collection is in progress. V2 figures are an interim snapshot taken at 11:24 UTC, 24 November
  2026.

---

## Executive summary

**The question.** Entropy-based uncertainty assumes that a model's confident predictions are usually correct. Under
distribution shift, that assumption fails in exactly the cases that matter. This project asks:

> **Can presentation-related signals help identify confidently incorrect model predictions that entropy-based
> uncertainty methods fail to detect?**

Answering it needs two things:
1. presentation features that can be measured independently of truth;
2. a veracity benchmark with a documented distribution shift, on which a model's confident errors can be examined.

The project is organised in six phases:

| Phase | Content |
|---|---|
| 1 | data |
| 2 | annotation and reliability |
| 3 | statistics |
| 4 | ABS, the Attention-Bias Score |
| 5 | RS, the Reasoning-and-Substantiation profile |
| 6 | hypothesis tests and experiments |

It has two versions:
- **V1,** a completed pilot;
- **V2,** a redesigned programme now executing Phase 1.

**What V1 established.**
- **The corpus:** 759 news articles (733 eligible) on nine events, collected through GDELT, built into a reproducible,
  hash-frozen corpus.
- **Measurement is the bottleneck.**
  - A pilot under an earlier codebook showed high human agreement (α 0.88–1.00).
  - The first calibration round of the revised codebook did not: α = 0.25 (S_head), 0.28 (S_body) and 0.10 (D). Only
    framing item F1 reached a minimal level (α = 0.84).
- **Syndication matters.** Apparent event differences in sensationalism collapse once duplicated agency copy is
  removed (η²_H 0.232 → 0.043). Framing differences survive (0.154 → 0.174).
- **The computational proxies (ABS) learn the event, not the construct.** Macro-F1 is 0.26–0.43 within training
  events and lower on held-out events. They show almost no association with external human clickbait ratings
  (ρ ≤ 0.09).

**What V2 has built.**
- **Data infrastructure:** an isolated environment, a tested data layer (50/50 tests) and a validated acquisition
  workflow.
- **A source decision:**
  - GDELT was abandoned after persistent rate limiting: 15 of 27 audit queries failed, and only 1 was recovered.
  - **Media Cloud** was adopted after a feasibility test.
  - Publisher retrieval combined with a restricted Internet Archive fallback made full text available for 17 of 20
    sampled URLs.
- **Collection:** at the time of writing, discovery has finished for 9 of 10 events and is under way for the tenth.
  - Discovered so far: 3,737 stories, 3,700 unique articles, 336 outlets.
  - V1 retrieved 759 records and was capped at 20 or 200 per event.
- **An annotation and screening framework for a single annotator:** codebook, screening tool, stability design, and a
  simulation-based critique of the repeat-annotation rule.

**New analyses in this report** (exploratory, on the V1 RS features). Mapping the V1 surface features onto the four
V2 RS dimensions shows:
- **Attribution** is internally coherent (rank-based α = 0.80).
- **Explanatory structure** is not (α = 0.15).
- **A single RS composite is therefore not justified** (all-feature α = 0.60).
- **Attribution features vary strongly by event** (η²_H up to 0.27, unchanged after deduplication) **and by outlet**
  (up to 0.22). Several features are associated with article length.

**What remains.**
- The central hypotheses (Phase 6, Experiments 1 and 2) are not yet testable. They need a reliably measured,
  human-annotated sample and a licensed veracity benchmark.
- **Immediate next steps:** finish V2 collection; screen for relevance; freeze the corpus; finalise codebook v0.7;
  run the single-annotator pilot; audit benchmark licences.

---

## Overview

**Keywords:** test-time adaptation; predictive entropy; confident errors; distribution shift; news presentation;
sensationalism; headline–body incongruity; framing; attribution; content analysis; Krippendorff's α; syndication;
Media Cloud; reproducibility.

**Abstract-style overview.**
- **The problem.** Uncertainty methods that rely on predictive entropy cannot flag errors a model makes confidently.
- **The proposal.** Observable features of how news is *presented* might mark texts on which veracity classifiers are
  confidently wrong. The features studied are sensationalism, headline–body misalignment, framing, and the visibility
  of attribution and evidence.
- **V1 tested whether the features can be measured and modelled.** It used a 759-article corpus and AI-assisted
  labels, and it is reported with transparent negative results:
  - human agreement under the revised codebook was low;
  - text classifiers learned event identity rather than presentation;
  - syndication inflated apparent group differences.
- **V2 redesigns the programme around those findings:**
  - a larger, uncapped, multi-outlet corpus discovered through Media Cloud;
  - an append-only, hash-verified data architecture;
  - a single-annotator measurement design with stability checks;
  - a pre-specified experimental framework (Experiment 1: incremental predictive value beyond entropy; Experiment 2:
    conditional selective adaptation).
- **This report covers** all completed V1 analyses, interim V2 collection statistics, new exploratory RS analyses and
  the full methodological framework. It closes with the remaining work.

---

## List of figures

| No. | Title |
|---|---|
| 1 | Dataset construction flow, V1 and V2 |
| 2 | V1 S/F/D label distributions |
| 3 | V1 S/F/D labels by event |
| 4 | V1 eligible records vs unique content clusters (six comparison events) |
| 5 | Discovery volume per event: V1 vs GDELT vs Media Cloud |
| 6 | V2 text acquisition and archive fallback (feasibility sample) |
| 7 | V2 interim discovery and outlet diversity |
| 8 | V2 repeated-headline (syndication) signal |
| 9 | Human agreement: pilot vs calibration round 1 |
| 10 | V1 event effect sizes with and without syndicated duplicates |
| 11 | ABS component performance: cross-validated vs leave-one-event-out |
| 12 | ABS predicted vs label category distributions |
| 13 | ABS input ablation |
| 14 | RS feature distributions |
| 15 | RS feature correlation matrix |
| 16 | RS feature event effects with and without duplicates |
| 17 | ABS outputs × RS features |

## List of tables

| No. | Title |
|---|---|
| 1 | Six-phase structure and status |
| 2 | V1 corpus by event |
| 3 | Codebook draft-0.5 constructs |
| 4 | Human agreement results |
| 5 | V1 label distributions |
| 6 | V1 event differences and syndication sensitivity |
| 7 | Discovery volume by source |
| 8 | V2 query selection (Batch 0) |
| 9 | V2 retrieval funnel (feasibility sample) |
| 10 | V2 interim discovery by event |
| 11 | V2 interim language and outlet distribution |
| 12 | ABS components and design |
| 13 | ABS cross-validated performance |
| 14 | ABS leave-one-event-out performance |
| 15 | ABS input ablation |
| 16 | ABS external criterion check (Webis-Clickbait-17) |
| 17 | RS feature-to-dimension mapping and distributions |
| 18 | RS dimension consistency |
| 19 | RS event comparisons |
| 20 | RS outlet comparisons |
| 21 | RS association with article length |
| 22 | ABS × RS associations: stable results |
| 23 | Hypothesis and experiment status |
| 24 | Intra-annotator stability rule: simulation |
| 25 | Limitations register |
| 26 | Project completion tracker |

---

# Chapter 1 — Introduction

## 1.1 Background
Test-time adaptation (TTA) methods such as Tent update a model at deployment by minimising its prediction entropy on
unlabelled target data (Wang et al., 2021). Selective variants adapt only on low-entropy predictions. The premise is
that confident predictions are usually correct.

Under distribution shift, that premise weakens:
- calibration degrades (Ovadia et al., 2019);
- models may rely on shortcuts that are confidently wrong outside the training distribution (Geirhos et al., 2020).

Veracity classification is a natural place for this to happen. Fake and real news differ systematically in title and
body style (Horne & Adalı, 2017), so a classifier can learn style as a proxy for truth. Where style and truth
disagree, the classifier may be wrong while confident, and entropy will not flag it.

## 1.2 Research problem
If presentation style is part of what makes a classifier confidently wrong, then measures of presentation might help
identify those errors. Three established constructs describe presentation:
- **sensationalism** as attention-intensifying form, separated from content (Grabe et al., 2001);
- **framing** as problem definition, causal interpretation, moral evaluation and remedy (Entman, 1993);
- **headline–body incongruity** (Yoon et al., 2019).

The project adds a fourth: the visibility of **attribution and evidential support**.

**The difficulty is measurement.** Each construct must be applied without judging truth, otherwise any association
with veracity errors is circular. Each must also be measured consistently enough to support inference.

## 1.3 Motivation
The practical motivation is safer deployment of classifiers under shift. If cheap, observable presentation signals add
information beyond entropy, they could be used to exclude risky items from self-training or to route them to human
review. The scientific motivation is to test, rather than assume, that "presentation" is a measurable property of
news text with a stable relationship to model error.

## 1.4 Objectives and research question
**Central research question:**
> Can presentation-related signals help identify confidently incorrect model predictions that entropy-based
> uncertainty methods fail to detect?

**It is decomposed into two staged questions** (Recovery Research Design §A):
- **RQ2a (diagnostic):** among predictions that entropy-based selection would accept, are human-measured presentation
  features associated with error, after controlling for entropy, predicted class, topic, source and length?
- **RQ2b (interventional, conditional):** does presentation-informed filtering improve test-time adaptation over
  entropy-only selection at matched retention?

**Supporting objectives:**
- reliable measurement of the constructs (Phase 2);
- their statistical description (Phase 3);
- validated computational proxies (Phase 4 ABS, Phase 5 RS);
- the hypothesis tests (Phase 6).

## 1.5 Scope
The study concerns English-language online news.

**In scope:**
- **V1:** a nine-event GDELT corpus with AI-assisted labels.
- **V2:**
  - a ten-event Media Cloud corpus (D-C), for measurement and Phase 3–5;
  - a veracity benchmark (D-B), for Phase 6;
  - external datasets, for proxy training and checks.

**Out of scope for the current work:** television and social-media presentation beyond posts linked to articles;
causal claims about outlets.

**Table 1. Six-phase structure and status.**

| Phase | Content | V1 status | V2 status |
|---|---|---|---|
| 1 Data | events, collection, QC, corpus | complete (759 records, frozen) | in progress (collection) |
| 2 Annotation | codebook, calibration, reliability | completed to calibration round 1; constructs not yet reliable | framework ready; pilot pending |
| 3 Statistics | descriptive and comparative analysis | complete on AI-assisted labels | pending the V2 corpus and labels |
| 4 ABS | presentation proxies | complete as exploratory prototype | redesign specified |
| 5 RS | substantiation profile | feature prototype; new dimension analysis in this report | redesign specified |
| 6 Experiments | E1 / E2 hypothesis tests | exploratory associations only | prerequisites pending (benchmark, labels) |

---

# Chapter 2 — Research framework

## 2.1 Entropy and uncertainty
For a classifier with predictive distribution p(y | x), entropy H = −Σ p log p is low when one class dominates.
Entropy-based selection keeps the predictions in a low-entropy set L. The project's focus is the **confident error**:
an item in L whose predicted label is wrong. Entropy cannot discriminate confident errors from confident correct
predictions *within* L, because both have low entropy by construction. Any signal that does discriminate within L
therefore carries information "beyond entropy".

## 2.2 Presentation-related signals
Presentation signals describe *how* a story is told, independently of whether it is true:
- **S, sensationalism:** attention-intensifying devices such as intensifiers, alarm vocabulary, urgency markers,
  dramatised narration and curiosity gaps. Scored separately for the headline (S_head, 0–2) and the body (S_body,
  0–4).
- **D, headline–body misalignment:** whether the headline's central claim is aligned with the body (0), overstated or
  stripped of a qualification (1), or unsupported or contradicted (2).
- **F, framing functions:** problem definition (F1), causal attribution (F2), moral evaluation (F3), remedy (F4), each
  present or absent; one-sidedness (F5, 0–2).
- **RS, Reasoning-and-Substantiation profile:** observable substantiation practices in the outlet's voice:
  - R1 attribution;
  - R2 evidential support;
  - R3 epistemic qualification;
  - R4 explanatory structure.

  RS explicitly does **not** measure reasoning quality, truth, credibility or the author's internal reasoning.

## 2.3 Conceptual framework
The framework is a staircase:
1. **Measure** presentation (S, D, F) and substantiation (RS) reliably with humans.
2. **Build** validated computational proxies: ABS for presentation, and RS proxies.
3. **Test diagnostically** whether human-measured features explain confident errors that entropy misses (RQ2a).
4. **Test interventionally** whether proxy-informed selection improves adaptation (RQ2b).

Each step is reportable on its own, and each later step depends on the earlier ones. A null result at any step is a
legitimate finding.

## 2.4 ABS — Attention-Bias Score
ABS is the computational counterpart of the presentation constructs. It is a **profile vector** of separately
validated proxies (S_head, S_body, D as a headline–body *pair* model, and F where reliable), not a single composite.
A combined score is allowed only as the Phase 6 risk score, learned and validated on held-out benchmark data. V1
evaluated four components (Chapter 7).

## 2.5 RS — Reasoning-and-Substantiation profile
RS describes observable attribution and evidence practices. Its four dimensions are kept separate. A composite is
permitted only if two conditions hold:
- a pre-registered theoretical rationale;
- unidimensional evidence (loadings ≥ 0.5 and ω ≥ 0.70).

**Veracity is never used to validate RS,** because it is the Phase 6 outcome and that would be circular. Chapter 8
reports the V1 feature prototype and the first empirical test of the dimension structure.

## 2.6 Hypotheses
| ID | Hypothesis | Type |
|---|---|---|
| P1 | Adding human-measured S/D to a model of confident error (base: entropy, predicted class, topic, outlet, length) improves out-of-sample log-loss within L | confirmatory (E1) |
| P2 | S interacts with predicted class: sensational items predicted *real* and restrained items predicted *fake* are more often errors | confirmatory (E1) |
| P3 | The S/D–error association is stronger in the shifted target domain than in-distribution | confirmatory (E1) |
| P4 | P1 holds with outlet fixed effects and topic controls | confirmatory (E1) |
| RS family | RS dimensions add explanatory value for confident errors | confirmatory family, separate |
| P5 | Risk-informed exclusion improves post-adaptation macro-F1 over entropy-only selection at matched retention | conditional (E2) |
| H-AR, H-E, H-CM | ABS–RS relationship; engagement; post vs article presentation | exploratory |

---

# Chapter 3 — Research design and methodology

## 3.1 Overall design
The study separates **measurement** from **hypothesis testing**:
- **Measurement and description** use a news corpus (V1 pilot; V2 D-C).
- **Hypothesis tests** use a veracity benchmark (D-B) with a documented shift. The planned primary is FakeNewsNet:
  source-held-out within PolitiFact, with cross-domain and BuzzFeed-Webis conditions as secondaries.

V1 is preserved as a frozen pilot. V2 is a redesign that addresses V1's documented weaknesses:
- retrieval caps;
- single source;
- AI-assisted labels;
- unreliable calibration;
- event-shortcut learning.

## 3.2 Event selection
**Selection.** Ten events were chosen across policy, conflict and security, health, disaster, technology,
entertainment and religion. Each event has an anchor date and a seven-day window. The same register
(`event_list.csv`) is used, unchanged, in V1 and V2.

| ID | Event | Category | Anchor |
|---|---|---|---|
| E001 | US federal government shutdown ends | Politics | 2025-11-12 |
| E002 | Red Fort car blast in Old Delhi | Politics | 2025-11-10 |
| E003 | WHO declares Ebola (Bundibugyo virus) PHEIC in DRC/Uganda | Health | 2026-05-16 |
| E004 | WHO Global Status Report on Cancer 2026 release | Health | 2026-07-08 |
| E005 | 2025 Cebu earthquake | Disaster | 2025-09-30 |
| E006 | Hurricane Genevieve reaches Category 5 | Disaster | 2026-07-27 |
| E007 | Nvidia physical AI keynote at CES 2026 | Technology | 2026-01-06 |
| E008 | Google I/O 2026 — Gemini 3.5 and Gemini Omni launch | Technology | 2026-05-19 |
| E009 | *One Battle After Another* wins Best Picture at the 2026 Academy Awards | Entertainment | 2026-03-15 |
| E010 | Sarah Mullally installed as Archbishop of Canterbury | Other | 2026-03-25 |

## 3.3 Data sources
| Source | Version | Role | Outcome |
|---|---|---|---|
| GDELT DOC 2.0 (artlist) | V1 | discovery | 759 records; per-request caps (20 / 200) truncated 7 of 9 events |
| GDELT DOC 2.0 (TimelineVolRaw) | V2 audit (T1) | completeness audit | 12 of 27 queries answered; persistent HTTP 429; dropped |
| Media Cloud search API (`onlinenews-mediacloud`) | V2 | **primary discovery** | authenticated; 10,000 searches per week; token pagination; reproducible pages |
| Publisher websites | V1, V2 | full text | Trafilatura 2.2.0 extraction; robots.txt respected in V2 |
| Internet Archive Wayback Machine | V2 | fallback for technical retrieval failures only | 6 of 6 permitted recoveries in the test; terms confirmation pending |
| Webis-Clickbait-17 | external | criterion check for ABS | five-rater human clickbait ratings, CC BY 4.0 |

## 3.4 Dataset construction (Figure 1)

![Figure 1. Dataset construction flow for the V1 pilot (left, complete) and V2 (right, Phase 1 in progress).](figures/figure_01_dataset_construction_flow.png)

*Figure 1.* **V1** used a single capped GDELT query per event. **V2** adds:
- paginated discovery over fixed Media Cloud collections;
- canonical article identities;
- publisher-first retrieval with a restricted archive fallback;
- automated QC that flags but never silently excludes;
- human relevance screening;
- decision-logged deduplication.

## 3.5 Variables and measurement
**Human-measured constructs:** S_head, S_body, D, F1–F5 and R1–R4 (Chapter 5).

**Computational variables:**
- ABS components (Chapter 7);
- RS surface features (Chapter 8);
- structural covariates (word count, sentence count, sentence length);
- metadata (event, outlet, publication date, language, retrieval method).

**Units of analysis:** syndication groups are the unit of independence. In V1 these are content clusters (identical
normalised body) and input groups (identical headline + body).

## 3.6 Quality control
**V1:**
- eligibility screening (26 records excluded for off-event content, unreadable bodies or headline–body mismatch);
- duplicate detection;
- a frozen, hashed dataset.

**V2:**
- a state machine for every article (discovered → canonical URL → fetch → text → automatic QC → relevance → dedup →
  frame);
- reason codes for every exclusion;
- language identification as a flag, never a silent filter;
- schema and foreign-key validation;
- append-only tables with SHA-256 freeze manifests after every collection batch.

## 3.7 Statistical approach
- Ordinal labels are analysed with rank-based methods (Kruskal–Wallis, Mann–Whitney, Spearman), with effect sizes
  (η²_H, Cliff's δ) and bootstrap confidence intervals that resample content clusters or outlets.
- Multiplicity is controlled with Holm within pre-defined families.
- Every group comparison is repeated after syndication control.
- Model evaluation uses grouped cross-validation (content clusters) and leave-one-event-out generalisation.
- V2 confirmatory tests are fixed before data are seen. Everything else is labelled exploratory.

---

# Chapter 4 — Dataset construction and characteristics

## 4.1 V1 pilot corpus
**Collection.**
- The V1 corpus contains **759 records** from nine events. E004 returned no records in V1.
- The records come from **419 distinct media domains**; the ten largest domains hold 18.8 % of records.
- After eligibility QC, **733 records** remained.

**Syndication.** The 733 eligible records form 548 input groups and 517 content clusters. Syndication is very uneven
(Figure 4): in E001, 169 eligible records reduce to 50 content clusters, while most other events are close to one
record per cluster.

**Table 2. V1 corpus by event.**

| Event | Records | Eligible | Content clusters | Domains |
|---|---:|---:|---:|---:|
| E001 Government shutdown ends | 171 | 169 | 50 | 163 |
| E002 Red Fort blast | 144 | 144 | 138 | 37 |
| E003 Ebola PHEIC | 6 | 6 | — | 5 |
| E005 Cebu earthquake | 24 | 24 | 24 | 11 |
| E006 Hurricane Genevieve | 104 | 104 | 59 | 76 |
| E007 Nvidia at CES | 11 | 11 | — | 9 |
| E008 Google I/O | 148 | 144 | 128 | 83 |
| E009 Best Picture | 137 | 117 | 87 | 108 |
| E010 Archbishop installed | 14 | 14 | — | 11 |
| **Total** | **759** | **733** | **517** | **419** |

**Notes:**
- **Content clusters** are shown for the six events used in the comparative analyses (486 clusters). The corpus-wide
  total is 517.
- **Domains** are counted per event, and outlets can appear in several events. The 419 is the number of distinct
  domains across the corpus.

**Labels.** The V1 labels for S, F and D (each 0–4) are AI-assisted decisions approved by the researcher. They are
**not** independent human annotations. Their distributions are strongly skewed toward low values.

**Table 5. V1 label distributions (AI-assisted).**

| Construct | n | Mean | Median | Key feature |
|---|---:|---:|---:|---|
| S (0–4) | 733 | 0.98 | 1 | 76.5 % at 0–1; 11 records at 3–4 |
| F (0–4) | 733 | 1.89 | 2 | mode 2 (44.9 %); 9 records at 4 |
| D (0–4) | 732 | 0.18 | 0 | 87.6 % at 0 |

![Figure 2. Distributions of the AI-assisted S, F and D labels (733 eligible records).](figures/figure_02_v1_label_distributions.png)

![Figure 3. AI-assisted S, F and D labels by event.](figures/figure_03_v1_labels_by_event.png)

*Figures 2–3.*
- **Misalignment** is rare: 87.6 % of records score 0.
- **Framing** is concentrated at 2.
- **Sensationalism** is mostly 0–1.

Category sparsity at the top of every scale is itself a measurement constraint. Higher categories are too rare to
estimate reliably in a corpus of mainstream news.

![Figure 4. V1 eligible records vs unique content clusters, for the six events used in the comparative analyses (cluster counts are not available for E003, E007 and E010).](figures/figure_04_v1_records_vs_content_clusters.png)

*Figure 4.* E001 is dominated by syndicated agency copy: 169 records reduce to 50 unique bodies. Record-level counts
therefore overstate the independent evidence for that event.

## 4.2 V2 source assessment
**GDELT completeness audit (T1).** GDELT matched volumes were compared with V1 retrieval:
- E003 had 2,322 English matches against 20 retrieved in V1 (0.9 %).
- E009 had 2,732 against 200 (7.3 %).
- E010 had 317 against 20 (6.3 %).

This confirms that V1 was heavily truncated. Persistent rate limiting left 15 of 27 audit queries unanswered, and a
controlled one-attempt recovery added only one (E010 all-language: 317). GDELT was therefore dropped as the primary
source.

**Media Cloud feasibility (T2) and acquisition validation (T3).**
- Authentication worked, with a quota of 10,000 searches per week.
- Token pagination worked, and repeated requests returned identical pages.
- Outlet diversity was broad: E009 gave 83 outlets in 200 stories.
- Two problems were found and resolved by design:
  - **Collections overlap only partly.** E006 had 24 matches in Global English but 79 in US National. V2 therefore
    queries both collections together.
  - **Some keyword queries are imprecise.** The E009 film title is also an idiom. V2 therefore uses a pre-specified
    per-event choice between a full-text and a title-field query (§4.3).

**Table 7. Discovery volume by source** (V1 retrieved; GDELT matched in the T1 audit; Media Cloud matches for the
chosen V2 query).

| Event | V1 retrieved | V1 hit cap | GDELT matched, all languages | GDELT matched, English | V2 query | Media Cloud matches |
|---|---:|---|---:|---:|---|---:|
| E001 | 200 | yes | — | — | full text | 267 |
| E002 | 200 | yes | 3,417 | — | full text | 2,353 |
| E003 | 20 | yes | — | 2,322 | full text | 1,795 |
| E004 | — | — | 19 | 17 | full text | 17 |
| E005 | 30 | no | — | 26 | full text | 159 |
| E006 | 135 | no | 135 | 132 | full text | 91 |
| E007 | 20 | yes | — | — | title field | 241 |
| E008 | 200 | yes | 211 | — | full text | 349 |
| E009 | 200 | yes | — | 2,732 | title field | 260 |
| E010 | 20 | yes | 317 | 317 | full text | 158 |

"—" = not available: no V1 GDELT file for E004, or the GDELT query was rate-limited. **E004 now has data for the
first time in the project.**

![Figure 5. Discovery volume per event (log scale): V1 retrieval vs GDELT matches vs Media Cloud matches for the chosen V2 query.](figures/figure_05_discovery_volume_by_source.png)

*Figure 5.* V1's capped retrieval (grey) sits far below the available volume for the large events. Media Cloud gives
uncapped access to several hundred to a few thousand articles per event. For E007 and E009 the counts are deliberately
smaller, because the title-field query trades recall for precision (§4.3).

## 4.3 V2 query selection (Batch 0)
**Procedure.** Two query variants were built mechanically for each event from its V1 query:
- **FT:** full text;
- **TI:** title field.

Each variant was counted and given a 20-story random sample.

**Selection rule** (fixed before any results were seen): use FT by default; switch to TI only if:
- FT's on-event share is below 0.50; and
- TI improves it by at least 0.20; and
- TI's sample has at least 10 stories.

On-event judgments were made from titles and are **provisional, not human labels**. They are saved for researcher
verification in `QUERY_PLAN_RELEVANCE_PROVISIONAL.csv`.

**Table 8. V2 query selection (Batch 0, provisional title judgments).**

| event_id | variant | n | ON_EVENT | PERIPHERAL | OFF_EVENT | on_event_share | chosen |
|---|---|---|---|---|---|---|---|
| E001 | FT | 20 | 15 | 1 | 4 | 0.75 | yes |
| E002 | FT | 20 | 19 | 1 | 0 | 0.95 | yes |
| E003 | FT | 20 | 20 | 0 | 0 | 1.00 | yes |
| E004 | FT | 17 | 13 | 4 | 0 | 0.76 | yes |
| E005 | FT | 20 | 20 | 0 | 0 | 1.00 | yes |
| E006 | FT | 20 | 19 | 1 | 0 | 0.95 | yes |
| E007 | FT | 20 | 4 | 3 | 13 | 0.20 |  |
| E007 | TI | 20 | 13 | 6 | 1 | 0.65 | yes |
| E008 | FT | 20 | 19 | 0 | 1 | 0.95 | yes |
| E009 | FT | 20 | 7 | 13 | 0 | 0.35 |  |
| E009 | TI | 20 | 20 | 0 | 0 | 1.00 | yes |
| E010 | FT | 20 | 17 | 3 | 0 | 0.85 | yes |

**Result.** Eight events keep the full-text query, with on-event shares of 0.75–1.00. Two switch to the title field:
- **E007:** 0.20 → 0.65. Full-text matches were dominated by general CES and stock-market coverage.
- **E009:** 0.35 → 1.00. Full-text matches were dominated by Oscar-adjacent coverage that mentions the film in passing.

## 4.4 V2 text acquisition (feasibility sample)
**Table 9. Retrieval funnel, T2/T3 feasibility sample (20 URLs from E006 and E009).**

| stage | n |
|---|---|
| Sampled URLs (T2) | 20 |
| Publisher HTTP 200 | 13 |
| Publisher full text (>= 150 words) | 11 |
| Publisher retrieval failed (403/406/429/robots) | 7 |
| Archive copy exists (of 8 text failures) | 8 |
| Archive fetch permitted and recovered | 6 |
| Restricted (paywall/robots), not fetched | 2 |
| Full text available after fallback | 17 |

![Figure 6. V2 text acquisition on the feasibility sample: publisher retrieval and archive fallback (n = 20 URLs).](figures/figure_06_v2_retrieval_and_archive_fallback.png)

*Figure 6.* Publisher retrieval failed for 7 of 20 URLs (35 %; Wilson 95 % CI 18–57 %). The failures were HTTP 403 ×4,
robots.txt ×1, HTTP 429 ×1 and HTTP 406 ×1. Of the 8 text failures (including one paywall teaser), all had a
Wayback copy captured within about one day of publication. All six copies that were permitted to be fetched (technical
blocks only) yielded complete text.

Copies of the paywalled page and the robots-disallowed page were located but deliberately **not fetched**. The result
is full text for 17 of 20 sample URLs. A scratchpad dry run of the production collector on E004 gave full text for 12
of 17 publisher pages.

## 4.5 V2 interim discovery (snapshot 11:24 UTC, 24 November 2026)
**Collection state.** Discovery is complete for 9 of 10 events. The snapshot holds:
- 41 result pages;
- **3,737 discovered stories**;
- **3,700 unique canonical articles**;
- **336 distinct outlets**.

E002 is still paging: 400 of 2,353 stories at the time of the snapshot.

**Canonicalisation.** URL canonicalisation merged 37 duplicate URLs (stories listed more than once, mainly in E003).
No article was discovered under more than one event. The cross-event check covers 9 complete events plus the partial
E002.

**Table 10. V2 interim discovery by event.**

| Event | Status | Matches | Stories | Unique articles | Outlets | Top-5 outlet share | HHI | English (metadata) | Repeated-title share |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E001 | complete | 267 | 267 | 267 | 85 | 0.296 | 0.028 | 1.000 | 0.322 |
| E002 | in progress | 2,353 | 400 | 400 | 58 | 0.620 | 0.100 | 0.978 | 0.172 |
| E003 | complete | 1,795 | 1,795 | 1,762 | 258 | 0.174 | 0.012 | 0.833 | 0.389 |
| E004 | complete | 17 | 17 | 17 | 14 | 0.471 | 0.087 | 0.941 | 0.118 |
| E005 | complete | 159 | 159 | 159 | 15 | 0.887 | 0.332 | 0.994 | 0.025 |
| E006 | complete | 91 | 91 | 91 | 39 | 0.374 | 0.043 | 0.978 | 0.451 |
| E007 | complete | 241 | 241 | 241 | 57 | 0.548 | 0.125 | 0.672 | 0.195 |
| E008 | complete | 349 | 349 | 349 | 91 | 0.613 | 0.245 | 0.450 | 0.103 |
| E009 | complete | 260 | 260 | 258 | 127 | 0.173 | 0.015 | 0.900 | 0.365 |
| E010 | complete | 158 | 158 | 156 | 84 | 0.266 | 0.025 | 0.873 | 0.354 |

![Figure 7. V2 interim discovery: (a) unique canonical articles per event, hatched = discovery still in progress at the snapshot; (b) outlet diversity vs top-5 outlet concentration.](figures/figure_07_v2_interim_discovery_and_outlets.png)

*Figure 7.*
- **Outlet structure differs sharply by event.**
  - E003 (Ebola) and E009 (Oscars) are broad: hundreds of outlets, top-5 share about 0.17.
  - E005 (Cebu earthquake) is dominated by a few Philippine outlets: top-5 share 0.89, HHI 0.33.
  - E008 (Google I/O) is concentrated: top-5 share 0.61.
- **Consequence:** outlet caps in the sampling frame (protocol §1.2) are essential to prevent single outlets dominating
  an event's sample.

![Figure 8. V2 interim syndication signal: share of stories whose normalised headline is repeated within the event.](figures/figure_08_v2_repeated_headline_share.png)

*Figure 8.* Identical headlines, mostly wire copy, account for 32–45 % of stories in E001, E003, E006, E009 and E010.
Exact and near-duplicate detection on the article bodies (after retrieval) will turn this headline-level signal into
syndication groups, which are the frame's unit of independence.

**Table 11. V2 interim language (Media Cloud metadata) and top outlets.**

| Language | Stories | | Outlet | Stories |
|---|---:|---|---|---:|
| en | 3,107 | | yahoo.com | 354 |
| zh | 262 | | indiatimes.com | 165 |
| fr | 71 | | inquirer.com | 101 |
| ro | 56 | | bbc.com | 99 |
| de | 41 | | gmanetwork.com | 96 |
| pt | 31 | | news18.com | 92 |
| es | 30 | | hindustantimes.com | 81 |
| it | 24 | | independent.co.uk | 75 |
| sw | 19 | | dw.com | 62 |
| hi | 17 | | reuters.com | 60 |

**Language.** 83.1 % of discovered stories carry English metadata. E008 is the main exception (45 % English), with
substantial Chinese, Hindi and Vietnamese coverage. In V2, language is determined on the extracted body text with a
recorded detector and probability. Non-English articles are excluded from the English main frame by a logged rule and
kept in the registry.

**Outlet concentration.** The 15 largest outlets hold 37.3 % of stories. The aggregator yahoo.com is the largest
single source (354 stories), which the sampling design caps per outlet and per event.

## 4.6 Infrastructure and integrity
- **Environment and data layer.**
  - V2 runs in an isolated environment (`.venv-v2`, CPython 3.14.7, pinned Trafilatura 2.2.0, langdetect 1.0.9,
    requests 2.34.2).
  - Phase 1A data layer: URL canonicalisation and stable IDs; exact and MinHash/LSH near-duplicate detection with
    unfrozen thresholds; syndication groups built only from logged decisions; a schema validator with a QC state
    machine; append-only writers; SHA-256 freeze manifests.
  - 50 synthetic tests pass.
- **Checkpoints during collection.** Each discovery batch is checkpointed: schema and FK validation, re-hashing of
  every raw response page, an append-only check against the previous checkpoint, and a new freeze manifest. All
  completed checkpoints passed.

---

# Chapter 5 — Measurement and annotation framework

## 5.1 Codebook development
The codebook evolved from a working V1 codebook (October 2026) through draft-0.4 (pilot) to **draft-0.5**
(`phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md`, reproduced in Appendix A). Draft-0.5 made three
decisive changes:
- **Sensationalism** is defined by counting observable devices rather than by judging the story's gravity. Plain
  description of severe facts scores 0.
- **Headline and body sensationalism** are separated.
- **Framing** is recast as Entman's four functions plus one-sidedness.

A **quotation rule** applies to S and F: quoted wording counts only when the outlet adopts it. **Evidence spans** are
required for higher scores, and an INSUFFICIENT_BODY code handles teasers.

**Table 3. Codebook draft-0.5 constructs.**

| Construct | Scale | Status | Evidence required |
|---|---|---|---|
| S_head (headline sensationalism) | 0–2 ordinal | primary | span + rationale at 2 |
| S_body (body sensationalism) | 0–4 ordinal | primary | span + rationale at ≥ 2 |
| D (headline–body misalignment) | 0–2 ordinal (binary collapse permitted before freeze) | primary | span + rationale at ≥ 1 |
| F1 problem definition | 0/1 | secondary | rationale |
| F2 causal attribution | 0/1 | secondary | span + rationale if present |
| F3 moral evaluation | 0/1 | secondary | span + rationale if present |
| F4 remedy | 0/1 | secondary | span + rationale if present |
| F5 one-sidedness | 0–2 | secondary | rationale |
| R1–R4 (Part C, V2) | 0–2 / NA (R3) | exploratory | span for every score ≥ 1 |

## 5.2 Calibration and reliability evidence
Two agreement exercises were completed (Table 4, Figure 9).

**Table 4. Human agreement results (Krippendorff's α, 95 % bootstrap CI).**

| exercise | construct | metric | alpha | ci95_lo | ci95_hi |
|---|---|---|---|---|---|
| Pilot (draft-0.4, 40 items) | S_head | ordinal | 1.000 | 1.000 | 1.000 |
| Pilot (draft-0.4, 40 items) | S_body | ordinal | 0.883 | 0.754 | 0.965 |
| Pilot (draft-0.4, 40 items) | D | ordinal | 0.919 | 0.691 | 1.000 |
| Calibration round 1 (draft-0.5, 40 units) | S_head | ordinal | 0.253 | -0.099 | 0.551 |
| Calibration round 1 (draft-0.5, 40 units) | S_body | ordinal | 0.281 | -0.035 | 0.550 |
| Calibration round 1 (draft-0.5, 40 units) | D | ordinal | 0.097 | -0.162 | 0.480 |
| Calibration round 1 (draft-0.5, 40 units) | F1 | nominal | 0.844 | 0.643 | 1.000 |
| Calibration round 1 (draft-0.5, 40 units) | F2 | nominal | 0.337 | -0.013 | 0.631 |
| Calibration round 1 (draft-0.5, 40 units) | F3 | nominal | 0.109 | -0.197 | 0.434 |
| Calibration round 1 (draft-0.5, 40 units) | F4 | nominal | 0.097 | -0.162 | 0.480 |
| Calibration round 1 (draft-0.5, 40 units) | F5 | ordinal | 0.298 | -0.043 | 0.589 |

![Figure 9. Human agreement: pilot under draft-0.4 (grey, open squares) vs calibration round 1 under draft-0.5 (blue, filled circles). Dotted and dashed vertical lines mark 0.667 and 0.800.](figures/figure_09_human_agreement_pilot_vs_calibration.png)

*Figure 9.* The contrast is stark.
- **The pilot:** high agreement, under an unapproved codebook, on a partly enriched sample, with provenance
  limitations.
- **Calibration round 1:** no primary construct reached the pre-specified criterion (α ≥ 0.800 with lower bound ≥
  0.667). F1 alone reached the 0.667 floor.

**Disagreement analysis.** 96 of 320 cells disagreed, and the disagreement was strongly directional: one annotator
used higher categories in 80 of the 96. It concentrated on three things:
- adjacent-category thresholds;
- whether a passage counts as a device at all;
- whether causal statements, evaluations or remedies are the outlet's own.

D and F4 show the "high raw agreement, low α" pattern typical of skewed categories (80 % raw agreement, α ≈ 0.10).

## 5.3 V2 measurement design: one annotator
V2 has exactly one human annotator, the researcher. Inter-annotator reliability is therefore not obtainable, and no
report describes single-annotator results as inter-annotator agreement. The design replaces it with five elements:
1. **A frozen, span-evidenced codebook (v0.6 → frozen v0.7)** with minimal changes:
   - a device decision tree for S_head;
   - a count-and-position tree for S_body;
   - a `central_claim` field;
   - a D mismatch checklist;
   - spans for every score ≥ 1;
   - Part C (R1–R4);
   - `seen_before` and an annotation-conditions log.
2. **Self-calibration:** 15 units, not analysed.
3. **A formal pilot:** 40 units, with timing.
4. **Intra-annotator stability:** repeat annotation embedded unannounced in normal batches. Repeats follow a gap of at
   least 14 days, carry new IDs, and the first-session labels are sealed.
5. **An optional external anchor:** S_head on Webis-Clickbait-17 headlines against the five-rater crowd mean.

**Stability rule assessment (simulation).** Addendum A1 proposed 20 repeated items and the gate "α ≥ 0.800 and CI
lower bound ≥ 0.667". A synthetic simulation was run (two sessions; 200 datasets × 200 bootstrap resamples per cell;
no project data).

**Table 24. Probability of passing the stability gate (pass rate / median CI width).**

| True stability | Scale | n = 20 | n = 40 | n = 80 | n = 120 |
|---|---|---|---|---|---|
| 0.80 | 3-category, balanced | 0.32 / 0.49 | 0.26 / 0.38 | 0.43 / 0.27 | 0.49 / 0.22 |
| 0.85 | 3-category, balanced | 0.42 / 0.42 | 0.52 / 0.31 | 0.70 / 0.24 | 0.82 / 0.20 |
| 0.90 | 3-category, balanced | 0.57 / 0.29 | 0.68 / 0.27 | 0.92 / 0.19 | 0.98 / 0.16 |
| 0.85 | binary, 85 % zeros (D-like) | 0.48 / degenerate | 0.34 / 0.40 | 0.48 / 0.33 | 0.62 / 0.26 |

**Conclusion and adopted recommendation.** With 20 items the gate mostly measures sampling noise, so the repeat sample
must be larger. A follow-up run showed that the two-part gate behaves almost identically to a lower-bound-only gate at
n = 80, so the thresholds are kept. The recommendation is therefore:
- **at least 80 repeated items, 120 preferred;**
- for D, positive-specific agreement as well, with "not estimable" if fewer than 15 positives occur.

Stability is reported as stability, an upper bound on reliability that memory can inflate. It is not reproducibility.

**Distinguishing the evidence:**
- **stability:** intra-annotator α and drift;
- **reliability:** not available with one annotator;
- **measurement validity:** audit-trail spans; the external S_head anchor;
- **construct validity:** definitions, distinctness between constructs, and convergent checks for RS once licences
  clear.

## 5.4 Article relevance screening
Under the QC protocol, automated pre-screening may flag articles but **never excludes them for relevance**; a human
decides. Screening uses one representative per exact content cluster and runs in **random order within event ×
event-day strata**, with a recorded seed. It stops when the stratum's target is reached, which keeps inclusion
probabilities computable.

**What the screener sees and doesn't see.**
- **Shown:** an event card, the headline and the first three paragraphs, plus an expand option.
- **Hidden:** outlet, URL, retrieval method, pre-screen result and language score.
- Key-term highlighting is off, to avoid keyword anchoring.

**Decisions:**
- INCLUDE (the event is the main subject; REL-1/REL-2);
- EXCLUDE, with a reason code: REL_OFF_EVENT, REL_PASSING_MENTION, REL_MULTI_STORY, NOT_AN_ARTICLE or TYPE_*;
- UNSURE, which goes to a second look at least 24 hours later with the full text. If the item is still unresolved, it
  stays HOLD (outside the frame, counted in the funnel).

**Consistency.** A 10 % intra-rater re-screen is reported as screening consistency.

**Tooling.** A local screening application has been implemented (`scripts/v2_screening/`, 8 synthetic tests passing):
- a browser interface;
- a workbook export;
- an append-only decision store;
- a relevance decision guide;
- progress tracking.

At 11:16 UTC it held 2,128 candidate records built from the discovery tables. Screening starts once article text is
available after retrieval.

## 5.5 Data recording and quality control
Every human decision is recorded with the reviewer role, the rule IDs, the evidence span, a timestamp and the time
spent. Annotation batches are validated for completeness, spans, scale ranges and codebook version, then hashed and
locked. Corrections are append-only rows with reasons. AI output is never used as a label, a pre-annotation or a
second rater.

---

# Chapter 6 — Statistical analysis

## 6.1 Event differences in the V1 labels
**Scope.** Events with at least 20 eligible records were compared: E001, E002, E005, E006, E008 and E009 (702
records).

**Method.** Kruskal–Wallis tests with η²_H; Holm correction across constructs; pairwise Mann–Whitney tests
Holm-corrected across 45 pairs. Each test was repeated with one random record per (event, content cluster) and with
cluster means.

**Table 6. Event differences and syndication sensitivity (AI-assisted labels).**

| construct | analysis_label | n | kruskal_H | epsilon_squared | holm_adjusted_omnibus_p | significant_pairwise_of_15 |
|---|---|---|---|---|---|---|
| S | All records | 702 | 166.425 | 0.232 | 1.3e-33 | 9 |
| S | One record per cluster | 486 | 25.861 | 0.043 | 1.9e-04 | 2 |
| S | Cluster means | 486 | 25.634 | 0.043 | 2.1e-04 | 2 |
| F | All records | 702 | 112.082 | 0.154 | 3.0e-22 | 8 |
| F | One record per cluster | 486 | 88.524 | 0.174 | 4.1e-17 | 8 |
| F | Cluster means | 486 | 89.237 | 0.175 | 2.9e-17 | 8 |
| D | All records | 701 | 36.413 | 0.045 | 7.9e-07 | 4 |
| D | One record per cluster | 485 | 18.030 | 0.027 | 0.003 | 0 |
| D | Cluster means | 485 | 16.147 | 0.023 | 0.006 | 0 |

![Figure 10. V1 event effect sizes for S, F and D: all records vs one record per cluster vs cluster means (6 events).](figures/figure_10_v1_event_effects_syndication_control.png)

*Figure 10.*
- **Sensationalism:** the large record-level event effect (η²_H = 0.232, 9 of 15 pairs significant) shrinks to 0.043
  (2 pairs) once each syndicated body is counted once.
- **Framing:** the difference is robust (0.154 → 0.174, 8 pairs in both analyses).
- **Misalignment:** small throughout, with no significant pairs after deduplication.

**Sensitivity analyses.**
- Removing any single outlet (394 domains, one at a time) changed η²_H by at most 0.007.
- Cluster-bootstrap and domain-bootstrap CIs (2,000 resamples) give the same ordering.

**Interpretation.** Record-level p-values assume independent articles and overstate the evidence, so the deduplicated
estimates are the defensible ones. Event and outlet composition cannot be separated in V1: only six of 15 event pairs
share an outlet with at least two articles.

## 6.2 Distributions and outlets
- **Skew:** S, F and D are all skewed (Table 5); the highest categories are almost empty.
- **Outlets:** concentration is moderate (top-10 share 18.8 %). Outlet-level comparisons in V1 were restricted to
  outlets with at least five articles (`Phase3_Analysis/tables/domain_comparisons_minimum_n5.csv`).

## 6.3 New statistical analyses of the RS features
Section 8.3 reports new exploratory analyses run for this report on the V1 RS features:
- event comparisons with syndication control (Table 19);
- outlet comparisons (Table 20);
- length associations (Table 21).

All use Kruskal–Wallis or Spearman with Holm correction across the ten RS features.

## 6.4 Summary of statistical findings
1. **Syndication changes conclusions.** The S event effect falls by more than 80 % after deduplication. The unit of
   analysis must be the syndication group.
2. **Framing (AI-assisted) differs robustly by event.** Misalignment differs little.
3. **Event effects in the surface substantiation features are large and robust to deduplication,** with attribution
   effects up to η²_H = 0.27 (§8.3).
4. **Several RS features are related to article length** (e.g. contrastive connectives ρ = 0.28). Length must be a
   covariate in every V2 model.

---

# Chapter 7 — ABS development and analysis

## 7.1 Conceptualisation
ABS operationalises presentation as a set of text-based components, each aligned with one human construct. V1 built
four components and deliberately **no composite**: no theory justifies combining them, no target exists for weighting,
and S and F overlap (ρ = 0.54).

**Table 12. ABS components and design.**

| Component | Method | Target |
|---|---|---|
| C1 sensationalism | TF-IDF (word 1–2-grams) + multinomial logistic regression | AI-assisted S |
| C2 framing intensity | same | AI-assisted F |
| C3a alignment proxy | TF-IDF and sentence-embedding cosine, headline vs lead/body | none (label-free) |
| C3b misalignment classifier | TF-IDF + logistic regression | AI-assisted D |
| C4 presentation formatting | capitals, punctuation, urgency terms, emoji | none (label-free) |

**Evaluation design.**
- Units are input groups (S 544, F 542, D 545). Groups with conflicting labels across identical copies were excluded.
- Five-fold cross-validation grouped by content cluster, with cluster-bootstrap CIs (1,000 resamples).
- Leave-one-event-out evaluation on the six larger events.
- Hyperparameters fixed in advance.

## 7.2 Results
**Table 13. ABS cross-validated performance (vs AI-assisted labels).**

| Component | n | Accuracy (baseline) | Macro-F1 [95 % CI] (baseline) | QWK [95 % CI] | Within-one accuracy | LOEO mean macro-F1 |
|---|---:|---|---|---|---:|---:|
| C1 S | 544 | 0.566 (0.551) | 0.327 [0.292–0.441] (0.142) | 0.420 [0.316–0.520] | 0.960 | 0.246 |
| C2 F | 542 | 0.555 (0.434) | 0.428 [0.383–0.470] (0.121) | 0.536 [0.451–0.608] | 0.934 | 0.213 |
| C3b D | 545 | 0.776 (0.848) | 0.258 [0.227–0.369] (0.184) | 0.250 [0.134–0.372] | 0.921 | 0.300* |

\*C3b's leave-one-event-out macro-F1 is inflated by events with almost a single class. Its leave-one-event-out QWK is
**0 for every event**, because it predicts only "aligned".

**Label-free components.**
- C3a similarity gives an AUC for D > 0 between 0.48 and 0.54, with every CI including 0.5.
- C4's headline device count is unrelated to S (ρ = 0.007).

![Figure 11. ABS component performance: (a) cross-validated macro-F1 with 95 % CI vs majority baseline and leave-one-event-out mean; (b) macro-F1 per held-out event.](figures/figure_11_abs_cross_validated_vs_held_out.png)

*Figure 11.* Within training events, C1 and C2 clearly beat the majority baseline on macro-F1, but only modestly on
accuracy. On held-out events they fall towards baseline. For example, C1 on E008 reaches 0.31 accuracy against a
0.66 baseline (Table 14).

**Table 14. Leave-one-event-out performance.**

| component | held_out_event | n | accuracy | majority_baseline_accuracy | macro_f1_present_classes | qwk |
|---|---|---|---|---|---|---|
| C1 Sensationalism (S) | E001 | 65 | 0.631 | 0.431 | 0.341 | 0.483 |
| C1 Sensationalism (S) | E002 | 139 | 0.504 | 0.518 | 0.194 | 0.055 |
| C1 Sensationalism (S) | E005 | 24 | 0.583 | 0.583 | 0.381 | 0.103 |
| C1 Sensationalism (S) | E006 | 60 | 0.500 | 0.550 | 0.167 | 0.021 |
| C1 Sensationalism (S) | E008 | 128 | 0.312 | 0.664 | 0.148 | 0.045 |
| C1 Sensationalism (S) | E009 | 97 | 0.505 | 0.526 | 0.245 | 0.195 |
| C2 Framing intensity (F) | E001 | 64 | 0.688 | 0.688 | 0.164 | 0.138 |
| C2 Framing intensity (F) | E002 | 139 | 0.460 | 0.410 | 0.170 | 0.075 |
| C2 Framing intensity (F) | E005 | 24 | 0.583 | 0.458 | 0.372 | 0.273 |
| C2 Framing intensity (F) | E006 | 60 | 0.467 | 0.433 | 0.189 | 0.048 |
| C2 Framing intensity (F) | E008 | 127 | 0.528 | 0.433 | 0.211 | 0.108 |
| C2 Framing intensity (F) | E009 | 97 | 0.299 | 0.278 | 0.171 | 0.213 |
| C3b Misalignment (D) | E001 | 64 | 0.938 | 0.938 | 0.323 | 0.000 |
| C3b Misalignment (D) | E002 | 139 | 0.755 | 0.755 | 0.215 | 0.000 |
| C3b Misalignment (D) | E005 | 24 | 0.917 | 0.917 | 0.478 | 0.000 |
| C3b Misalignment (D) | E006 | 62 | 0.903 | 0.903 | 0.237 | 0.000 |
| C3b Misalignment (D) | E008 | 128 | 0.805 | 0.805 | 0.223 | 0.000 |
| C3b Misalignment (D) | E009 | 97 | 0.928 | 0.928 | 0.321 | 0.000 |

![Figure 12. ABS predicted vs label category distributions (out-of-fold; S n = 544, F n = 542, D n = 545).](figures/figure_12_abs_predicted_vs_label_distributions.png)

*Figure 12.* Predictions regress towards the middle categories. S = 4, F = 4 and D = 3–4 are never predicted, and
S = 3 is predicted once, incorrectly.

## 7.3 Ablation and diagnosis
**Table 15. Input ablation (Δ macro-F1 vs headline + body, 95 % cluster-bootstrap CI).**

| Component | Removed input | Macro-F1 | Δ macro-F1 [95 % CI] |
|---|---|---:|---|
| S | body (headline only) | 0.280 | −0.046 [−0.090, −0.016] |
| S | headline (body only) | 0.321 | −0.005 [−0.016, 0.003] |
| F | body (headline only) | 0.331 | −0.096 [−0.137, −0.055] |
| F | headline (body only) | 0.426 | −0.002 [−0.016, 0.008] |
| D | body (headline only) | 0.222 | −0.036 [−0.075, −0.010] |
| D | headline (body only) | 0.258 | −0.0005 [−0.003, 0.003] |

![Figure 13. ABS input ablation: removing the body costs more than removing the headline.](figures/figure_13_abs_input_ablation.png)

*Figure 13.* Removing the headline changes nothing. Removing the body costs 0.04–0.10 macro-F1. For headline
sensationalism and headline–body misalignment, constructs anchored in the headline, this is the opposite of what a
construct-valid model would show. It indicates that the classifiers rely on body content, which encodes the event.

**Event-shortcut diagnosis.** The predictions depend on event far more than their targets do (η²_H of predictions vs
labels):
- S: 0.15 vs 0.08;
- F: 0.60 vs 0.17;
- D: 0.23 vs 0.04.

The models have learned which event an article is about. C3b reads headline and body as a single bag of words, so it
**cannot represent a relation between them**: the misalignment construct is structurally out of reach for it.

## 7.4 External criterion check
**Table 16. Association with five-rater human clickbait ratings (Webis-Clickbait-17, 2,343 posts).**

| Test | Spearman ρ | 95 % CI |
|---|---:|---|
| C4 headline-device count on post text (primary) | 0.043 | 0.001–0.083 |
| C4 on article headline | 0.008 | −0.034–0.048 |
| C1 prediction | 0.093 | 0.050–0.133 |

The crowd raters themselves agreed weakly (ordinal α = 0.296). The rated unit (a social post) and the construct
(clickbait) differ from S_head, so this is an exploratory external association, not validation. It confirms that the
formatting component carries almost no human-relevant signal.

## 7.5 Assessment and V2 redesign
**Assessment.** ABS in V1 is an exploratory prototype:
- it reproduces AI-assisted labels weakly;
- it does not generalise to new events;
- it cannot model misalignment.

**V2 redesign:**
- proxies trained on human labels;
- a headline + body **pair model** for D, NLI-initialised;
- optional S_head pre-training on Clickbait-17;
- leave-one-event-out and outlet-grouped evaluation, with syndication-grouped splits;
- explicit pass/fail criteria: beat length-only and lexical baselines on held-out events, within a pre-set margin of
  within-event performance.

A proxy that fails is reported and excluded from confirmatory use.

---

# Chapter 8 — RS development and analysis

## 8.1 Framework
RS (the Reasoning-and-Substantiation profile) describes observable substantiation practices in the outlet's own voice.
It has four dimensions:
- **R1 attribution:** claims linked to identifiable sources;
- **R2 evidential support:** data, documents, observation or expert statements presented beyond assertion;
- **R3 epistemic qualification:** uncertainty signalled where the body indicates it;
- **R4 explanatory structure:** claims linked by stated reasons or causal explanation.

## 8.2 V1 feature prototype
**The prototype.** No codebook or labels for RS existed in V1. A feature specification
(`reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md`) was frozen before computation, and 13 features were
computed for 548 input groups. They are surface indicators, not human measures.

**Mapping in this report.** For this report the ten substantiation features were mapped onto the four V2 dimensions
(Table 17). This mapping is introduced here for analysis and is exploratory:
- **R2** has only a numeric-sentence proxy, which is weak.
- **R3** is a single hedge-share indicator.

**Table 17. RS feature-to-dimension mapping and distributions (548 input groups).**

| dimension | feature | count | mean | 50% | 75% | max | zero_share |
|---|---|---|---|---|---|---|---|
| Structure (control) | n_words | 548.000 | 635.743 | 489.000 | 746.500 | 4930.000 | 0.000 |
| Structure (control) | n_sentences | 548.000 | 27.367 | 20.000 | 32.000 | 238.000 | 0.000 |
| Structure (control) | mean_words_per_sentence | 548.000 | 25.106 | 22.771 | 26.388 | 327.800 | 0.000 |
| R1 Attribution | attribution_verbs_per_1k_words | 548.000 | 11.851 | 11.502 | 17.350 | 52.174 | 0.093 |
| R1 Attribution | according_to_per_1k_words | 548.000 | 1.066 | 0.000 | 1.799 | 16.129 | 0.619 |
| R1 Attribution | quoted_spans_per_1k_words | 548.000 | 12.448 | 5.693 | 11.412 | 207.110 | 0.190 |
| R1 Attribution | attributed_sentence_share | 548.000 | 0.254 | 0.239 | 0.367 | 0.909 | 0.093 |
| R1 Attribution | named_attribution_sentence_share | 548.000 | 0.221 | 0.208 | 0.320 | 0.800 | 0.104 |
| R2 Evidential support (proxy) | numeric_sentence_share | 548.000 | 0.307 | 0.286 | 0.413 | 1.000 | 0.018 |
| R3 Epistemic qualification | hedged_sentence_share | 548.000 | 0.065 | 0.048 | 0.091 | 0.611 | 0.385 |
| R4 Explanatory structure | causal_connectives_per_1k_words | 548.000 | 1.134 | 0.000 | 1.669 | 16.194 | 0.644 |
| R4 Explanatory structure | contrastive_connectives_per_1k_words | 548.000 | 2.398 | 1.739 | 3.788 | 19.391 | 0.425 |
| R4 Explanatory structure | inferential_connectives_per_1k_words | 548.000 | 0.086 | 0.000 | 0.000 | 5.682 | 0.965 |

![Figure 14. RS feature distributions (V1 input groups, n = 548).](figures/figure_14_rs_feature_distributions.png)

*Figure 14.* Most features are right-skewed with substantial zero mass:
- inferential connectives are absent from 96.5 % of articles;
- causal connectives from 64.4 %;
- "according to" from 61.9 %.

Sparse features cannot discriminate between most articles.

## 8.3 New analyses: dimension structure, events, outlets, length
**(a) Correlations and dimension consistency.**

![Figure 15. RS features: Spearman correlation matrix (n = 548 input groups), including word count.](figures/figure_15_rs_feature_correlations.png)

**Table 18. RS dimension consistency (rank-based z-scores; composite justification check).**

| dimension | n_features | mean_inter_feature_rho | cronbach_alpha_rank_z | composite_supported |
|---|---|---|---|---|
| R1 Attribution | 5 | 0.449 | 0.803 | yes (α ≥ 0.70) |
| R2 Evidential support (proxy) | 1 | — | — | single indicator |
| R3 Epistemic qualification | 1 | — | — | single indicator |
| R4 Explanatory structure | 3 | 0.055 | 0.149 | no (α < 0.70) |

*Interpretation.*
- **Attribution (R1) is coherent:** its five indicators correlate (mean ρ = 0.45; α = 0.80). An attribution
  sub-score is empirically defensible.
- **Explanatory structure (R4) is not** (mean ρ = 0.06; α = 0.15). Causal, contrastive and inferential connectives
  do not behave as one dimension.
- **Across all ten features,** α = 0.60, below the 0.70 required. **A single RS composite is not supported.**

This is consistent with the V2 decision to keep RS as a profile.

**(b) Event comparisons with syndication control.**

**Table 19. RS event comparisons (6 events; Kruskal–Wallis; Holm across 10 features).**

| Dimension | Feature | η²_H input groups (n = 517) | p_Holm | η²_H one per cluster (n = 486) | p_Holm |
|---|---|---:|---:|---:|---:|
| R1 | attribution verbs /1k | 0.273 | 2.0e-28 | 0.274 | 9.1e-27 |
| R1 | "according to" /1k | 0.108 | 6.1e-11 | 0.067 | 3.0e-06 |
| R1 | quoted spans /1k | 0.066 | 8.4e-07 | 0.058 | 1.2e-05 |
| R1 | attributed sentence share | 0.244 | 2.7e-25 | 0.243 | 1.3e-23 |
| R1 | named attribution share | 0.216 | 2.4e-22 | 0.213 | 1.2e-20 |
| R2 | numeric sentence share | 0.014 | 0.047 | 0.009 | 0.094 |
| R3 | hedged sentence share | 0.092 | 2.5e-09 | 0.118 | 3.1e-11 |
| R4 | causal connectives /1k | 0.129 | 4.7e-13 | 0.067 | 3.0e-06 |
| R4 | contrastive connectives /1k | 0.090 | 3.1e-09 | 0.138 | 4.1e-13 |
| R4 | inferential connectives /1k | 0.016 | 0.047 | 0.014 | 0.072 |

![Figure 16. RS features: event effect sizes for input groups vs one record per content cluster.](figures/figure_16_rs_event_effects_syndication_control.png)

*Interpretation.* Unlike the S labels, the attribution features differ strongly by event, and the differences are
**unchanged by deduplication** (η²_H about 0.21–0.27). Attribution practice varies with the kind of story: political,
health and disaster coverage versus entertainment and technology. This is a substantive pattern for V2 and a
confounder for any RS–error analysis: RS must be modelled with event controls.

The numeric-sentence proxy for R2 shows almost no event structure.

**(c) Outlet comparisons.**

**Table 20. RS outlet comparisons (20 outlets with ≥ 5 input groups; n = 203; Holm across 10 features).**

| feature | n | k_outlets | H | eta2_H | p | p_holm_11 |
|---|---|---|---|---|---|---|
| attribution_verbs_per_1k_words | 203 | 20 | 45.239 | 0.143 | 6.3e-04 | 0.005 |
| according_to_per_1k_words | 203 | 20 | 17.245 | -0.010 | 0.573 | 1.000 |
| quoted_spans_per_1k_words | 203 | 20 | 58.416 | 0.215 | 6.9e-06 | 6.9e-05 |
| attributed_sentence_share | 203 | 20 | 46.370 | 0.150 | 4.4e-04 | 0.004 |
| named_attribution_sentence_share | 203 | 20 | 41.037 | 0.120 | 0.002 | 0.017 |
| numeric_sentence_share | 203 | 20 | 25.650 | 0.036 | 0.140 | 0.701 |
| hedged_sentence_share | 203 | 20 | 17.046 | -0.011 | 0.587 | 1.000 |
| causal_connectives_per_1k_words | 203 | 20 | 22.070 | 0.017 | 0.281 | 0.882 |
| contrastive_connectives_per_1k_words | 203 | 20 | 34.776 | 0.086 | 0.015 | 0.089 |
| inferential_connectives_per_1k_words | 203 | 20 | 23.390 | 0.024 | 0.221 | 0.882 |

*Interpretation.* Attribution and quotation practices differ between outlets (η²_H 0.12–0.22, Holm p < 0.02),
consistent with house styles. Hedging and connectives do not. Outlet and event are partly confounded in V1, so these
effects are descriptive.

**(d) Length association.**

**Table 21. RS features vs log word count (Spearman, n = 548, Holm across 10 features).**

| feature | spearman_rho_vs_log_words | p | p_holm_11 |
|---|---|---|---|
| attribution_verbs_per_1k_words | -0.039 | 0.362 | 1.000 |
| according_to_per_1k_words | 0.023 | 0.594 | 1.000 |
| quoted_spans_per_1k_words | 0.138 | 0.001 | 0.007 |
| attributed_sentence_share | 8.2e-04 | 0.985 | 1.000 |
| named_attribution_sentence_share | -0.012 | 0.773 | 1.000 |
| numeric_sentence_share | -0.157 | 2.2e-04 | 0.002 |
| hedged_sentence_share | 0.217 | 2.7e-07 | 2.5e-06 |
| causal_connectives_per_1k_words | 0.151 | 4.0e-04 | 0.003 |
| contrastive_connectives_per_1k_words | 0.276 | 4.9e-11 | 4.9e-10 |
| inferential_connectives_per_1k_words | 0.001 | 0.972 | 1.000 |

*Interpretation.* Longer articles hedge more (ρ = 0.22), use more contrastive (ρ = 0.28) and causal (ρ = 0.15)
connectives and more quotations (ρ = 0.14), and have a lower share of numeric sentences (ρ = −0.16). Length is
therefore a necessary covariate. The attribution shares are length-independent, which makes them the cleanest RS
indicators.

## 8.4 ABS × RS relationship (Phase 6.1, exploratory)
**Method.** Six ABS outputs were correlated with 11 RS features (66 Spearman correlations, content-cluster bootstrap
CIs, plan frozen before analysis).

**Results.**
- **All associations are small:** maximum |ρ| = 0.299.
- **14 survive Holm correction** across the 66.
- **17 are stable** across the cluster-level and short-text variants.
- **The largest stable association** is predicted sensationalism with hedged-sentence share: ρ = 0.30 [0.19, 0.41].
  Predicted framing is also associated with hedging (ρ = 0.24).

**Table 22. ABS × RS associations — selected stable results (n = 544 input groups).**

| ABS output | RS feature | ρ | 95 % CI | p_Holm (66) |
|---|---|---:|---|---:|
| S (out-of-fold) | hedged sentence share | 0.299 | 0.190–0.412 | 7.3e-11 |
| C3a cosine headline–lead (TF-IDF) | attributed sentence share | 0.246 | 0.160–0.335 | 3.8e-07 |
| F (out-of-fold) | hedged sentence share | 0.241 | 0.161–0.322 | 9.0e-07 |
| C3a cosine headline–lead (TF-IDF) | named attribution share | 0.238 | 0.150–0.325 | 1.2e-06 |
| C3a cosine headline–lead (TF-IDF) | attribution verbs /1k | 0.233 | 0.140–0.326 | 2.2e-06 |
| C3a cosine headline–lead (embedding) | attribution verbs /1k | 0.227 | 0.136–0.308 | 5.3e-06 |

The six strongest of the 17 stable associations are shown; all 66 are in `tables/T19_v1_abs_rs_stability.csv` and
the source file `models/phase6_v1/run_20261123c/6_1_stability_classification.csv`.

![Figure 17. ABS outputs × RS features: Spearman correlations (n = 544 input groups; 66 pairs). • marks the 17 associations that are stable across cluster-level and short-text variants.](figures/figure_17_abs_x_rs_associations.png)

*Interpretation.* Presentation-oriented proxies and sourcing indicators are largely distinct.
- **Sensationalism–hedging:** this modest link may reflect topic (speculative health or disaster coverage) rather than
  a construct-level relation.
- **Headline–lead similarity and attribution:** the second recurring pattern links them. It is consistent with
  wire-style reporting, which tends both to restate the headline in the lead and to attribute heavily, and it is
  plausibly an outlet-style effect.

Neither side is validated.

## 8.5 Assessment and V2 plan
Plan v1.1 R2 keeps RS as a profile. The evidence above supports that, with one refinement: **R1 attribution behaves as
a coherent dimension; R4 does not.**

**V2 plan:**
- human-coded R1–R4 with evidence spans (codebook Part C, exploratory);
- convergent checks against PARC-3.0 attribution, NewsClaims-style claim and evidence detection, and Webis-Editorials
  argument units, each only after its licence audit;
- discriminant checks against S, F5 and length;
- no composite unless the pre-registered rule passes.

---

# Chapter 9 — Experimental results and hypothesis status

## 9.1 Executed experiments (V1, exploratory)
| ID | Objective | Method | Key numerical result | Status |
|---|---|---|---|---|
| X1 | Can text classifiers reproduce the labels? | grouped 5-fold CV, cluster bootstrap | macro-F1 0.33 / 0.43 / 0.26 (S/F/D) vs baselines 0.14 / 0.12 / 0.18 | completed |
| X2 | Do they generalise to new events? | leave-one-event-out (6 events) | mean macro-F1 0.25 / 0.21; D QWK = 0 on every event | completed (negative) |
| X3 | What do they rely on? | input ablation | removing the body costs 0.04–0.10 macro-F1; removing the headline costs ≈ 0 | completed |
| X4 | Event shortcut? | η²_H of predictions vs labels | F: 0.60 vs 0.17 | completed |
| X5 | External human criterion | Spearman vs Webis-Clickbait-17 crowd mean (2,343 posts) | ρ ≤ 0.093 | completed (exploratory) |
| X6 | ABS–RS relationship | 66 Spearman correlations, cluster bootstrap | max \|ρ\| 0.30; 17 stable | completed (exploratory) |
| X7 | Proxy vs one human annotator | C1 vs calibration annotator S_body (40 units) | ρ = 0.31 | descriptive only |
| X8 | RS dimension structure (this report) | rank-based α; event / outlet / length tests | R1 α 0.80; R4 α 0.15; all-feature α 0.60 | completed (exploratory) |

## 9.2 Hypothesis status
**Table 23. Hypothesis and experiment status.**

| ID | Hypothesis | Required data | Status | What is needed |
|---|---|---|---|---|
| P1 | S/D add out-of-sample value beyond entropy within L | D-B benchmark predictions + human S/D on a stratified CE/CC sample | **not yet executable** | benchmark licence audit; classifier; frozen codebook; single-annotator pilot; sample size by simulation |
| P2 | S × predicted-class interaction | same | not yet executable | same |
| P3 | Stronger in the shifted target than in-distribution | same + in-distribution sample | not yet executable | same |
| P4 | Robust to outlet and topic controls | same | not yet executable | same |
| RS family | RS dimensions add value | same + R1–R4 labels | not yet executable | Part C codebook |
| P5 (E2) | Risk-informed selection improves TTA at matched retention | validated proxies + E1 P1 supported | **conditional**; prerequisites unmet | E1 result; Phase 4/5 proxies passing; risk score AUROC CI > 0.5 on target-dev |
| H-AR | ABS–RS relationship | proxies, human labels | exploratory evidence (X6) | human-validated measures |
| H-HO | Held-out generalisation of proxies | D-C labels | exploratory negative evidence (X2) | V2 labels |

## 9.3 Experiment 1 — specification
- **Population:** target-test predictions in condition C1 (source-held-out).
- **Confident set L:** entropy ≤ q-quantile, with q fixed on target-dev (0.40 primary; 0.20 and 0.60 as sensitivity).
- **Outcome:** confident error vs confident correct.
- **Models:**
  - baseline: logistic model with entropy, predicted class, topic or event, outlet group and log length;
  - expanded: baseline + human S/D block.
- **Primary metric:** Δ log-loss under outlet-grouped cross-validation, population-weighted by inclusion
  probabilities.
- **Inference:** outlet-cluster bootstrap CI; the CI must exclude 0 and exceed the pre-registered smallest effect of
  interest.
- **Multiplicity:** Holm across P1, P2 and P4.
- **Measurement error:** SIMEX sensitivity, using stability as an upper bound on reliability.
- **No in-sample metric is primary.**

## 9.4 Experiment 2 — specification (conditional)
- **Comparison:** Tent-style adaptation; entropy selection (B0) vs risk-informed exclusion at **matched retention**
  (I).
- **Controls:** random exclusion (B1); no adaptation (B2); oracle exclusion (B3, an upper bound only).
- **Primary metric:** macro-F1, paired over at least 5 seeds plus an item bootstrap.
- **Retention.** The earlier choice of 40 % retention has no empirical basis. The adopted rule fixes the primary
  retention on target-dev as the value that maximises the *baseline's* post-adaptation macro-F1. The intervention must
  therefore beat a tuned baseline.
- **If prerequisites fail:** E2 is reported as not conducted, or as a single labelled exploratory run.

---

# Chapter 10 — Discussion

## 10.1 Main findings
1. **Measurement is the bottleneck, and it is addressable.**
   - Low calibration agreement concentrated at category thresholds and in constructs without worked examples.
   - These are codebook problems, which v0.6/v0.7 addresses with decision trees, a central-claim step, a mismatch
     checklist and mandatory spans.
2. **Syndication is a first-order methodological issue.**
   - It inflated V1's sensationalism event effect fivefold.
   - It affects 32–45 % of discovered V2 stories in several events.
   - The V2 frame therefore uses syndication groups as units.
3. **Text classifiers learn events.**
   - ABS components amplified event dependence and failed on new events.
   - The ablation shows reliance on body content.
   - Construct-valid proxies need headline–body pair models, human targets and event-held-out evaluation.
4. **Substantiation features have structure.**
   - Attribution is a coherent, length-independent dimension with strong event and outlet variation.
   - Explanatory structure, as measured by connectives, is not one dimension.
5. **The data foundation now exists.**
   - V2 replaces a capped, single-query corpus (759 records) with uncapped discovery (3,700+ unique articles, 336
     outlets so far).
   - It has canonical identities, full provenance, and verified integrity at every checkpoint.

## 10.2 Relationship to the research question
The central question remains open, and the project is now structured to answer it honestly:
- **E1** will test whether human-measured presentation adds out-of-sample information beyond entropy for confident
  errors.
- **E2** will test whether that information can be used, and only if E1 and the proxy validations succeed.

V1's results do not predict the E1 outcome. They show that any automated proxy built today would measure event
identity rather than presentation, which is why E1 uses human measures.

## 10.3 What the evidence indicates and what remains uncertain
**Indicated:**
- presentation constructs need tighter operationalisation;
- syndication must be controlled;
- event-held-out evaluation is essential;
- attribution is a promising RS dimension.

**Uncertain:**
- whether a single annotator can reach stable measurement under v0.7;
- the prevalence of confident errors in the benchmark;
- whether any presentation signal adds out-of-sample value beyond entropy.

---

# Chapter 11 — Limitations

**Table 25. Limitations register.**

| # | Limitation | Affects | Handling |
|---|---|---|---|
| L1 | V1 labels are AI-assisted, researcher-approved; not human ground truth | V1 Phases 3–6 | stated everywhere; V2 uses human labels |
| L2 | V1 human agreement evidence is small (2 × 40 units), and the pilot has provenance issues | RQ1 | V2 single-annotator design with stability checks |
| L3 | One human annotator in V2: no inter-annotator reliability | V2 Phase 2–6 | stability ≠ reliability, stated; spans as audit trail; external S_head anchor |
| L4 | The researcher is not blind to the hypothesis | E1 | procedural blinding of strata, predictions and veracity |
| L5 | 10 events, all also used in V1 | event-level inference; event-held-out tests | event effects descriptive; V1 records excluded from V2 |
| L6 | V1 retrieval caps (7 of 9 events truncated) | V1 representativeness | corrected in V2 (uncapped discovery) |
| L7 | The frame is Media Cloud-indexed English news in two collections | V2 generalisation | stated as the frame population |
| L8 | Paywalled and robots-disallowed pages lose text | missingness | recorded per URL; missingness diagnostics |
| L9 | Archived text is a near-publication version; IA terms pending confirmation | provenance | method stratum; fallback gated on the terms check |
| L10 | Title-field queries (E007, E009) trade recall for precision | coverage | recorded per event |
| L11 | Event and outlet effects are confounded (V1) | Phase 3 | descriptive only; V2 outlet caps |
| L12 | The RS prototype uses surface features; R2 and R3 have single indicators | Phase 5 | human-coded Part C in V2 |
| L13 | No veracity benchmark acquired yet; GPU access unresolved | Phase 6 | licence audit and CPU fallback |
| L14 | Query relevance judgments and RS dimension mapping in this report are by an AI assistant from titles or feature names | Batch 0, Ch. 8 | labelled provisional; saved for researcher verification |
| L15 | The V2 statistics in this report are an interim snapshot | Ch. 4 | to be replaced by frozen-frame statistics |

---

# Chapter 12 — Conclusion and future work

## 12.1 Findings and contribution
The project has produced:
1. **A reproducible V1 pilot:** a measurement pipeline and frozen corpus, with an evidence-backed account of where
   measurement and modelling fail.
2. **A tested V2 data infrastructure,** with integrity verification at every collection checkpoint.
3. **A source strategy validated by experiment:** GDELT was rejected on evidence; Media Cloud plus publisher retrieval
   plus a restricted archive fallback reached 17/20 full-text availability.
4. **A single-annotator measurement framework** with a simulation-based correction to its stability rule.
5. **New evidence on the dimensional structure of substantiation features,** which supports a profile over a
   composite.
6. **A pre-specified experimental framework** for the central hypotheses.

## 12.2 Remaining work
1. **Complete V2 collection:** E002 discovery; registry; publisher retrieval; the archive fallback after the terms
   check.
2. **Automated QC,** then relevance screening.
3. **Dedup thresholds and syndication review,** then the frame freeze.
4. **Codebook v0.7,** then the single-annotator pilot (15 + 40 units) and repeat annotation (at least 80 items).
5. **The D-C validation set,** then the Phase 3 analyses and the Phase 4/5 proxies.
6. **Benchmark licence audit,** classifier, E1 sample, E1 annotation and E1 tests.
7. **E2, if its prerequisites hold;** then robustness analyses and the final report.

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

**Data sources and tools:**
- Media Cloud search API, `https://search.mediacloud.org/` (terms of use read 2026-11-24; effective 16 May 2023).
- Internet Archive Wayback Machine, `https://web.archive.org/` (terms to be confirmed).
- Trafilatura 2.2.0.
- langdetect 1.0.9.

---

## Appendix A — Codebook draft-0.5, Part A (annotator instructions, verbatim)

### PART A — INSTRUCTIONS FOR ANNOTATORS

#### 1. What you annotate

1. Each item is one **article**: a headline and a body. Several publication copies may stand behind it;
   you see one representative copy.
2. The **headline** is the title line shown as the headline. The **body** is everything below it,
   including any standfirst, subheading or summary line.
3. Annotate **only what the supplied headline and body show**. Do not use the publisher, URL, outside
   knowledge, search engines, other articles, or AI tools of any kind.
4. **Never judge whether the article is true.** You judge how it presents its content.
5. Ignore page furniture: subscription and paywall boxes, newsletter prompts, menus, "related stories",
   advertisements, cookie notices, author biographies.
6. Annotate each item independently. Do not discuss items with anyone until the round is closed
   (training sessions are the only exception; see the calibration protocol).

#### 2. Voice, quotations and adoption

- The **outlet's voice** is the text written by the journalist or outlet: headline, body narration,
  standfirst and captions written by the outlet.
- **Quoted material** is the words of sources, marked by quotation marks or attribution ("said",
  "according to", "told").
- **Adopted quoted material.** Quoted wording counts as the outlet's own presentation when the outlet
  **foregrounds or adopts** it, that is, when it:
  1. appears in the **headline**; or
  2. appears in the **standfirst or first paragraph** of the body; or
  3. is **repeated** by the outlet, or its claim is restated in the outlet's own narration;

  **unless the outlet explicitly distances itself from it.**
- **Distancing** means explicit outlet wording that signals non-endorsement, for example "claimed",
  "alleged", "so-called", "without offering evidence", "unverified", or presenting the statement as
  disputed. **Quotation marks alone, an attribution verb alone ("said") or an attribution tag such as
  ": Report" are not distancing.**
- This one definition applies to **S** (§3) and **F** (§5). Quoted material that is not adopted does not
  count for S or F.

#### 3. Construct S — Sensationalism (presentation intensity)

**Definition.** The degree to which the text uses **observable attention-intensifying presentation
devices**. It is judged from the text itself; the seriousness of the reported event is never counted as
sensationalism.

Observable devices:

| Device | Examples (HYPOTHETICAL) |
|---|---|
| Intensifiers and superlatives | "the most shocking", "utterly", "unprecedented" used for emphasis |
| Emotionally arousing or alarm vocabulary | "horror", "chaos", "terrifying", "nightmare" in the outlet's voice |
| Urgency markers | "BREAKING", "just in", countdown phrasing |
| Hyperbole and dramatised narration | "the city held its breath", cliff-hanger sentence structure |
| Typographic emphasis | ALL CAPS words, repeated exclamation marks |
| Direct address or curiosity gaps | "Here's what they don't want you to know", "you won't believe" |

**Rules**

- Plain description of severe facts (deaths, damage, arrests) is **not** a device. A plainly worded report
  of a deadly earthquake scores 0.
- Count what the text does, not what you think the event deserves.
- Quoted material counts only if adopted (§2).

S is recorded as **two separate scores**. They are not combined.

**S_head — headline only (0–2)**

| Score | Anchor |
|---|---|
| 0 None | No intensifying device in the headline |
| 1 Some | One mild device (e.g. a single intensifier or emotive word) |
| 2 Strong | A strong device (alarm vocabulary, urgency marker, curiosity gap, typographic emphasis) or several devices |

**S_body — body only (0–4)**

| Score | Anchor |
|---|---|
| 0 | No intensifying devices; neutral presentation |
| 1 | One or two isolated, mild devices |
| 2 | Devices recur, or one prominent device in the standfirst or first paragraph |
| 3 | Devices are frequent and shape the reading of much of the text |
| 4 | Devices dominate most of the body |

**Quotation flag.** For S_head and S_body, tick `quote_affected = YES` if adopted quoted material changed
your score; otherwise `NO`.

#### 4. Construct D — Headline–body misalignment

(Stored field name in historical data: `structural_distortion`. D measures headline–body misalignment
only, not distortion in general.)

**Definition.** The degree to which the headline misrepresents, overstates, contradicts, or omits a
material qualification of **the supplied body**. Truth is not judged; only the relation between headline
and body.

**Procedure**

1. Write down the headline's central claim, in one sentence.
2. Find the passage(s) in the body that support or qualify it.
3. Compare quantifiers, numbers, certainty (hedges such as "may", "proposed", "alleged"), actors, and tense
   (proposed vs enacted).

**Scale (3 levels)**

| Score | Anchor |
|---|---|
| 0 Aligned | The central claim and its emphasis are supported by the body, including qualifications |
| 1 Overstated / qualification omitted | The gist is supported, but the headline exaggerates, drops a material hedge or condition, or rounds a number misleadingly |
| 2 Unsupported / contradicted | The body does not support the central claim, contradicts it, or tells a materially different story |

**Rules**

- **Question headlines** ("Is X the end of Y?"): score whether the body supports the implied answer. A
  question implying an answer the body does not give is 1 or 2.
- **Quoted headline claims** attributed to a source: score whether the body reports that the source said it.
- **Live blogs:** score the headline against the body *as captured*; note in `notes` if the headline seems
  stale.
- If the body is missing, truncated before the relevant passage, or unreadable: leave D blank with code
  `INSUFFICIENT_BODY`.

#### 5. Construct F — Framing functions (secondary construct)

F is scored on the **body**, in the **outlet's voice** (adopted quoted material counts, §2). Based on
Entman's (1993) four framing functions plus one-sidedness.

| Item | Question | Score |
|---|---|---|
| F1 Problem definition | Does the outlet state what the issue *is* (defines the situation as a problem of a particular kind)? | 0 absent / 1 present |
| F2 Causal attribution | Does the outlet state what caused it, or who is responsible? | 0 / 1 |
| F3 Moral evaluation | Does the outlet judge actors or outcomes as good or bad? | 0 / 1 |
| F4 Remedy | Does the outlet recommend or endorse a solution? | 0 / 1 |
| F5 One-sidedness | 0 several perspectives given; 1 one perspective dominant; 2 only one perspective, alternatives absent or dismissed | 0–2 |

Reporting that a source holds a view is not the outlet performing the function unless the view is adopted
(§2).

#### 6. Insufficient evidence

Leave a construct **blank** and record a code; never use 0 for "cannot tell".

| Code | Use when |
|---|---|
| `INSUFFICIENT_BODY` | Body missing, too short, or truncated before relevant content |
| `UNREADABLE` | Corrupted or garbled text |
| `NOT_AN_ARTICLE` | Index page, gallery with no text, navigation page |
| `MULTI_STORY` | Several unrelated stories and no single article can be identified |
| `OTHER` | Explain in `notes` |

#### 7. Edge cases

| Case | Rule |
|---|---|
| Satire or parody | Annotate as presented; note `SATIRE`. Do not score D as misalignment because the content is satirical. |
| Opinion or editorial | Annotate normally; note `OPINION`. Evaluative language counts for S only through the listed devices; it may count for F3. |
| Speculation and hedging | Hedges are not sensational. Removing a body hedge in the headline is a D issue (level 1). |
| Attribution | Attributed claims are not the outlet's claims unless adopted (§2). |
| Numbers | A headline number that differs from the body number, or rounds it misleadingly, is D ≥ 1. |
| Live blogs and roundups | Annotate the captured snapshot only, if a single main story exists; otherwise `MULTI_STORY`. |
| Paywall or teaser | If only a teaser is visible, S_body, F and D may be `INSUFFICIENT_BODY`; S_head can still be scored. |
| Photo galleries and captions | Captions count as body text only if they form the article; otherwise `NOT_AN_ARTICLE`. |
| Translated text | Annotate the supplied English text; note `TRANSLATION` if obvious. |
| Very short text | Short is not automatically unscorable; judge each construct separately. |

#### 8. Rationale and evidence spans

Each construct has its **own** evidence field. An evidence span is the **shortest exact text** (copied
from the headline or body) that supports the score.

| Score | Required |
|---|---|
| D ≥ 1 | Evidence span **and** one-sentence rationale |
| S_body ≥ 2 | Evidence span and rationale |
| S_head = 2 | Evidence span and rationale |
| F2, F3 or F4 = present | Evidence span and rationale |
| F1 = present; any F5 score | Short rationale only |
| Any other score | Rationale optional |

A missing required span is counted as an error in calibration review.

#### 9. What you record

One row per item and construct (`templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv`): `canonical_unit_id`,
`representative_record_id`, `annotator_id`, `annotation_round`, `construct` (`S_head`, `S_body`, `D`, `F1`…
`F5`), `value` (blank if insufficient), `insufficient_evidence_code`, `rationale`, `evidence_span`,
`quote_affected` (S_head and S_body only: `YES`/`NO`), `codebook_version` (`draft-0.5`), `annotation_date`
(YYYY-MM-DD), `annotation_provenance`, `ai_tools_used` (`NONE`), `notes`.

---


## Appendix B — Data dictionary (V2 Phase 1 core tables)
| Table | Key fields | Purpose |
|---|---|---|
| events | event_id, name, category, anchor_utc, window_start_utc, window_end_utc, preregistered_sha256 | event register (hash of `event_list.csv`) |
| query_specs | query_spec_id, event_id, source, query_string, params_json (collections, platform, window, selection-rule outcome) | fixed discovery queries |
| discovery_requests | request_id, query_spec_id, request_utc, n_returned, rate_limited, attempt_no, raw_path, raw_sha256, collector_git_hash | one row per API page; raw page hash |
| discovery_hits | hit_id, request_id, rank, url_raw, url_canonical, title, outlet, language, pubdate, article_id | one row per discovered story |
| articles | article_id (A + sha256(canonical URL)[:16]), url_canonical, urls_seen, outlet_id, event_ids, first_discovered_utc, pubdate_best_utc | article registry |
| retrieval_attempts | attempt_id, article_id, method (PUBLISHER / WAYBACK), http_status, robots_allowed, outcome, capture_id, html_path, html_sha256 | provenance of every retrieval |
| text_snapshots (JSONL) | snapshot_id, article_id, source_method, extractor_version, headline, body, body_norm_sha256, content_cluster_id, n_words | extracted text |
| qc_states | qc_row_id, article_id, state, reason_code, flags, rule_id, decided_by (RULE / HUMAN), supersedes_qc_row_id | append-only QC state machine |
| lang_qc | lang_detected, lang_prob, detector version, seed, thresholds, lang_qc_status, hold reason | language flag |
| near_dup_candidates / dedup_decisions / syndication_groups | pair similarity and class; MERGE / KEEP decisions with basis; groups from decisions only | deduplication |

## Appendix C — Reproducibility
**Environments.**
- **V1 analyses:** `venv/` and `.venv` (Python 3.14.7).
- **V2 collection:** `.venv-v2`, pinned in `env/v2_requirements.lock.txt` (21 packages + pip). Media Cloud discovery
  uses the official `mediacloud` 5.1.0 client in `.venv`.
- **Report assets:** `.venv` (matplotlib 3.11.2, pandas 3.0.6, scipy 1.18.1).

**Key scripts and commands.**
- **V1:** `REPRODUCE.md`.
- **V2 collection:**
  ```
  scripts/v2_phase1/collect_v2_phase1_20261124.py {plan|discover|register|registry|retrieve|qc|verify}
  ```
- **This report's assets** (seed 20261124; input hashes in `ASSET_MANIFEST.json`):
  ```
  .venv/Scripts/python.exe -I -B scripts/report_20261124/build_report_assets.py
  ```

**Dataset versions.**
- V1 frozen dataset SHA-256 `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7`.
- V2 checkpoint manifests: `data/processed/v2_phase1_collection_20261124/manifests/`.

**Technical tests run for this report** (synthetic or unit tests; distinct from empirical validation):

| Suite | Result |
|---|---|
| V2 Phase 1A data layer (`scripts/v2_data/tests`) | 50 / 50 pass |
| V2 screening workflow (`scripts/v2_screening/tests`) | 8 / 8 pass |
| V1 ABS + validation harness (`scripts/phase4_abs/tests`) | 31 / 31 pass |
| V1 RS features (`scripts/phase5_rs/tests`) | 14 / 14 pass |
| V1 codebook tools (`scripts/phase2_draft05/tests`) | **does not load:** a missing read-only helper copy (`ro_copies/phase2_v1_runC_krippendorff_alpha.py`); pre-existing; not modified |
| Root-level GDELT tests | not run (they would issue live GDELT requests, which are prohibited) |

**Known issues.**
- A Media Cloud read timeout interrupted discovery once; the collector now retries timeouts with back-off.
- The E004 REL-2 pre-screen key terms are narrow. The pre-screen is non-binding and its sensitivity will be reported.

## Appendix D — Project completion tracker
**Table 26. Project completion tracker.**

| Phase | V1 | V2 | Next milestone |
|---|---|---|---|
| 1 Data | COMPLETE WITH LIMITATIONS | IN PROGRESS: 9/10 events discovered; registry, retrieval and QC pending | M1.2–M1.10 (protocol §10) |
| 2 Annotation | COMPLETE WITH LIMITATIONS (calibration round 1; not reliable) | PLANNED: framework, screening tool and stability design ready | codebook v0.7; pilot |
| 3 Statistics | COMPLETE WITH LIMITATIONS (AI-assisted labels) | PLANNED | after the frame freeze and labels |
| 4 ABS | NEEDS VALIDATION (exploratory prototype) | PLANNED (pair model, human targets) | after the D-C validation set |
| 5 RS | NEEDS VALIDATION (feature prototype; dimension analysis added) | PLANNED (Part C) | after the Part C pilot |
| 6 Experiments | exploratory associations only | NOT YET EXECUTABLE (benchmark, labels) | benchmark licence audit |

The primary execution checklist is `reports/research_planning/V2_REMAINING_PHASES_MASTER_EXECUTION_PROTOCOL.md` §10.

## Appendix E — Supplementary tables
All tables are in `tables/` as CSV, alongside `report_tables.md`:
- T01–T25;
- the RS correlation matrix (T13);
- the ABS × RS matrix (T18).

The V2 snapshot used for Chapter 4 is in `v2_snapshot/`.
