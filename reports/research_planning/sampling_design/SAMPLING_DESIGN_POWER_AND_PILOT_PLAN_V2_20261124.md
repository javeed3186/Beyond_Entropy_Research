# V2 Sampling Design, Stratification, Sample Size and Power Planning, and Two-Event Pilot (design, 2026-11-24)

> **PLANNING / DESIGN — NOT IMPLEMENTED, NOT APPROVED FOR EXECUTION.**
> - The GDELT completeness audit was not inspected or touched, and nothing here assumes its results.
> - No API call, collection, annotation, training or code change was made.
> - Numbers marked **[illustrative]** are arithmetic on stated hypothetical inputs. **They are not results or power
>   estimates.**
> - Tags:
>   - **[A]** justified now;
>   - **[B]** provisional;
>   - **[C]** needs the GDELT audit;
>   - **[D]** needs pilot data;
>   - **[E]** must be frozen before confirmatory work.

Cross-checked against:
- plan v1.0/v1.1 (`reports/research_planning/`);
- the dataset architecture design;
- the QC protocol;
- the protocol draft-0.5 §5–6, 8.

---

## Executive recommendation
1. **Two sampling systems, not one.** They are separate because they have different populations and units.

   | System | Population | Unit | Serves |
   |---|---|---|---|
   | **S-C (corpus)** | the eligible V2 news corpus (D-C) | the syndication group, then one input group within it | Phase 2 reliability, Phase 3, Phase 4/5 training and validation |
   | **S-B (benchmark predictions)** | target-domain predictions of a frozen veracity classifier on the benchmark (D-B) | one prediction (one benchmark article, deduplicated) | Phase 6 Experiment 1 (and the Experiment 2 risk-score validation) |

   v1.1's "850–950 double-annotated units" belongs to S-B only.
2. **S-C:** stratified by **event** (explicit strata), implicitly by **time** (systematic sampling over the
   publication-time order), with **outlet caps** instead of outlet strata. The sampling unit is the **syndication
   group**, from which one input group is drawn at random. Every draw records its inclusion probability.
3. **S-B:** stratified case–control sampling within the confident set (CE vs CC × predicted class), plus a
   non-confident reference stratum and an in-distribution stratum, with design weights (as in v1.1 R1).
   - **Change 1:** the confidence threshold is fixed on **target-dev** predictions, not on the test set.
   - **Change 2:** the sample size comes from a **simulation using pilot and benchmark inputs**, not from the 850–950
     placeholder.
4. **Critical feasibility risk.** The v1.1 primary shift condition (C1, outlet-held-out *within* PolitiFact) may
   produce **too few confident errors** to support the planned CE allocation (see §5.3). This must be checked in the
   benchmark audit before the primary condition is frozen.
5. **P2 (the interaction):** likely underpowered at feasible n. Report it as **confirmatory only if the simulation
   shows adequate power**; otherwise pre-register it as secondary.

---

## 1. Populations and units
| Concept | Definition | Role |
|---|---|---|
| Target population (S-C) | English-language online news articles whose main subject is a register event, published in the event window | inference target, **restricted to what the discovery sources index** (a non-probability frame relative to "all news") |
| Sampling population (S-C) | FRAME_ELIGIBLE units (QC §18) built from the logged discovery union | what can actually be sampled |
| Event | a register entry | stratum; cluster for generalisation |
| Article | a canonical URL | registry entity |
| Input group | identical headline + body | annotation unit for S_head and D |
| Content cluster | identical body | annotation unit for S_body, F, RS |
| Syndication group | near-identical bodies (reviewed) | **independence unit**; sampling unit (S-C) |
| Outlet | publisher | cluster; cap; split key |
| Prediction | classifier output on one benchmark item | unit of S-B |
| Annotation | one annotator's scores on one unit | measurement |

**Unit of analysis:**
- Phase 2: the unit, via its α.
- Phase 3: units with design weights, clustered by event and outlet.
- Phase 6 E1: predictions with design weights, clustered by outlet.

## 2. Sampling frame (S-C)
Built exactly as in the QC protocol (§16–18): the discovery union, then text, eligibility and deduplication. Frame
rules:

