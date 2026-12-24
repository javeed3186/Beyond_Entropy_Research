> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Version 1.0 (preserved immutable copy). Partly revised by v1.1 (see ../v1.1_2026-11-24/); sections not revised by v1.1 remain in force as part of the approved planning framework.
> Preserved copy made 2026-11-24 from the planning workspace file `INTEGRATED_SIX_PHASE_COMPLETION_PLAN_2026-11-24.md` (source SHA-256 `bbb4fb423ed1dc8b1487348687ad227eb89686af8ac55beacf6b20622de60337`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Beyond Entropy — Integrated Six-Phase Completion Plan (planning only, 2026-11-24)

**Status: proposal for approval.** Nothing has been executed. The repository is unchanged.

Tags:
- **[V]** verified;
- **[Doc]** documented, not verified;
- **[R]** web source, not verified in files;
- **[Rec]** recommendation.

## 0. Reconciliation with earlier audits: recommendations withdrawn or revised
| Earlier recommendation (scratchpad audits / final report) | Why it is revised under this mandate | Replacement |
|---|---|---|
| "Drop or defer RS" (RS-0 option; Stage 1 reassessment §H) | It abandoned an objective because the *current* construct is empty | redesign RS as a dimensional, human-annotated construct (§D) |
| "No ABS composite" (P4-SCOPE-01; reassessment) | The composite lacked a target, not a purpose | ABS stays a validated *profile*. A combined score is built only as a Phase 6 confident-error risk score with its own held-out validation (§C4) |
| "Drop cross-medium" | There is no TV/social data in the corpus, but social posts vs articles exist externally | revised as **post vs article** presentation (§E, H-CM) |
| "Drop ABS–RS relationship" | Both measures are unvalidated now, not forever | test it on human-validated ABS and RS dimensions (H-AR) |
| "Drop weight sensitivity" | It depends on the composite | retained for the Phase 6 risk score (§E) |
| "C2 framing not validatable" | It is true for v0 F-intensity only | F is rebuilt on F1–F5 if calibration passes; otherwise it is reported as a failed construct with its data, not silently dropped |
| Final report framed as "Stage 1 only" | That was a submission-scope decision | it remains valid for the current submission; the full project continues (Version 2) |

Unchanged, because they are integrity constraints rather than scope choices:
- the AI-assisted labels are not ground truth;
- the researcher is not a blind annotator on the corpus;
- the retrieval-truncation disclosure;
- no pooling across codebook versions.

## A. Overall completion strategy
**The scientific objective is a staircase:**
1. **Measure** presentation (S, D, F) and reasoning (RS) reliably with humans.
2. **Build** validated computational proxies (ABS, RS).
3. **Test diagnostically** whether human-measured presentation and reasoning explain confident errors that entropy
   misses.
4. **Test interventionally** whether proxy-informed selection improves test-time adaptation.

Each step feeds the next and is reportable on its own.

**Version 1** (the current repository) is frozen as the pilot. **Version 2** adds four datasets, kept separate:
- **D-C** a re-sampled news corpus, for measurement and Phase 3;
- **D-B** a veracity benchmark with a documented shift, for Phase 6;
- **D-A** human annotations on both;
- **D-X** external benchmarks, for proxy pre-training and external tests.

## B. Integrated architecture (dependencies)
```
P1  D-C corpus v2 ──┐          P1  D-B benchmark (FakeNewsNet / BuzzFeed-Webis) ──┐
P1  v1 corpus (frozen pilot)   P1  D-X externals (Clickbait-17, PARC, NewsClaims,  │
                    │               XSum-faith, Webis-Editorials, Upworthy)        │
                    ▼                                                              ▼
P2  Codebook v0.6: Part A (S_head, S_body, D, F1–F5) + Part C (RS dimensions R1–R4)
    → calibration (D-C) → freeze → reliability (D-C) → adjudication
    → annotation of: D-C train/dev/test units  and  D-B stratified prediction sample (blind to veracity)
                    │                                            │
                    ▼                                            ▼
P3  measurement statistics on human labels (D-C)         P6  classifier on D-B source domain → entropy
    reliability, coverage, distinctness, outlet/event        → target-domain predictions → confident errors
    mixed models; AI-label vs human agreement                → RQ2a (human S/D/RS vs errors, P1–P4)
                    │                                            ▲
P4  ABS v2 proxies (S_head, S_body, D-pair, F) ──validated──────┤ RQ2b (P5): proxy-informed selection in TTA
P5  RS v2 proxies (R1–R4) ───────────────────validated─────────┘ H-AR, H-E (Upworthy), H-CM (post vs article)
```
**Parallel tracks:**
- P1 D-B acquisition and the classifier pipeline run **in parallel** with P2 calibration;
- external acquisition and audit run in parallel with both.

**Serial dependencies:** codebook freeze → reliability → all model validation → RQ2b.

## C. Phase-by-phase redesign

### C1. Phase 1 — Data
- **Preserve:** the 759-record v1 corpus (frozen, hashed), with a disclosed retrieval-cap limitation.
- **Weaknesses:**
  - 7 of 9 events are capped at 20 or 200 records;
  - GDELT only;
  - no veracity, engagement or medium variables;
  - small events.
- **New work:**
  1. **D-C corpus v2:**
     - pre-registered sampling: ≥ 20 events, stratified by category;
     - paginated GDELT retrieval by day-window, so no single-query cap;
     - a fixed random sample per event-day from the complete pool;
     - metadata: outlet, date, URL, language, section where available;
     - headline–body pairs preserved; syndication and near-duplicate rule fixed before sampling.
  2. **D-B benchmark:**
     - primary FakeNewsNet (PolitiFact = source domain, GossipCop = target; a topic shift) [R];
     - secondary BuzzFeed-Webis 2016 (1,627 articles, 9 publishers; journalist veracity) [R] for a publisher shift;
     - text retrieval, licence and label audit come first.
  3. **D-X:** each external dataset in its own folder, raw and unchanged.
  4. **Splits** made once by script: D-C (training / calibration / reliability / dev / test; event- and outlet-disjoint
     test) and D-B (source-train / source-dev / target-test; outlet-grouped).
- **Completion criteria:** sampling design pre-registered; QA report; no undocumented caps; split hashes fixed before
  modelling.

### C2. Phase 2 — Annotation
- **Preserve:** draft-0.5, the tools, the pilot and calibration data, and the review packet.
- **Weaknesses:**
  - calibration failure;
  - annotator provenance problems;
  - D near-degenerate;
  - no RS items.
- **New work: codebook v0.6.**
  - Part A: S_head, S_body, D, F1–F5, revised from a written review, with anchors.
  - Part C: RS dimensions R1–R4 (§D).
  - Optional binary D > 0 as primary, with D severity secondary, if prevalence requires it.
- **Process:**
  1. 3 trained external annotators (RAs or students; consent; self-declarations);
  2. written review of round 1;
  3. 2 calibration rounds;
  4. §6 sample-size calculation;
  5. freeze;
  6. reliability round on D-C (random + enrichment);
  7. adjudication (majority + discussion);
  8. single annotation of training units with 20 % double coding;
  9. annotation of the **D-B prediction sample**, blind to veracity and to model outputs.
- **Quality control:**
  - direct-to-intake returns (the researcher never edits annotation files);
  - hashed returns;
  - drift checks.
- **Completion criteria:** rule A2 evaluated per construct, with pass or fail reported; analysis labels with
  provenance; annotation provenance verifiable.

### C3. Phase 3 — Statistics
- **Preserve:** the v1 results as pilot results.
- **New work (D-C human labels):**
  - reliability gates G1–G3;
  - category coverage;
  - construct distinctness (multitrait–multimethod: between-construct correlations vs within-construct agreement);
  - event and outlet differences with **cumulative-link mixed models** (random intercepts for outlet and content
    cluster);
  - S × D × F × RS relationships on human labels;
  - AI-label vs human agreement (bounds the v1 conclusions).
- **Completion criteria:** a pre-registered analysis plan; effect sizes with CIs; multiplicity control.

### C4. Phase 4 — ABS v2
- **Preserve:** v1 code, results and audits; protocol v1 and the harness.
- **Weaknesses:** v1 trained on AI labels; event shortcut; C3b cannot model the pair; C4 near-constant.
- **Redesign:**

  | Component | Method |
  |---|---|
  | S_head | headline model; optional pre-training on Clickbait-17, tested on D-C human S_head |
  | S_body | body model trained on human S_body |
  | D | **pair model**: a cross-encoder over headline + body (NLI-initialised), fine-tuned on human D; external benchmark on XSum faithfulness [R] |
  | F1–F5 | only those that pass calibration |
  | C4 formatting | descriptive covariates |

- **Models:** a linear baseline (as v1) plus a pretrained transformer. Calibration by temperature or isotonic fitting
  on dev.
- **Evaluation:**
  - event- and outlet-disjoint test;
  - within-event evaluation (shortcut check);
  - ablation (headline / body / pair);
  - error analysis;
  - criterion validity against held-out human labels (protocol v1);
  - external tests.
- **The ABS output is a validated profile vector.** A composite exists only as the Phase 6 risk score (§E), learned on
  D-B source data and validated on target data.

### C5. Phase 5 — see §D.

### C6. Phase 6 — see §E.

## D. Phase 5 RS completion strategy

**Why the current RS fails.**
- "Reasoning" is undefined.
- The 13 features count surface markers with no target or validation.
- "Reasoning quality" as one global judgement is unlikely to be reliably annotatable.

**Alternatives compared:**

| Option | Construct | Human data | External support | Validity prospects | Verdict |
|---|---|---|---|---|---|
| RS-A | current feature index | none | none | none (descriptive only) | reject as RS; keep as baseline features |
| RS-B | single holistic "reasoning quality" score | expensive; likely low reliability | argument-quality data (IBM) are non-news | low | reject |
| **RS-C** | **dimensional journalistic-evidence construct**, 4 observable dimensions | Part C items on the same D-C units as Part A | PARC 3.0 (attribution, WSJ; research use) [R]; NewsClaims (claims + claimers, 143 articles) [R]; Webis-Editorials-16 (argument units) [R]; hedge-cue corpora | moderate–good: observable, span-based, sentence-level transfer | **select** |
| RS-D | argument mining only | high | editorials, essays | narrow; most news is not argumentative | fold into RS-C as R4 |

**RS-C dimensions** (each scored per article, with evidence spans; draft definitions for codebook v0.6):
- **R1 Attribution:** the share of the article's central claims attributed to identifiable sources (0–2).
  - Sentence-level model pre-trained on PARC-style attribution detection.
  - The current features `attributed_sentence_share` and `named_attribution_sentence_share` serve as baselines.
- **R2 Evidential support:** whether the central claim is supported by presented evidence (data, documents, expert or
  eyewitness accounts, quotations) in the outlet's voice (0–2).
  - Claim and evidence sentence detection, using NewsClaims-style claim detection.
- **R3 Epistemic qualification:** whether uncertainty is marked where the body indicates it (hedges, conditions)
  (0–1 or 0–2). This links to D (dropped hedges).
- **R4 Explanatory or argumentative structure:** whether the article gives reasons or causal explanation linking claims
  (0–2). Connectives and editorial argument-unit transfer serve as baselines.

**Overlap control.** F5 (one-sidedness) remains in F. R2 is distinct from F2 (causal attribution of the issue) by
definition. Distinctness is tested in P3 (multitrait–multimethod).

**Pipeline:**
1. Part C pilot on 20 units.
2. Calibration with Part A.
3. Reliability per dimension.
4. Models per dimension (sentence-level detectors, then article-level aggregation, then calibration).
5. Held-out validation against article-level human labels.
6. External checks (PARC / NewsClaims sentence tasks).

The **RS output is a validated profile (R1–R4)**. A combined RS is built only if the dimensions correlate as a
coherent factor (confirmatory check); otherwise it is reported as a profile.

**Contribution to Phase 6:** RS dimensions enter the RQ2a error models and H-AR.

**Completion criteria:** each dimension's reliability evaluated (pass or fail reported); proxy validity on held-out
labels against pre-set criteria; a failed dimension reported, not removed silently.

## E. Phase 6 completion strategy

**Central question.** Do presentation (S, D, F) and reasoning (R) signals identify confidently incorrect predictions
that entropy misses?

**Experiment E1 (diagnostic, RQ2a; P1–P4):**
1. Train a veracity classifier on the D-B source domain: a pretrained transformer plus a linear baseline, with
   outlet-grouped dev.
2. Predict on the target domain.
3. Compute entropy.
4. Define the **low-entropy set** at pre-specified retention levels (e.g. the 20 %, 40 %, 60 % lowest entropy).
5. Define confident errors as low-entropy items with a wrong prediction.
6. Draw a **stratified human-annotation sample** with known inclusion probabilities: correct vs incorrect, by predicted
   class, plus an in-distribution sample for P3.
7. Annotators score S/D/F/R blind to veracity, predictions and entropy.

**Models:**
- an error-prediction logistic regression on the low-entropy set, with base covariates entropy, predicted class,
  topic, source and length, plus the human S/D/R measures;
- inverse-probability weights for the sampling.

**Tests:**
- **P1:** out-of-sample gain in AUC / log-loss, with outlet-cluster bootstrap CIs, against a pre-set smallest effect of
  interest;
- **P2:** S × predicted-class interaction;
- **P3:** the effect in the target vs the source domain;
- **P4:** robustness to source and topic controls.

Robustness:
- several retention levels;
- several classifiers;
- leave-one-outlet-out.

**Experiment E2 (interventional, RQ2b; P5):** run only if P1 holds and the ABS/RS proxies meet their validation
criteria.
- **Selection rule:** entropy-only vs entropy + a proxy risk score. The risk score is the composite ABS+RS, learned on
  **source-domain** data and validated on a held-out target-dev split, with its weights frozen.
- **Adaptation:** Tent / EATA-style test-time adaptation or pseudo-label self-training.
- **Comparison:** accuracy at **matched retention**.
- **Weight sensitivity:** perturb the frozen weights; report the range.
- **Ablation:** S only, D only, R only.

**Other hypotheses:**
- **H-AR (ABS–RS relationship):** on human labels (D-C) and on validated proxies; mixed models; multitrait–multimethod.
- **H-E (engagement):** Upworthy randomised headline tests. A within-test conditional logit of clicks on validated
  S_head-proxy and formatting features. Develop on the exploratory split, confirm once on the confirmatory split [R].
- **H-CM (cross-medium, revised):** presentation in **social posts vs linked articles** for the same story. Data:
  Clickbait-17 post text vs article headline; BuzzFeed-Webis posts vs articles. Measures: the S_head proxy and human S
  on a sample. Paired tests.

  This is a documented revision of the original "cross-medium (social / TV)". TV remains out of reach without
  transcripts; that limit is recorded.
- **H-HO (held-out generalisation):** event- and outlet-disjoint tests for all proxies (Phase 4/5) and target-domain
  tests (Phase 6).
- **Ablation, robustness, error analysis:** as above.

**Leakage controls:**
- D-B and D-C are disjoint (URL and content-hash check);
- external datasets are never used as test sets for models tuned on them;
- the annotation sample is drawn after the classifier is frozen;
- the risk score is validated only on held-out target data.

## F. External datasets: exact contributions
| Dataset | Role | Phase | Contribution | Caveats |
|---|---|---|---|---|
| FakeNewsNet (PolitiFact → GossipCop) [R] | D-B primary benchmark | 1, 6 | article-level veracity labels; topic shift | GossipCop label heuristic (rating < 5); text retrieval; licence to verify |
| BuzzFeed-Webis 2016 [R] | D-B secondary; H-CM | 1, 6 | journalist ratings; posts + articles; publisher shift | small; licence to verify |
| Webis-Clickbait-17 [V] | proxy pre-training (S_head); H-CM | 4, 6 | 5-rater judgments; post vs headline | tweet unit; crowd α 0.29 |
| XSum faithfulness [R] | external D-pair benchmark | 4 | human faithfulness of summary vs document | generated summaries ≠ headlines |
| PARC 3.0 [R] | R1 sentence-level training | 5 | attribution relations in WSJ news | access via research licence (PDTB/WSJ) |
| NewsClaims [R] | R2 claim detection (evaluation / few-shot) | 5 | 889 claims, claimers, stance | COVID topic; small |
| Webis-Editorials-16 [R] | R4 transfer / external check | 5 | argument units, 3 annotators, κ 0.56 | editorials only |
| Upworthy Archive [R] | H-E | 6 | randomised clicks | data licence to verify; one publisher, 2013–15 |
| UCI News Popularity [R] | H-E replication (observational) | 6 | shares | 4 topics |

Rejected as primary resources (construct mismatch or no human labels): Media Frames Corpus, GVFC and SemEval-2023
(issue frames ≠ F1–F5; contextual only), FNC-1, CREDBANK, MultiDis, MALINT, Yoon et al., MediaSpin, SENS-HEAD,
IBM-ArgQ.

## G. Human annotation strategy
- **Annotators:** 3 trained annotators throughout (stability, majority adjudication), recruited with consent and
  payment per institutional rules. The researcher is never a blind annotator on seen units. A4/A3 may continue if
  available.
- **Load per annotator,** measured at 5–7 minutes per unit for Part A. Part C adds an estimated 2–4 minutes (to be
  measured in the Part C pilot).

  | Activity | Units | Annotators | Hours per annotator |
  |---|---|---|---|
  | Training + written review | 20 + 78 cells | 3 | ≈ 6 |
  | Calibration rounds 2–3 | 2 × 20 | 3 | ≈ 6 |
  | Reliability (D-C) | ≈ 150 (+ enrichment ≈ 40) | 3 | ≈ 20–30 |
  | Training/dev/test labels (D-C) | ≈ 800 | 1 (+ 20 % double) | ≈ 30–45 each, shared |
  | D-B prediction sample | ≈ 400–600 | 2 (+ third on disagreement) | ≈ 50–80 |

- **Total ≈ 450–650 annotator-hours.** The sizes are provisional: reliability n comes from the §6 calculation, and the
  D-B sample from a power simulation for P1/P2 using the calibration prevalences.
- **Metrics:** Krippendorff's α (ordinal or nominal) with bootstrap CIs; per-category agreement; binary D > 0
  agreement; drift checks on the double-coded units.

## H. Data acquisition strategy
1. **v1:** freeze; record hashes; never modify.
2. **D-C:**
   - collector v2 (paginated, logged) under a pre-registered event list;
   - pilot on 2 events to measure retrieval completeness;
   - full run;
   - QA, deduplication and near-duplicate rule;
   - frame and splits.
3. **D-B:** licence check, download, text retrieval with success rates logged, label audit, overlap check with D-C,
   splits.
4. **D-X:** licence check, download, audit, documentation, one folder each.

**Ethics:** licences recorded; no redistribution of copyrighted text beyond what the licences allow; annotator consent.

## I. Dependency graph (critical path in bold)
```
S0 supervisor decisions ──► P2 recruit ──► **review → v0.6 → calibration ×2 → §6 → freeze → reliability → adjudication**
        │                                                                               │
        ├─► P1 D-C design → collect → QA → frame/splits ─────────► (calibration uses D-C units)
        ├─► P1 D-B licence/acquire → classifier (P6) → entropy → **annotation sample** ◄──┘ (needs the frozen codebook)
        └─► P1 D-X acquire/audit ─► P4/P5 pre-training
P2 training labels ─► **P4/P5 proxies → validation** ─► P6 E2 (RQ2b)
P2 D-B sample labels ─► **P6 E1 (RQ2a)**
P3 statistics ◄── reliability + training labels
```

## J. Task roadmap
| ID | Phase | Task | Depends | Output | Acceptance | Priority | Human | External | Effort |
|---|---|---|---|---|---|---|---|---|---|
| S0 | all | Supervisor decisions (scope, thresholds, annotators, ethics, pre-registration; RS-C; Phase 6 design) | — | decision record | logged in the ledger | 1 | supervisor | — | 2 h |
| S1 | all | Pre-registration document (RQs, P1–P5, gates, smallest effect of interest, sampling) | S0 | hashed protocol | frozen before data | 1 | — | — | 10–15 h |
| P1.1 | 1 | Correct the v1 report (retrieval caps; environment) | — | addendum | traced to raw files | 1 | — | — | 1 h |
| P1.2 | 1 | Collector v2 + completeness pilot (2 events) | S1 | collector + report | no silent cap; completeness measured | 2 | — | GDELT | 8–12 h |
| P1.3 | 1 | D-C collection, QA, clusters, frame, splits | P1.2 | corpus v2 | hashes; QA; split hashes | 2 | — | GDELT | 15–25 h |
| P1.4 | 1 | D-B licence, text retrieval, label audit, overlap check, splits | S0 | benchmark | licence verified; retrieval ≥ pre-set rate | 2 | — | web | 10–20 h |
| P1.5 | 1 | D-X acquisition and audits (Clickbait done; PARC, NewsClaims, XSum-faith, Webis-Editorials, Upworthy, UCI) | S0 | audits | licence + schema verified | 3 | — | web | 10–15 h |
| P2.1 | 2 | Recruit, consent and onboard 3 annotators | S0 | roster | consent + declarations | 1 | yes | — | weeks |
| P2.2 | 2 | Written review of round 1 → change requests → v0.6 Part A | P2.1 | codebook v0.6 | CR register; anchors | 2 | yes | — | 10–15 h |
| P2.3 | 2 | Draft Part C (R1–R4) + 20-unit pilot | S0, P2.1 | Part C draft | per-dimension pilot α reported | 2 | yes | — | 8–12 h |
| P2.4 | 2 | Calibration rounds 2–3 (A + C) | P2.2, P2.3, P1.3 | α per round | protocol rules | 2 | yes | — | 6 h per annotator |
| P2.5 | 2 | §6 sample size + D collapse + freeze | P2.4 | frozen v1.0 | recorded | 2 | — | — | 4 h |
| P2.6 | 2 | Reliability round + adjudication (D-C) | P2.5 | α; analysis labels | rule A2 evaluated | 2 | yes | — | 20–30 h per annotator |
| P2.7 | 2 | Training/dev/test labels (D-C) | P2.5 | labels | 20 % double; drift checked | 3 | yes | — | 30–45 h per annotator |
| P2.8 | 2 | D-B prediction-sample annotation (blind) | P2.5, P6.2 | labels | blind protocol verified | 3 | yes | — | 50–80 h per annotator |
| P3.1 | 3 | Measurement statistics on human labels (pre-registered) | P2.6 | results | gates G1–G3, G6 | 3 | — | — | 15–20 h |
| P3.2 | 3 | AI-label vs human agreement (v1 bounding) | P2.6 | tables | descriptive | 3 | — | — | 3 h |
| P4.1 | 4 | ABS v2: S_head, S_body, D-pair, F models; calibration | P2.7, P1.5 | models + cards | test locked until final | 3 | — | model hub | 25–40 h |
| P4.2 | 4 | ABS validation (protocol v1, extended) + external tests | P4.1 | results | pre-set criteria | 3 | — | — | 8–12 h |
| P5.1 | 5 | RS v2 per-dimension models (PARC/NewsClaims transfer + human labels) | P2.7, P1.5 | models | as above | 3 | — | — | 25–40 h |
| P5.2 | 5 | RS validation + factor check | P5.1 | results | pre-set criteria | 3 | — | — | 8–12 h |
| P6.1 | 6 | Prior-work search (style-aware selection) | S0 | memo | — | 2 | — | web | 6–10 h |
| P6.2 | 6 | Veracity classifiers (source domain) + entropy + target predictions | P1.4 | predictions | shift documented; calibration reported | 2 | — | GPU helpful | 20–40 h |
| P6.3 | 6 | E1 RQ2a analysis (P1–P4) | P2.8 | results | pre-registered | 4 | — | — | 15–20 h |
| P6.4 | 6 | Risk score (ABS+RS), trained on source and validated on target-dev | P4.2, P5.2, P6.2 | frozen score | held-out validation | 5 | — | — | 10–15 h |
| P6.5 | 6 | E2 RQ2b TTA experiments (P5) + weight sensitivity + ablation | P6.3 (P1 holds), P6.4 | results | matched retention | 5 | — | GPU | 25–40 h |
| P6.6 | 6 | H-AR, H-E (Upworthy), H-CM (post vs article) | P4.2, P5.2, P1.5 | results | pre-registered | 4 | sample | — | 20–30 h |
| P7 | all | Final report, reproducibility audit, archive | all | thesis | every number traced | 6 | — | — | 30–50 h |

## K. Resources and timeline
- **Researcher:** about 300–450 h.
- **Annotation:** about 450–650 annotator-hours. Cost = hours × local rate, plus platform or contract overheads; not
  estimable without the institutional rate.
- **Compute:** linear models on CPU; transformer fine-tuning (base-size, a few thousand items) is feasible on one
  consumer GPU or a modest cloud GPU, roughly tens of GPU-hours (not measured).
- **Calendar:** about 6–8 months with 3 part-time annotators. The critical path is recruitment → calibration →
  reliability → D-B sample annotation.
- **Can run in parallel:** P1.3, P1.4, P1.5, P6.1 and P6.2 alongside P2.2–P2.6.

## L. Risks and adaptive alternatives
| Risk | Response if it occurs |
|---|---|
| S/D fail reliability again after round 3 | collapse scales (binary D > 0; S 0–2); restrict to the dimensions that pass. If none passes, Phase 6 E1 uses those that do, and the measurement failure is reported |
| RS dimensions unreliable | keep the reliable ones; use sentence-level external labels (PARC / NewsClaims) as a criterion for R1/R2 proxies; report the rest as failed |
| FakeNewsNet text unavailable or labels too noisy | switch the primary to BuzzFeed-Webis (publisher shift), or construct a temporal shift within one benchmark; re-run the power simulation |
| No P1 effect | report the null; E2 is not run (pre-registered); this is still a complete Phase 6 answer |
| Proxies fail validation | E2 uses only validated proxies; otherwise E2 is reported as not runnable under the criteria |
| Annotator attrition or provenance issues | 3-annotator design; direct-to-intake returns; replacement annotators recalibrated |
| Upworthy licence not open | use UCI News Popularity (observational), labelled as weaker evidence |
| Compute limits | linear and distilled models; smaller target sets |

## M. Completion criteria (all six phases)
| Phase | Legitimately complete when |
|---|---|
| 1 | v1 frozen and disclosed; D-C, D-B and D-X acquired under documented designs; QA and splits hashed |
| 2 | codebook frozen; reliability evaluated per construct and RS dimension (pass or fail reported); analysis labels adjudicated with provenance; all planned annotation sets delivered |
| 3 | pre-registered measurement statistics on human labels reported with CIs and multiplicity control |
| 4 | ABS v2 proxies trained and validated against held-out human labels under pre-set criteria; external tests reported |
| 5 | RS dimensions defined, reliability evaluated, proxies validated (or failures reported); combination decided by a factor check |
| 6 | E1 (P1–P4) and, conditionally, E2 (P5) run as pre-registered; H-AR, H-E, H-CM and H-HO reported; every hypothesis has a decision: supported / not supported / not testable, with a reason |

**"Complete" means executed and reported against pre-registered criteria, including negative outcomes. It does not
mean "positive".**

## N. Next action (one)
**S0: a supervisor decision meeting** with an updated briefing. The current briefing
(`phase2_v1/03_supervisor/SUPERVISOR_BRIEFING_2026-11-21.md`) would be revised to include:
- the Calibration Round 1 result;
- the retrieval-truncation finding;
- this integrated plan (RS-C, the Phase 6 E1/E2 design, the D-B benchmark choice, the 3-annotator design and its
  hours).

The decisions requested would be:
- scope (all six phases, as redesigned);
- α thresholds;
- annotator recruitment, ethics and payment;
- the benchmark choice;
- pre-registration.

Not executed. Awaiting approval.

### Sources (web, consulted 2026-11-24)
- FakeNewsNet: https://arxiv.org/html/1809.01286 ; https://www.cs.emory.edu/~kshu5/dfn/data.html
- PARC 3.0: https://aclanthology.org/L16-1619/
- NewsClaims: https://aclanthology.org/2022.emnlp-main.403 ; https://arxiv.org/abs/2112.08544
- Prior-work search, adjacent methods: https://www.mdpi.com/2076-3417/15/21/11832 ; https://arxiv.org/abs/2601.11981 ; https://www.sciencedirect.com/science/article/pii/S0031320325001906 ; https://ijcai.org/proceedings/2025/854
- Other datasets: see `WHOLE_PROJECT_COMPLETION_AND_DATASET_FEASIBILITY_AUDIT_2026-11-24.md` (scratchpad)
