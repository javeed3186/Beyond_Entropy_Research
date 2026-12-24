> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Version 1.1 (preserved immutable copy). Targeted revisions of v1.0 (R1–R6 + decision log). v1.0 + v1.1 together form the planning framework approved by the researcher on 2026-11-24.
> Preserved copy made 2026-11-24 from the planning workspace file `INTEGRATED_SIX_PHASE_COMPLETION_PLAN_v1.1_REVISIONS_2026-11-24.md` (source SHA-256 `f1e6edc5ca1810cae5b8d862235d97e87ba947fc5aba0888d876c0a0cef42349`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Integrated Six-Phase Plan — v1.1 targeted revisions (planning only, 2026-11-24)

This revises `INTEGRATED_SIX_PHASE_COMPLETION_PLAN_2026-11-24.md` (v1.0). All six phases are retained.
- Only the sections named below change; everything else in v1.0 stands.
- **[U]** marks values that must be fixed in the pre-registration (S1) before any relevant data are seen.

---

## R1. Phase 6 Experiment 1 — comparison design (replaces v1.0 §E "Experiment E1")

**Estimand.** Within the **confident set** L, do human-measured presentation (S_head, S_body, D, F) and substantiation
(RS-R1…R4) measures differ between **confident errors (CE)** and **confident correct predictions (CC)**, beyond entropy,
predicted class, topic, source and length?
- L = target-domain predictions with entropy ≤ the q-quantile; primary q = 0.40 [U]; sensitivity at 0.20 and 0.60.
- The "beyond entropy" contrast is tested with a **reference set** of non-confident predictions (entropy > q): does the
  measure–error association hold *within* L, where entropy is uninformative by construction?

**Sampling (drawn only after the classifier and the thresholds are frozen; all strata and inclusion probabilities
recorded).**
- **Strata:** {CE, CC} × {predicted fake, predicted real} within L, plus a reference stratum {non-confident errors,
  non-confident correct}.
- **CE:** all CE items, up to a cap n_CE per predicted-class stratum. If CE are scarce, all are taken.
- **CC:** a random sample within each predicted-class stratum, at a fixed **CC:CE ratio of 1:1, primary [U]**, for
  balance.
- **Further sampling rules:**
  - Sampling is also balanced across outlets: at most k items per outlet per stratum [U], which limits outlet
    dominance.
  - One item per content cluster, so syndicated duplicates are excluded.
  - An in-distribution sample (source-domain test, same strata) for P3.
- **Indicative sizes** (to be replaced by a power simulation using calibration prevalences and the smallest effect of
  interest):
  - CE and CC about 120–150 each per predicted class (about 500–600 items);
  - reference strata about 150;
  - in-distribution about 200.
  - **Total about 850–950 items**, double-annotated. This raises the v1.0 annotation estimate (see R6).

**Blinding.** Annotators see headline and body only. They do not see veracity, the prediction, entropy, the stratum
or proxies. Strata are interleaved in random order.

**Analysis (confirmatory = P1, P2, P4 for the S/D block; RS dimensions are a separate confirmatory family; everything
else exploratory).**
1. **Descriptive contrast (per measure):** design-weighted mean or ordinal difference, CE vs CC, within predicted
   class. Effect sizes: Cliff's δ and the weighted standardised difference.
2. **Discrimination:** design-weighted AUC of each measure for CE vs CC, plus an outlet-cluster stratified bootstrap
   95 % CI (resampling within sampling strata).
3. **Incremental value (P1):** a logistic error model on L.
   - Base: entropy, predicted class, topic, outlet group, length.
   - Augmented: base + the S/D block.
   - Out-of-sample by outlet-grouped cross-validation.
   - Metrics: Δ log-loss (primary) and ΔAUC.
   - **Two estimates are reported:** (a) the balanced-sample estimate (the case–control contrast) and (b) a
     population-weighted estimate (inverse inclusion probabilities, reweighted to the true CE:CC ratio in L). AUC is
     prevalence-invariant; calibration and log-loss are reported on the weighted estimate.
   - P1 is supported if the CI of Δ log-loss excludes 0 **and** exceeds the smallest effect of interest [U].
4. **P2:** S × predicted-class interaction, as a pre-specified direction (sensational-predicted-real and
   restrained-predicted-fake errors).
5. **P3:** the same contrast on the in-distribution sample; P3 is supported if the target effect exceeds the source
   effect (difference CI).
6. **P4:** P1 re-estimated with outlet fixed effects and topic controls.
7. **Beyond-entropy check:** measure × confidence-band interaction (L vs the reference set).

**Bias controls:**
- **Selection:** the sample is frozen post-classifier and inclusion probabilities are kept.
- **Measurement error:** inter-annotator α is reported; a reliability-corrected sensitivity analysis is run
  (disattenuation or SIMEX), labelled sensitivity.
- **Class imbalance:** handled by stratification plus reweighting, never by discarding data after the fact.
- **Multiplicity:** Holm within each confirmatory family (S/D block; RS dimensions).
- **Clustering:** outlet-cluster bootstrap.

---

## R2. Phase 5 construct validity (replaces v1.0 §D "RS-C dimensions" and its validation)

**Terminology.**
- RS is redefined as the **Reasoning-and-Substantiation profile**: observable journalistic **substantiation practices**
  in the outlet's voice.
- It is explicitly **not** reasoning quality, argument validity, correctness or credibility.
- The acronym "RS" is retained for continuity; reports use the full name.

**Dimensions (kept separate; no composite by default).**

| Dim | Definition (draft) | Annotation unit | Scale | Evidence |
|---|---|---|---|---|
| R1 Attribution | the article's central claim and its key supporting claims are attributed to identifiable sources | article body; the central claim identified first (shared step with D) | 0 none / 1 partial / 2 all key claims attributed | attribution spans |
| R2 Evidential support | evidence for the central claim is presented (data, documents, direct observation, expert statement), beyond assertion | article body | 0 / 1 / 2 | evidence spans |
| R3 Epistemic qualification | uncertainty that the body itself indicates is signalled (hedges, conditions, limits) | article body | 0 absent where needed / 1 present / NA when no uncertainty is indicated | hedge spans |
| R4 Explanatory structure | claims are linked by stated reasons or causal explanation | article body | 0 / 1 / 2 | reason spans |

**Validation plan (all pre-registered):**
1. **Content validity:**
   - 2 independent domain experts (journalism or communication researchers) rate the relevance and clarity of each
     item;
   - an item-level content-validity index;
   - items below the pre-set level [U] are revised before calibration.
2. **Reliability:** per dimension, by the same rules as R4 below.
3. **Structural:**
   - inter-dimension correlations;
   - a one-factor model only if n allows (rule: ≥ 10 items per parameter [U]);
   - **a composite is allowed only if** both hold: (a) a stated theoretical rationale, pre-registered; (b) unidimensional
     evidence (loadings ≥ 0.5 and ω ≥ 0.70 [U]).
   - Otherwise RS stays a profile.
4. **Convergent:**
   - R1 vs an attribution detector trained on PARC 3.0;
   - R2 vs claim and evidence detection (NewsClaims-style);
   - R4 vs connective and argument-unit transfer (Webis-Editorials-16).

   These are external, sentence-level criteria.
5. **Discriminant:** below-threshold correlations with S, F and length (multitrait–multimethod; margin [U]).
6. **No veracity criterion.** Veracity is the Phase 6 outcome, so using it to validate RS would be circular.

**Proxy models.** Per dimension: sentence-level detectors (external pre-training), aggregated to article level and
fine-tuned on D-C human labels. Validated on event- and outlet-disjoint held-out labels. A dimension that fails is
reported and excluded from confirmatory Phase 6 use.

---

## R3. Distribution shift (refines v1.0 §C1 D-B and §E conditions)

**Problem.** PolitiFact → GossipCop confounds three shifts at once:
- **topic** (politics → entertainment);
- **source ecosystem** (outlets);
- **labelling** (fact-checker verdicts vs GossipCop rating < 5; E! Online treated as "real").

**Refined design (feasible; 4 conditions on the same pipeline):**

| Condition | Train → test | Purpose | Role |
|---|---|---|---|
| C0 Within-domain IID | PolitiFact random split; GossipCop random split | no-shift baseline | reference |
| C1 Source-held-out | within PolitiFact (and within GossipCop): outlet-disjoint train/test | source-ecosystem shift only (label scheme constant) | **primary confirmatory shift** |
| C2 Temporal (if dates support it) | earlier → later within domain | temporal shift | secondary |
| C3 Cross-domain | PolitiFact → GossipCop (and the reverse) | topic + source + label shift | secondary |
| C4 External | BuzzFeed-Webis 2016 (journalist labels; mainstream vs hyperpartisan publishers) | independent benchmark | secondary replication |

**Label handling:**
- GossipCop E! Online "real" items are analysed with a flag, and a sensitivity analysis excludes them.
- Label schemes are never pooled.

**Shift diagnostics (descriptive, per condition):**
- label prior shift;
- domain-classifier AUC (separability of train vs test);
- topic-distribution divergence (Jensen–Shannon over fixed topic-model or keyword categories);
- length shift;
- calibration (ECE) and accuracy drop vs C0;
- distribution shift of the S/D/RS proxies.

These let P3 be interpreted by shift type, not as "the shift".

**Overlap:** URL and content-hash de-duplication across all benchmark splits and against D-C.

**Feasibility:** one pipeline, the same models, multiple split definitions. Annotation (R1 sampling) is done for C1
(primary) plus the in-distribution sample. C3 and C4 receive proxy-only analyses unless the budget allows a small
annotated sample [U].

---

## R4. Reliability thresholds, scale-collapse rules, confirmatory vs exploratory (adds to Phase 2 and S1)

**Thresholds (fixed before the reliability round).**

| Use | Rule |
|---|---|
| Construct enters a **confirmatory** test (S_head, S_body, D; RS dimensions in their family) | α ≥ 0.800 **and** 95 % CI lower bound ≥ 0.667 (rule A2, already in the protocol) |
| Descriptive or exploratory use only | α ≥ 0.667 |
| Below 0.667 | reported as unreliable; excluded from all hypothesis tests |

**Scale-collapse rules.** Collapses may be adopted only:
- **after a calibration round and before the codebook freeze;**
- with a **written theoretical rationale** tied to the construct definition;
- from a pre-registered list.

| Construct | Permissible collapse | Theoretical rationale |
|---|---|---|
| D 0–2 → binary (aligned vs not aligned) | **permitted** | presence of headline–body incongruity is the established construct (incongruity detection is binary in the literature, e.g. Yoon et al. 2019); severity is secondary |
| S_body 0–4 → 0–2 (none / some / pervasive) | **permitted** | the anchors 1–2 (isolated / recurring) vs 3–4 (frequent / dominant) differ in pervasiveness, not kind |
| S_head 0–2 | no collapse | already minimal |
| F1–F4 | none (binary) | — |
| F5 0–2 → binary | permitted | one-sidedness presence vs degree |
| RS dimensions 0–2 → binary | permitted only for R1, R2 and R4 (presence vs absence of the practice) | — |

**Prohibited:**
- collapsing after the reliability round;
- choosing among collapses by α;
- dropping categories to raise α.

If a construct fails the frozen-scale reliability round, it is excluded from confirmatory tests. It may be analysed
exploratorily, with that label.

**Registry.**
- **Confirmatory tests:** P1, P2, P4 (S/D block), P3, the RS family, and E2-P5 as defined in R5.
- **Exploratory:** everything else (H-AR, H-E, H-CM, secondary shift conditions, proxy-only analyses).
- **Deviations log:** each deviation gets date, reason, affected tests and approver, and goes in the ledger. Deviations
  turn the affected tests into exploratory tests.

---

## R5. Experiment 2 — interventional design (replaces v1.0 §E "Experiment E2")

**Question.** Does removing high-risk items from entropy-selected samples, using a frozen proxy-based error-risk score,
improve test-time adaptation outcomes under shift, compared with entropy-only selection at the same retention?

**Distinct from E1:**
- E1 measures *association* of human-measured features with errors, on an annotated sample.
- E2 measures the *outcome of an automated selection policy* on the full unlabelled target stream, with no human
  labels at test time.

| Element | Specification |
|---|---|
| Setting | condition C1 (primary) and C3 (secondary); a source-trained classifier; unlabelled target stream; online single pass, fixed batch size [U], fixed order seeds |
| Adaptation method | Tent-style entropy minimisation on normalisation (LayerNorm affine) parameters over selected samples; learning rate and steps fixed in advance on **source-dev only** [U] |
| Baseline B0 | entropy selection: adapt on samples with entropy ≤ τ_r, set so the retention r of the stream is selected |
| Intervention I | the same τ_r, then exclude the items with the highest risk score until the retained share equals r (**matched retention**); risk score = ABS+RS-proxy model trained on source data, weights and threshold frozen after target-dev validation |
| Controls | B1 random exclusion (the same number removed at random from the B0 set; isolates "fewer samples"); B2 no adaptation (source model); B3 oracle exclusion of true errors (upper bound; interpretation only) |
| Retention levels | r ∈ {0.2, 0.4, 0.6}; **primary r = 0.4** [U] |
| Primary outcome | target-test **macro-F1** after adaptation (labels used for evaluation only) |
| Secondary | accuracy; ECE; precision of the selected set (share correct among adapted items); AUROC of the final model |
| Comparison | I vs B0 at the primary r: paired difference over S seeds [U, ≥ 5] and a bootstrap over target-test items |
| Success criterion | ΔmacroF1(I − B0) > 0 with 95 % CI lower bound > 0, **and** ≥ the smallest effect of interest [U], **and** I > B1 (CI excludes 0) |
| Data separation | target-dev (validation of the risk score and threshold) and target-test (outcome) are disjoint, outlet-disjoint and fixed before E2 |
| **Prerequisites (all required for a confirmatory E2)** | (1) E1 P1 supported; (2) the proxies used meet the Phase 4/5 validation criteria; (3) risk score on target-dev has AUROC CI lower bound > 0.5 and acceptable calibration [U] |
| If any prerequisite fails | E2 is **not run as confirmatory**. It may be run once as clearly labelled exploratory, or not at all (decided in pre-registration [U]). It is never presented as a test of P5 |
| Stopping rules | a fixed seed count; no added seeds or retention levels after results; no hyperparameter changes using target-test; a run fails if the adaptation diverges (loss NaN or accuracy < B2 − x [U]); failures are reported |
| Weight sensitivity | perturb the frozen risk-score weights (± pre-set ranges); report the Δ outcome range (exploratory) |
| Ablation | risk score from S-only, D-only, RS-only (exploratory) |

---

## R6. Consequential adjustments to other sections (kept minimal)
- **§G annotation hours:** the E1 sample grows to about 850–950 double-annotated items. The D-B component rises from
  about 50–80 to **about 90–120 h per annotator** (2 annotators; third on disagreement), plus the expert content review
  (R2: about 4–6 h per expert). **Total ≈ 550–800 annotator-hours** (was 450–650).
- **§J roadmap additions:**
  - **P5.0** expert content-validity review of Part C (before P2.4);
  - **P6.2a** shift-condition splits C0–C4 and diagnostics (with P6.2);
  - **S1** now includes the R4 thresholds and collapse list, the R1 sampling parameters, the R5 parameters, and every
    [U] value.
- **§K timeline:** +2–4 weeks for the larger E1 annotation; **≈ 7–9 months**.
- **§M completion criteria:**
  - Phase 6 is complete when E1 (all confirmatory tests) has been run as pre-registered, and E2 has been run as
    confirmatory **or** formally recorded as "prerequisites not met", with any exploratory run labelled.
  - Phase 5 is complete when each dimension has its reliability and validity reported and the composite decision has
    been made by the R2 rule.

---

## Decision log (v1.0 → v1.1)
| # | Change | Why |
|---|---|---|
| 1 | E1 contrasts confident errors with confident correct predictions (plus a non-confident reference set), using stratified case–control sampling, design weights, outlet-cluster bootstrap and balanced plus reweighted estimates | errors alone cannot show discrimination; balance gives power for the rare error class; weights recover population quantities; the reference set tests "beyond entropy" directly |
| 2 | RS renamed "Reasoning-and-Substantiation profile"; four separate dimensions with defined units and scales; expert content validity; structural, convergent and discriminant validation; composite only under a theory + unidimensionality rule; veracity excluded as a validation criterion | the dimensions measure substantiation practice, not reasoning quality; forcing a composite or validating against the Phase 6 outcome would be invalid or circular |
| 3 | Distribution shift decomposed into C0 (IID), C1 (source-held-out, **primary**), C2 (temporal), C3 (cross-domain), C4 (BuzzFeed-Webis), with shift diagnostics and label-scheme handling | PolitiFact → GossipCop confounds topic, source and labelling; a source-only shift with a constant label scheme is interpretable; the other conditions show generality without extra annotation |
| 4 | Thresholds fixed (rule A2 for confirmatory use; 0.667 for descriptive); a pre-registered collapse list with theoretical rationales, allowed only before the freeze; post-reliability collapse prohibited; confirmatory/exploratory registry and a deviations log | prevents tuning scales for α and keeps confirmatory claims honest |
| 5 | E2 fully specified: Tent-style adaptation; entropy-selection baseline; risk-based exclusion at matched retention; random-exclusion and oracle controls; macro-F1 primary; seeds; success, prerequisite and stopping rules; no confirmatory status if prerequisites fail | makes E2 an outcome experiment distinct from E1, isolates the selection effect from sample size, and stops forking paths |
| 6 | Annotation estimate raised to ≈ 550–800 annotator-hours; timeline ≈ 7–9 months; roadmap tasks P5.0 and P6.2a added | direct consequences of items 1–3 |

**Unchanged:** all six phases; v1 preservation; the datasets D-C, D-B and D-X; the three-annotator design; integrity
rules. **Next action unchanged:** the supervisor decision meeting (S0), now with v1.1. Awaiting approval.