| Issue | Rule | Tag |
|---|---|---|
| Event coverage | each pre-registered event has its own frame; events with fewer than m_min eligible syndication groups are reported, not dropped silently | [A]; m_min [D] |
| Event-day coverage | publication-time recorded; sampling is systematic over time order inside each event, so all days are represented in proportion | [A] |
| Outlet coverage | cap: at most k units per outlet per event [B]; the cap is applied in the draw, and inclusion probabilities adjusted | [B] |
| Language | English originals plus publisher translations (QC LG-1/LG-3) | [A] |
| Article types | the QC main-frame types; type recorded for post-stratified reporting, not as a stratum | [A] |
| Missing, paywalled, failed | not in the frame; counted in the funnel; the teaser stratum is reported separately | [A] |
| Syndication / duplicates | the frame unit is the syndication group; within it, one input group drawn at random (seeded) | [A] |
| Multi-event | assigned to its primary event (QC §14) | [A] |

## 3. Stratification assessment
| Variable | S-C | S-B | Decision and reason |
|---|---|---|---|
| Event | **explicit stratum** | covariate | needed for event-level estimates and event-held-out tests [A] |
| Event-day / time | implicit (systematic) | covariate | avoids tiny cells while spreading the sample over time [A] |
| Outlet | **cap**, not stratum | cap + covariate | hundreds of outlets would create unstable cells; caps limit dominance [A] |
| Topic | event already defines topic | covariate (topic model or keyword category) | no extra stratum [A] |
| Article type | post-stratification only | covariate | prevalence unknown; avoids small cells [B] |
| Predicted class | — | **explicit stratum** | needed for the class balance in P2 [A] |
| Correct vs incorrect | — | **explicit stratum** (case–control) | the core contrast (v1.1 R1) [A] |
| Confidence band | — | confident vs reference stratum | the beyond-entropy contrast [A] |
| Outlet type (mainstream vs other) | optional secondary stratum if the pilot shows concentration | covariate | [D] |

**Cell-size rule:** strata with expected n < n_cell_min **[D]** are merged by a pre-specified order (adjacent
categories, never post hoc).

## 4. Confident-prediction sample (S-B)
- **Confidence measure:** predictive entropy of the frozen classifier, H(p) = −Σ p log p.
  - With 2 classes, entropy is a monotone function of max-probability, so the two are equivalent for ranking.
  - Stated for transparency; no alternative measures are chosen post hoc [A].
- **Threshold:** the confident set is L = {entropy ≤ t_q}, where t_q is the q-quantile of entropy on **target-dev**
  (unlabelled use only), fixed and then applied unchanged to target-test [A].
  - Using test-set quantiles is not label leakage, but it ties the definition to the evaluated data.
  - Dev-fixed thresholds also match the way Experiment 2's retention levels are set.
- **Critique of q = 0.40 (primary), 0.20 and 0.60 (sensitivity):**
  - **For:** 0.40 gives a reasonable trade-off. It is restrictive enough that entropy is "uninformative inside L"
    (most items are confidently predicted), and large enough to contain errors. It also matches a mid retention level
    of Experiment 2.
  - **Against:**
    - The number of confident errors falls quickly as q falls, so 0.20 may contain very few errors.
    - The quantile choice is arbitrary unless linked to practice. Entropy-filtering methods such as EATA use an
      absolute threshold relative to ln C, not a quantile.
  - **Recommendation:**
    - Keep q = 0.40 as primary [B], but **freeze it only after the benchmark audit** shows enough expected CE at
      0.40 [C/D].
    - Report 0.20 and 0.60 as sensitivity analyses.
    - Add an **absolute-threshold sensitivity**: entropy ≤ 0.4·ln 2, an EATA-style margin, cited as practice, not as
      a validated value.
- **CE sampling:** all CE in L up to n_CE,max per predicted class. If CE are scarce, the census is taken [A].
- **CC sampling:** simple random sampling within each predicted-class stratum, at the CC:CE ratio r. Primary 1:1 [B];
  **1:2 is preferable if CE are scarce**, because more controls improve precision when cases are limited [A,
  case–control logic].
- **Retained per item:** stratum, stratum frame size N_h, sampled n_h, π = n_h/N_h, seed.
- **Correction:**
  - design weights w = 1/π for population (L-level) estimates of prevalence, calibration and PPV;
  - AUC and Δlog-loss reported **both** unweighted (balanced contrast) and weighted (v1.1 R1).

## 5. Sample size: critical evaluation

### 5.1 What can be calculated now vs later
| Requirement | Calculable now? | Basis |
|---|---|---|
| Phase 2 reliability n (S-C) | **no**; protocol §6 requires calibration prevalences and α with CI | protocol §6 [D] |
| Phase 3 comparisons | **no**; needs the event count, ICC by event and outlet, and effect sizes from the pilot | [D] |
| Phase 4/5 proxy training and validation | partially; learning-curve checks after the pilot | [D] |
| Phase 6 E1 | **no**; needs benchmark size, classifier accuracy, CE prevalence in L, outlet clustering, effect size | simulation [C/D] |

### 5.2 Assessment of 850–950
- The figure is **a placeholder, not a justified n**. It assumed 120–150 CE per predicted class, which presumes enough
  confident errors exist. That depends on benchmark size, accuracy under shift, and q.
- Double annotation of all items is costly. It **reduces measurement error**, which attenuates effects and is valuable
  for P1. A cheaper alternative is single annotation plus 30 % double coding, at the cost of a reliability-limited
  correlation ceiling. Recommendation: **double annotation for the primary S/D measures** (keep v1.1); RS dimensions
  single plus 30 % double [B].
- **Verdict: revise.** Replace the fixed number with a simulation-derived n bounded by CE availability. The total may
  rise or fall.

### 5.3 CE availability: a feasibility check that must be done first
**[illustrative]** arithmetic with hypothetical inputs.
- **Inputs:**
  - suppose about 700 usable PolitiFact articles (FakeNewsNet's PolitiFact part is reported at around 700 available
    articles in the earlier version; secondary source, unverified);
  - an outlet-held-out test fold of about 30 %, so about 210 items;
  - q = 0.40, so about 84 confident predictions;
  - if 15 % of them are errors (unknown; hypothetical), about **13 CE**.
- **Consequence:** far below 120–150 per class. C1 within PolitiFact alone cannot support E1 at that scale.
- **Options:**
  1. C1 within **GossipCop**, which is larger, but with label-heuristic caveats;
  2. several outlet-held-out folds pooled (each prediction out-of-fold), which multiplies the test predictions;
  3. cross-domain C3 as primary;
  4. a larger benchmark.
- **Decision [C/D]:** fixed after the benchmark audit (V2-P1-T4) gives real counts.

### 5.4 Other requirements
- **Event clustering (S-C):** event-level generalisation needs many events. Simulation studies of multilevel models
  report biased level-2 variance estimates with few groups (Maas & Hox, 2005, *Methodology*, small-group-count
  results; to verify).
  - ≥ 20 events (v1.0) is a minimum for descriptive event effects.
  - Event-level inference needs more, so **target ≥ 30 events if acquisition allows** [B].
- **Outlet clustering:** the design effect is DEFF ≈ 1 + (m̄ − 1)·ICC, where m̄ is the units per outlet. Caps keep m̄
  small. The ICC comes from the pilot [D].
- **Interaction (P2):** an interaction of half the size of the main effect needs roughly 16 times the sample to
  estimate with the same precision. This is a widely cited heuristic (Gelman, 2018, blog "You need 16 times the sample
  size to estimate an interaction…"; to verify before citing). **P2 is likely underpowered.** Its confirmatory status
  depends on the simulation [D/E].
- **Leave-event-out and leave-outlet-out evaluation:** each held-out fold needs enough positives (CE) for a stable AUC.
  Folds with < n_pos_min **[D]** are pooled, never dropped silently.

### 5.5 Illustrative precision (not power)
**[illustrative]** For a single AUC of 0.60 with 300 CE and 300 CC (independent observations), the Hanley–McNeil
standard error is about 0.023, i.e. a 95 % CI of about ±0.045.
- **This is arithmetic, not a power result.**
- A nested-model ΔAUC has a different (usually smaller) SE.
- Clustering inflates the SE.
- It shows why hundreds, not dozens, of CE are needed.

## 6. Power-analysis framework (simulation; no results claimed)
- **Primary effect:** the out-of-sample **Δ log-loss** (base vs base + S/D block), with ΔAUC as secondary (v1.1 R1).
- **Smallest effect of interest (SESOI) [E]:** set from a cost argument. For example: the ΔAUC at which proxy-informed
  selection could change Experiment 2 retention decisions, or a Δ log-loss equivalent. To be fixed in the
  pre-registration, with written reasoning; never from data.
- **Targets:** power ≥ 0.80 [A, convention]; α = 0.05 two-sided per confirmatory family, Holm within the family [A].
- **Simulation procedure:**
  1. Generate a benchmark-like population with the observed N_target, the classifier's entropy distribution (from the
     frozen model on target-dev), the CE rate in L, and outlet sizes.
  2. Generate S/D measures with a prevalence like the calibration data, an outlet random effect (ICC from the pilot),
     a length correlation, and an effect on CE log-odds equal to the SESOI.
  3. Add annotation noise matching the reliability-round α (or the calibration α as a pessimistic case).
  4. Apply the S-B sampling design (strata, r, caps), then the analysis: outlet-grouped cross-validation, Δ log-loss,
     outlet-cluster bootstrap CI.
  5. Power = the share of simulations whose CI excludes 0 and exceeds the SESOI.
  6. Vary n_CE, r, q and the ICC.
- **Inputs required:**
  - from the benchmark audit: N_target, outlet counts;
  - from the frozen classifier on dev: accuracy, entropy distribution, CE rate per q;
  - from the reliability round (or the calibration α, pessimistically): reliability;
  - from the pilot: S/D prevalence, length correlation, outlet ICC;
  - the SESOI.
- **Missing data:** units with blank constructs (insufficient evidence) are excluded per construct. Simulate a 5–15 %
  blank rate [B] as a sensitivity.
- **Sensitivity:** worst-case reliability, a larger ICC, a lower CE rate.

## 7. Sampling-bias audit
| Source of bias | Mechanism | Diagnostic | Remedy |
|---|---|---|---|
| Retrieval API selection | the index covers some outlets better | outlet distribution vs Media Cloud; discovery-source overlap | multi-source union; source flags; sensitivity by source |
| Volume caps | non-random truncation (the V1 problem) | cap-hit flags per slice | slicing until no cap; never sample from capped responses |
| Event selection | events chosen for salience bias the outlet and topic mix | category balance table | pre-registered event criteria; category strata |
| Outlet selection | a few outlets dominate | top-k share, effective number of outlets | caps; outlet random effects |
| Language restriction | English-only excludes regions | language funnel | explicit population definition (English) |
| Text usability / paywalls | paywalled outlets (often large legacy outlets) under-represented | the teaser stratum by outlet | report; sensitivity with recovered texts |
| Syndication | wire copy inflates n | cluster-size distribution | group as the unit |
| Confident-prediction sampling | conditioning on the classifier's behaviour | compare L with the reference set on covariates | the reference stratum; weights |
| Oversampling errors | inflated prevalence in the sample | — | weights for prevalence, calibration and PPV; AUC reported both ways |
| Benchmark selection | label scheme and outlet ecosystem (PolitiFact vs GossipCop) | shift diagnostics (v1.1 R3) | multiple conditions; label-scheme sensitivity |

## 8. Two-event pilot protocol (after the audit; events not chosen here)
- **Event selection criteria** (fixed now; choice after the audit) [A for the criteria, C for the choice]:
  1. Two different categories.
  2. One **high-volume** event (expected to exceed one-request caps) and one **moderate-volume** event.
  3. English-dominant coverage.
  4. Within the GDELT DOC date coverage and the Media Cloud collections.
  5. Preferably one **V1 event** (for a direct comparison with the capped V1 retrieval) and one **new** event.
  6. Not intended as V2 test events: pilot units are excluded from reliability and test sets, as in V1 practice.
- **Targets:**
  - full discovery for both events;
  - the QC gold set of about 200 records [B] (QC §22);
  - near-duplicate candidate pairs, up to about 150 [B];
  - an annotation pilot of **20 units** for the Part C (RS) timing and clarity check (v1.0 P2.3);
  - no reliability claims.
- **Sampling:** the S-C procedure in miniature (syndication-group units, systematic over time, outlet caps), recording
  π.
- **Evaluation criteria:**
  - slice-cap hits = 0;
  - text success rate (target [D]);
  - QC agreement α per decision type;
  - the pre-screen's sensitivity;
  - the near-duplicate threshold chosen on gold pairs;
  - outlet concentration and ICC estimates;
  - annotation minutes per unit (Part A + C).
- **May change after the pilot:**
  - QC thresholds;
  - slicing granularity;
  - outlet cap k;
  - n_cell_min;
  - Part C wording;
  - time estimates.
- **Must be frozen before the full study:**
  - the event register;
  - discovery queries and slicing;
  - QC rules and thresholds;
  - near-duplicate τ;
  - frame construction;
  - sampling seeds and allocations;
  - the split scheme.

## 9. Inclusion probabilities and weighting
- **Recorded per draw** (architecture `sample_draws`): stratum, N_h, n_h, π, seed, draw order, stopping rule (for
  sequential screening, QC §18).
- **When weights are required:**
  - any estimate meant to describe the frame population (prevalences, means by event, CE prevalence in L, PPV,
    calibration);
  - not required for within-sample contrasts declared as such (e.g. the balanced CE vs CC AUC).
- **Oversampled strata:** Horvitz–Thompson weights. Variance by the stratified cluster bootstrap (resample outlets
  within strata).
- **Population claims are limited to the frame population:** indexed English online news in the windows, and the
  benchmark target domain. The frame is not a probability sample of all news, and this is stated in every report.
- **Non-probability reporting:** describe the frame construction; report the funnel; avoid language such as
  "news in general".

## 10. Train/dev/test design (review of the leakage controls)
| Control | Requirement | Status |
|---|---|---|
| Syndication separation | no syndication group spans splits | architecture §H; keep [A] |
| Event-held-out | test events disjoint; **V1 events never in V2 test sets** (V1 models and researcher exposure) | **new requirement** [A] |
| Outlet-held-out | S-C proxies: outlet-disjoint test; S-B C1: outlet-disjoint folds | [A] |
| Temporal | C2, if dates allow; also a check that S-C test events are later than training events | [B] |
| Cross-domain | C3 (benchmark) | [A] |
| Benchmark overlap | URL and content-hash check S-C vs S-B, and within the benchmark (fake-news datasets contain near-duplicates) | [A]; also deduplicate within the benchmark |
| Same factual story | handled by the event-held-out design (S-C); by syndication grouping (S-B) | [A] |
| Article- vs event-level split | IID (C0) splits are syndication-grouped random splits, used only as a no-shift reference | [A] |
| Test lock | the test-split file is hashed at freeze; evaluation code checks the hash; one confirmatory evaluation | [E] |

## 11. Recommended sampling plan

**Primary (S-C):** event-stratified; syndication-group units; systematic over publication time; outlet cap k;
one input group per group (random); π recorded. **Allocation:** proportional to the frame size per event, with a
minimum per event m_min [B/D].

Disjoint draws for:
- training (20 units, as in protocol practice);
- calibration (2 × 20);
- reliability (n from the protocol §6 calculation);
- an enrichment set for rare categories (screened by humans; AI labels never used in V2);
- proxy training, dev and test (event- and outlet-disjoint).

**Primary (S-B):** the confident set at the dev-fixed q = 0.40; strata CE / CC × predicted class; CE census up to the
cap; CC at r = 1:1 (or 1:2 if CE are scarce); a reference stratum (non-confident); an in-distribution stratum (P3);
one item per benchmark duplicate cluster.

**Secondary / sensitivity designs:**
- q = 0.20 and 0.60;
- the absolute entropy threshold;
- r = 1:2;
- no outlet cap;
- excluding multi-event units;
- excluding the GossipCop E! Online items.

**Inclusion and exclusion:** as in the QC protocol §16–18, and for S-B the benchmark label audit.

**Weighting:** Horvitz–Thompson; a stratified cluster bootstrap.

**Pilot:** §8.

**Sample-size reassessment rules:**
- n is re-estimated once, after the pilot and benchmark audit, by the simulation in §6;
- after that, n is frozen;
- there is no interim look at outcome results;
- any later change is a documented deviation, and makes the affected tests exploratory.

### Decision matrix
| Decision | Category |
|---|---|
| two sampling systems (S-C, S-B); syndication group as the independence unit; event strata; outlet caps; weights recorded; the dev-fixed entropy threshold; V1 events excluded from V2 test sets | **A — justified now** |
| q = 0.40 primary; r = 1:1; double annotation of primary S/D in S-B; ≥ 30 events target; pilot sizes (200 / 150 / 20) | **B — provisional** |
| slicing granularity; GDELT vs GKG; event register final; pilot event choice; outlet population | **C — needs the GDELT audit** |
| m_min, k, n_cell_min; ICC; QC thresholds; near-duplicate τ; annotation times; reliability n (§6); simulation inputs | **D — needs pilot data** |
| SESOI; q; r; n_CE; the primary shift condition; P2's confirmatory status; split scheme; test-lock hashes | **E — freeze before confirmatory work** |

## 12. Adversarial review
| Attack | How it could fake a signal | Defence |
|---|---|---|
| Outlet or event leakage | confident errors concentrate in a few outlets with a distinctive style, so "presentation predicts error" really means "outlet predicts error" | outlet fixed effects (P4), outlet-grouped cross-validation, outlet caps, a leave-one-outlet-out robustness check |
| Topic leakage | errors cluster by topic; S/D vary by topic | topic covariate; within-topic estimates |
| Length | short texts are more error-prone and score differently on S/D | length in the base model; length-matched sensitivity |
| Label noise (GossipCop heuristic) | some "errors" are wrong labels, and they correlate with gossip style | label-scheme sensitivity; E! Online exclusion; C1 within PolitiFact where feasible |
| Annotators inferring veracity | annotators judging credibility rate suspicious items as more sensational | blinding; instructions; a check that annotator S is not associated with the true label within CC |
| Case–control inflation | balanced sampling makes PPV and calibration look better | weighted estimates for prevalence-dependent metrics; AUC reported both ways |
| Threshold or design forking | choosing q, r or features after seeing outcomes | freeze all of them [E] before unblinding |
| Classifier artefact | a style-sensitive classifier makes style-linked errors by construction | ≥ 2 classifier families (linear + transformer); report each |
| Unrepresentative test | outlet-held-out folds dominated by one large outlet | outlet caps in folds; pooling rules; fold-level reporting |
| Benchmark duplicates | the same story in train and test | within-benchmark deduplication |
| Phase 6 invalidation | the annotation sample drawn before freezing the classifier | the sample is drawn only after the classifier and threshold are frozen (hash check) |

## Conflicts with existing documents (originals unchanged)
1. **v1.1 R1 and R6: 850–950 double-annotated items.**
   - *Conflict:* presented as a planned size.
   - *Why it matters:* it may be infeasible (CE scarcity) or mis-sized.
   - *Resolution:* replace it with the simulation-derived n in a v1.2 revision (not done here).
2. **v1.1 R3: C1 primary = outlet-held-out within domain.**
   - *Conflict:* within PolitiFact it may yield too few CE (§5.3).
   - *Why it matters:* P1 could be untestable in the primary condition.
   - *Resolution:* decide the primary condition after the benchmark audit. Options: C1 within GossipCop, pooled
     out-of-fold predictions, or C3 primary.
3. **v1.1 R1: threshold computed on target predictions.**
   - *Conflict:* the threshold isn't specified as dev-fixed.
   - *Resolution:* fix it on target-dev (§4).
4. **v1.0 C1: "≥ 20 events".** Adequate for description; weak for event-level inference. Recommend ≥ 30 if acquisition
   allows.
5. **QC §18 two-stage screening.** Compatible, provided screening order and stopping are recorded (§9).
6. **Event-held-out tests:** no existing document says V1 events must be excluded from V2 test sets. This is a new
   requirement that should be added in v1.2.

## Freeze checklist (before confirmatory work)
- [ ] event register + discovery queries and slicing (hash)
- [ ] QC rules and thresholds; near-duplicate τ
- [ ] frame construction code + frame manifest
- [ ] S-C allocations, seeds and draws (calibration, reliability, enrichment, train, dev, test)
- [ ] split scheme (event- and outlet-disjoint; V1 events excluded from test)
- [ ] classifier(s) frozen (weights hash) + q threshold from target-dev
- [ ] S-B strata, r, caps, n (from the simulation) + draw seeds
- [ ] SESOI, primary metric, confirmatory families, multiplicity rule
- [ ] P2 status (confirmatory or secondary)
- [ ] test-lock hashes; evaluation script hash

## Limitations
- The design describes a **frame population** defined by the discovery sources, not all news.
- Benchmark conclusions are limited to the chosen benchmarks and shift conditions.
- Every sample size and power figure is pending pilot and benchmark inputs. None is claimed here.
- The heuristics (Maas & Hox; the interaction rule) are cited as guidance and must be verified before citation in the
  thesis.
