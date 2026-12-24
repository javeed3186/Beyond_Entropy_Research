# Screening Workload and Sampling Feasibility (2026-11-24)

**Status:**
- This is a **feasibility analysis only**. No sample size, sampling design or screening unit has been chosen, and no
  methodology was changed.
- Every number is either taken from a named static document or computed arithmetically from it.

**Sources read (static documents and previously generated aggregate reports only):**
- Recovery Research Design §A (research question);
- plans v1.0/v1.1 and the critical-design consolidation;
- Addendum A1 (single annotator);
- the sampling design, the QC protocol (§1, §4, §14–15, §18) and the master execution protocol;
- the V1 final report;
- the comprehensive project report's table T23;
- the static verification report `reports/v2_execution/phase1_collection_20261124/verification/RETRIEVAL_VERIFICATION.json`
  (written at 13:07 UTC, before the archive fallback started);
- the criteria audit `reports/screening_criteria_audit_20261124/REL_CRITERIA_AUDIT_2026-11-24.md`.

**Not accessed:** the live collection tables, registry, logs, checkpoints, manifests or article data.

**Labels:**
- **[DOC]** = documented in a named source;
- **[PROV]** = documented but provisional or unapproved;
- **[COMP]** = computed here from documented numbers;
- **[ASSUME]** = an assumption introduced for illustration, not a measurement;
- **[REC]** = recommendation (not a decision).

---

## 1. Executive summary
- **The population is large and very unequal across events.**
  - Before the archive fallback, **3,736** articles had passed automated QC and were awaiting relevance screening
    [DOC: RETRIEVAL_VERIFICATION.json].
  - The fallback can add at most **544**, so the full eligible population lies between **3,736 and 4,280** [COMP;
    the final number is known only after the fallback and QC].
  - E002 alone holds 46 % of the pre-fallback frame and E003 27 %; E004 has 13 articles [DOC].
- **Raw screening time scales linearly** [COMP]:
  - 1,000 articles: 8.3 h at 30 s, 16.7 h at 60 s, 33.3 h at 120 s each;
  - the full population: 31–36 h at 30 s, up to 125–143 h at 120 s;
  - realistic overheads (assumed +15–50 %) and a 10 % re-screen add to this (§4).
- **The per-article speed is unknown.** The only documented figure is a planning estimate of 20–40 s per unit on the
  lead [PROV: master protocol §8]. It must be measured on the first screened items.
- **Screening everything is not required by any approved document.**
  - The approved planning framework (v1.0 C1) calls for "a fixed random sample per event-day from the complete pool"
    [DOC].
  - The unapproved QC protocol §18 proposes random-order screening within event-day strata, stopping at a target
    [PROV].
  - Neither fixes the targets: the D-C sample size, the minimum per event (m_min) and the outlet cap (k) are
    unresolved [PROV].
- **Allocation is constrained by the uneven events.** Equal allocation cannot be met for small events: E004 has 13
  and E006 64 pre-fallback articles. Proportional allocation gives small events very few units (E004 gets 3 of
  1,000) [COMP].
- **Syndication matters for the unit choice.**
  - V1: 733 records formed 517 content clusters (−29 %); E001 had 169 records but 50 clusters [DOC].
  - V2 interim: 2.5–45 % of stories per event share an identical headline [DOC: report T23].
  - Exact-body clusters for V2 have **not** been computed yet. They need the deduplication stage, which needs the
    final texts.

---

## 2. Study requirements: documented, provisional or open
| Item | Status | Source | Content |
|---|---|---|---|
| Research question | [DOC] approved | Recovery Design §A | Can presentation signals identify confident errors entropy misses? RQ2a diagnostic, RQ2b conditional |
| Role of the news corpus (D-C) | [DOC] approved framework | v1.0 §A–C, v1.1 | measurement: codebook, stability, construct description, proxy training. **The confirmatory tests use the benchmark (D-B)**, not D-C |
| Sampling from the pool | [DOC] approved framework | v1.0 C1 | "pre-registered sampling … a fixed random sample per event-day from the complete pool"; syndication rule fixed before sampling |
| Event count | [DOC] vs [DOC] conflict | v1.0 C1 (≥ 20) vs the 10-event register | unresolved (master protocol D-1) |
| Stratification and units | [PROV] planning | sampling design §2, §11 | event = explicit stratum; systematic over time; **frame unit = syndication group**, one input group per group drawn at random; outlet cap k [B]; allocation **proportional with minimum m_min** [B/D]; inclusion probabilities recorded |
| Two-stage screening | [PROV] unapproved | QC protocol §18 | Stage 1 automated QC on all; Stage 2 human screening in random order per event-day until the target per stratum is reached or the pool is exhausted |
| Relevance criteria | [PROV] unapproved | QC protocol §1; criteria audit | REL-1…REL-5; REL-2 [B]; decisions D-A…D-H open |
| D-C annotation sample size | **not documented** | — | no formal n. Pilot 15 + 40 units [PROV, A1]; validation set n_val [U] |
| Repeat (stability) annotation | [PROV] | A1 (n = 20); master protocol (≥ 80, 120 preferred) | unapproved; the simulation showed 20 is too small |
| E1 (benchmark) sample | [DOC] | consolidation C2 | 850–950 **withdrawn**; n by simulation; it concerns **D-B**, not the screened corpus |
| Annotation time per unit | [PROV] assumption | A1: 6–9 min/unit; V1 report: 5–7 min/unit measured (two-annotator rounds) | for annotation, not screening |
| Screening time per unit | [PROV] estimate | master protocol §8: 20–40 s on the lead | to be measured |
| Double screening on ≥ 20 % | [DOC] in an unapproved protocol | QC protocol §1 | impossible with one screener (criteria audit D-H) |

**Implication [COMP/REC].** No approved document requires a specific number of screened articles. The screening
target follows from the D-C annotation sample (pilot + validation set + Phase 3 description), divided by the relevance
yield. None of these values is fixed yet.

---

## 3. Workload scenarios (raw reading and decision time)
Formulas [COMP]:
- minutes = n × s / 60;
- hours = minutes / 60;
- days = hours / (2 or 4);
- weeks assume 5 screening days per week [ASSUME].

All rows were checked programmatically (hours = n × s / 3600).

### Table W1. Raw screening time
| Articles | s/article | Minutes | Hours | Days @ 2 h/day | Days @ 4 h/day | Weeks (2 h × 5 d/wk) | Weeks (4 h × 5 d/wk) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 500 | 30 | 250 | 4.2 | 2.1 | 1.0 | 0.4 | 0.2 |
| 500 | 60 | 500 | 8.3 | 4.2 | 2.1 | 0.8 | 0.4 |
| 500 | 90 | 750 | 12.5 | 6.2 | 3.1 | 1.2 | 0.6 |
| 500 | 120 | 1,000 | 16.7 | 8.3 | 4.2 | 1.7 | 0.8 |
| 750 | 30 | 375 | 6.2 | 3.1 | 1.6 | 0.6 | 0.3 |
| 750 | 60 | 750 | 12.5 | 6.2 | 3.1 | 1.2 | 0.6 |
| 750 | 90 | 1,125 | 18.8 | 9.4 | 4.7 | 1.9 | 0.9 |
| 750 | 120 | 1,500 | 25.0 | 12.5 | 6.2 | 2.5 | 1.2 |
| 1,000 | 30 | 500 | 8.3 | 4.2 | 2.1 | 0.8 | 0.4 |
| 1,000 | 60 | 1,000 | 16.7 | 8.3 | 4.2 | 1.7 | 0.8 |
| 1,000 | 90 | 1,500 | 25.0 | 12.5 | 6.2 | 2.5 | 1.2 |
| 1,000 | 120 | 2,000 | 33.3 | 16.7 | 8.3 | 3.3 | 1.7 |
| 1,500 | 30 | 750 | 12.5 | 6.2 | 3.1 | 1.2 | 0.6 |
| 1,500 | 60 | 1,500 | 25.0 | 12.5 | 6.2 | 2.5 | 1.2 |
| 1,500 | 90 | 2,250 | 37.5 | 18.8 | 9.4 | 3.8 | 1.9 |
| 1,500 | 120 | 3,000 | 50.0 | 25.0 | 12.5 | 5.0 | 2.5 |
| Full: lower bound 3,736 (pre-fallback, documented) | 30 | 1,868 | 31.1 | 15.6 | 7.8 | 3.1 | 1.6 |
| Full: lower bound 3,736 (pre-fallback, documented) | 60 | 3,736 | 62.3 | 31.1 | 15.6 | 6.2 | 3.1 |
| Full: lower bound 3,736 (pre-fallback, documented) | 90 | 5,604 | 93.4 | 46.7 | 23.4 | 9.3 | 4.7 |
| Full: lower bound 3,736 (pre-fallback, documented) | 120 | 7,472 | 124.5 | 62.3 | 31.1 | 12.5 | 6.2 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 30 | 2,140 | 35.7 | 17.8 | 8.9 | 3.6 | 1.8 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 60 | 4,280 | 71.3 | 35.7 | 17.8 | 7.1 | 3.6 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 90 | 6,420 | 107.0 | 53.5 | 26.8 | 10.7 | 5.3 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 120 | 8,560 | 142.7 | 71.3 | 35.7 | 14.3 | 7.1 |

**Screening speed in plain terms [COMP]:**
- every 30 s per article adds **8.3 h per 1,000 articles**;
- at 2 h per day, 1,000 articles take 4–17 days;
- the full population takes **16–71 days** depending on speed.

---

## 4. Realistic overheads (assumptions, labelled)
Raw time excludes the following. None is measured yet.

| Source of extra time | Nature |
|---|---|
| Recording the decision, reason code and note | per item; small but systematic |
| Expanding to the full text when the lead is insufficient | a subset of items |
| Second-look queue for UNSURE items (≥ 24 h later, full text) | a subset of items, read twice |
| Applying a reason code to exclusions | per excluded item |
| Interface navigation and breaks | per session |
| Session QC (spot checks; validation runs) | per session |
| Intra-rater re-screen | proposed 10 % (minimum 50) [PROV, master protocol §1.3] |

Overhead scenarios **+15 %, +30 % and +50 % are [ASSUME]**, chosen only to span plausible ranges. The final column
adds a 10 % re-screen on top of +30 %.

### Table W2. Hours including assumed overhead
| Articles | s/article | Raw h | +15 % | +30 % | +50 % | +30 % plus 10 % re-screen |
|---|---:|---:|---:|---:|---:|---:|
| 500 | 30 | 4.2 | 4.8 | 5.4 | 6.2 | 6.0 |
| 500 | 60 | 8.3 | 9.6 | 10.8 | 12.5 | 11.9 |
| 500 | 90 | 12.5 | 14.4 | 16.2 | 18.8 | 17.9 |
| 500 | 120 | 16.7 | 19.2 | 21.7 | 25.0 | 23.8 |
| 750 | 30 | 6.2 | 7.2 | 8.1 | 9.4 | 8.9 |
| 750 | 60 | 12.5 | 14.4 | 16.2 | 18.8 | 17.9 |
| 750 | 90 | 18.8 | 21.6 | 24.4 | 28.1 | 26.8 |
| 750 | 120 | 25.0 | 28.7 | 32.5 | 37.5 | 35.8 |
| 1,000 | 30 | 8.3 | 9.6 | 10.8 | 12.5 | 11.9 |
| 1,000 | 60 | 16.7 | 19.2 | 21.7 | 25.0 | 23.8 |
| 1,000 | 90 | 25.0 | 28.7 | 32.5 | 37.5 | 35.8 |
| 1,000 | 120 | 33.3 | 38.3 | 43.3 | 50.0 | 47.7 |
| 1,500 | 30 | 12.5 | 14.4 | 16.2 | 18.8 | 17.9 |
| 1,500 | 60 | 25.0 | 28.7 | 32.5 | 37.5 | 35.8 |
| 1,500 | 90 | 37.5 | 43.1 | 48.8 | 56.2 | 53.6 |
| 1,500 | 120 | 50.0 | 57.5 | 65.0 | 75.0 | 71.5 |
| Full: lower bound 3,736 (pre-fallback, documented) | 30 | 31.1 | 35.8 | 40.5 | 46.7 | 44.5 |
| Full: lower bound 3,736 (pre-fallback, documented) | 60 | 62.3 | 71.6 | 80.9 | 93.4 | 89.0 |
| Full: lower bound 3,736 (pre-fallback, documented) | 90 | 93.4 | 107.4 | 121.4 | 140.1 | 133.6 |
| Full: lower bound 3,736 (pre-fallback, documented) | 120 | 124.5 | 143.2 | 161.9 | 186.8 | 178.1 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 30 | 35.7 | 41.0 | 46.4 | 53.5 | 51.0 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 60 | 71.3 | 82.0 | 92.7 | 107.0 | 102.0 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 90 | 107.0 | 123.0 | 139.1 | 160.5 | 153.0 |
| Full: upper bound 4,280 (3,736 + all 544 eligible) | 120 | 142.7 | 164.1 | 185.5 | 214.0 | 204.0 |

[REC] Replace these assumptions with measured values: record the seconds per item, the expand-rate and the
UNSURE-rate on the first 50–100 screened items, then recompute.

---

## 5. Relevance yield: why the screened number exceeds the needed number
Screening removes off-event items, so the number screened = target relevant articles ÷ relevance yield.
- **What is known about yield:** the Batch 0 title samples gave provisional on-event shares of 0.20–1.00 per query
  variant. These are AI title judgments, not human labels, and they were made before QC [PROV].
- **What isn't known:** the human relevance yield.

### Table W4. Articles to screen per target number of relevant articles (yields are [ASSUME])
| Target relevant articles | Yield 0.60 | Yield 0.75 | Yield 0.90 |
|---:|---:|---:|---:|
| 300 | 500 | 400 | 333 |
| 500 | 833 | 667 | 556 |
| 750 | 1,250 | 1,000 | 833 |
| 1,000 | 1,667 | 1,333 | 1,111 |

---

## 6. Sampling options (none selected)
Table W3 shows allocations on the **pre-fallback** frame [COMP; provisional].
- † "Pending recovery" counts the 579 articles awaiting the fallback, *including* the 35 HTTP 402 records that are
  excluded from it. The overall eligible maximum is therefore 4,280, not 4,315. The per-event split of the 402s is not
  in the static report.
- \* marks an event whose frame is smaller than the equal-allocation target.

### Table W3. Allocation illustrations
| Event | Frame, pre-fallback (RELEVANCE_PENDING) | Pending recovery† | Share of frame | Proportional 500 | Proportional 1,000 | Proportional 1,500 | Equal 50 | Equal 100 | Equal 150 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E001 | 181 | 39 | 0.048 | 24 | 48 | 73 | 50 | 100 | 150 |
| E002 | 1,730 | 40 | 0.463 | 232 | 463 | 695 | 50 | 100 | 150 |
| E003 | 997 | 280 | 0.267 | 133 | 267 | 400 | 50 | 100 | 150 |
| E004 | 13 | 4 | 0.003 | 2 | 3 | 5 | 13* | 13* | 13* |
| E005 | 152 | 4 | 0.041 | 20 | 41 | 61 | 50 | 100 | 150 |
| E006 | 64 | 18 | 0.017 | 9 | 17 | 26 | 50 | 64* | 64* |
| E007 | 152 | 48 | 0.041 | 20 | 41 | 61 | 50 | 100 | 150 |
| E008 | 242 | 21 | 0.065 | 32 | 65 | 97 | 50 | 100 | 150 |
| E009 | 110 | 100 | 0.029 | 15 | 29 | 44 | 50 | 100 | 110* |
| E010 | 95 | 25 | 0.025 | 13 | 25 | 38 | 50 | 95* | 95* |
| **Total** | **3,736** | **579** | 1.000 | 500 | 1,000 | 1,500 | 463 | 872 | 1,182 |

### Option A: screen the entire eligible population
- **Advantages:**
  - no sampling error at the frame stage;
  - inclusion probability 1 for every unit, so weights are unnecessary;
  - complete relevance information (useful for describing the frame and auditing the automated pre-screen);
  - no stopping rule to justify.
- **Disadvantages:**
  - the largest workload (31–143 h raw; Table W1);
  - most effort goes to E002 and E003 (73 % of the frame), which adds little to the measurement aims;
  - screening fatigue may lower decision quality late in the queue;
  - E002 and E003 would be screened far beyond any plausible annotation need.
- **Statistical implications:** precise frame description. It does not by itself help Phase 2/3 precision, which is
  limited by the annotation sample.
- **Necessary?** No approved document requires it [DOC]. It is justified only if a full-population relevance rate is
  a research output in its own right.

### Option B: fixed target per event (equal allocation)
- **Advantages:**
  - every event represented equally;
  - good for event-level comparison and leave-one-event-out evaluation;
  - a predictable workload.
- **Risks:**
  - small events cannot reach the target (Table W3: E004 13, E006 64, E010 95, E009 110 pre-fallback);
  - targets are arbitrary unless derived from the annotation plan;
  - equal allocation **over-represents small events relative to the frame**, so population-level summaries need
    weights;
  - stopping at a target within a non-random order would bias the sample. The order must be random.
- **Distortion:** E002's pre-fallback frame (1,730) is 133× E004's (13). With 100 per event, an E004 unit has
  inclusion probability 1.0 and an E002 unit 100/1,730 ≈ 0.058. That is a ≈ 17× difference in design weight, which
  an unweighted pooled analysis ignores [COMP].

### Option C: stratified random sampling by event
- **Stratification:** event = stratum [PROV, sampling design]. Proportional allocation is the documented default,
  with a **minimum per event m_min** [PROV]; the "proportional with minimum" option is documented, not yet sized.
- **Proportional vs equal:**
  - proportional keeps the frame's event mix (self-weighting) but leaves E004 and E006 with very few units (3 and 17
    of 1,000);
  - equal maximises event comparability;
  - proportional-with-minimum is a compromise. It needs m_min and design weights.
- **Reproducibility:** a seeded random order per stratum, the seed recorded, the frame frozen and hashed **before**
  drawing; inclusion probability = n_h / N_h recorded per unit.
- **Frame requirements:** the final eligible population after fallback and QC; the screening unit decided (§8); the
  event assignment fixed. There are no cross-event articles in the current data [DOC: discovery verification].

### Option D: event-day stratified sampling
- **Coverage:** spreads the sample across the 7 days of each window, so early breaking coverage and later follow-ups
  are both represented. That matters for presentation, which may change as a story ages.
- **Strata:** 10 events × 7 days = 70 strata. **Per-day counts are not in any static report.** They exist in the live
  tables only and were not read here, so the stratum sizes are unknown [DOC: gap].
- **Few-article strata:**
  - small events (E004) will have strata with 0–3 articles;
  - options are to take all units in small strata, collapse adjacent days, or use systematic sampling over time
    within the event (the sampling design's "implicit" time stratification [PROV]).
- **Bias from fixed per-day targets:** they over-represent quiet days relative to the news flow. Proportional-by-day
  or systematic-by-time avoids this.
- **Alignment:** v1.0 C1 asks for "a fixed random sample per event-day" [DOC]. The sampling design implements time
  implicitly, through systematic sampling ordered by publication time within events [PROV]. The two are compatible:
  the implicit version avoids tiny-cell problems.

---

## 7. Event representation and event-day implications (summary)
- **Imbalance:**
  - E002 and E003 dominate any proportional design;
  - E004 (13), E006 (64), E010 (95) and E009 (110) bound any equal design;
  - after the fallback, E009 (+ up to 100) and E003 (+ up to 280) may grow most [DOC: pending recovery counts].
- **Effect on event analyses:**
  - event effects (Phase 3) are descriptive with 10 events in any case;
  - leave-one-event-out evaluation (Phase 4/5) needs enough units in *every* held-out event, which favours a minimum
    per event.
- **Time:** day-level counts must be read from the frozen frame before choosing between explicit day strata and
  systematic-by-time sampling.

---

## 8. Duplicates and syndication
**Documented magnitudes:**
- V1: 733 records → 548 input groups → 517 content clusters; E001 169 → 50 [DOC].
- V2 interim: repeated-headline share per event 2.5 %–45.1 % [DOC: T23]. A shared headline is not a shared body.
- V2 exact-body and near-duplicate clusters are **not yet computed**.

| Approach | What it means | Pros | Cons and risks |
|---|---|---|---|
| 1. Screen every article | each registry article is screened separately | simplest; no propagation logic; each outlet's version judged on its own text | identical bodies read repeatedly (wasted effort, possible inconsistent decisions on identical text); larger workload |
| 2. One representative per **exact-body** cluster | screen one article per identical normalised body; propagate the decision to identical copies | fewer items; consistent decisions; matches the documented frame unit (content cluster / syndication group) | the headline can differ across copies, so REL-2 (headline clause) may differ; the decision must record that it was propagated; the representative should be drawn at random (seeded) |
| 3. Keep all copies in the registry, sample at cluster level | the frame unit is the cluster; one input group drawn per group for annotation [PROV, sampling design §2] | consistent with independence assumptions and the planned analysis unit | outlet representation shifts toward original or unique stories; wire-heavy events shrink; per-outlet statistics need care |
| 4. Mapping back | each copy gets a `qc_states` row citing the representative's decision (rule "propagated from <screening_id>") | full audit trail | needs one extra import step; never propagate across **near**-duplicates without a human syndication decision |

**Risks of treating near-duplicates as exact:**
- edited wire copies (localised leads, trimmed endings) can change the main subject or the headline;
- different *updates* of the same story under one article number (the T3 UPI case) are distinct versions.

Propagation should therefore be limited to **exact** normalised-body identity [REC]. The deduplication rules are
unchanged by this analysis.

---

## 9. Phase 2 compatibility
| Requirement | Status | Implication for the screening target |
|---|---|---|
| Pilot: 15 self-calibration + 40 formal units | [PROV, A1] | needs ≥ 55 relevant units, ideally from all events (or the two pilot events) |
| Repeat (stability): 20 [A1] or ≥ 80–120 [master protocol] | [PROV] | drawn from already-annotated units; no extra screening, but extra annotation time |
| D-C validation set for ABS/RS proxies, n_val | [U] not documented | leave-one-event-out needs units in every event; small events (E004) may be unusable as held-out folds |
| Phase 3 description | not sized | precision depends on the annotated n, not the screened n |
| E1 annotation | **D-B benchmark**, not D-C | not served by this screening at all |
| Analysis unit | [PROV] syndication group / content cluster | the screening unit should match (§8, approaches 2–3) |
| Annotation time | [PROV] 6–9 min/unit; V1 measured 5–7 | e.g. 300 annotated units ≈ 30–45 h; 500 ≈ 50–75 h [COMP]. This exceeds most screening scenarios, so **annotation, not screening, is the binding constraint** |

**Too small after exclusions?** Yes, if the target is set on *screened* rather than *relevant* units. Use Table W4:
for example, 500 relevant units needs 556–833 screened at yields of 0.90–0.60 [COMP/ASSUME]. Small events may fall
below any m_min after relevance screening.

**Power.** No documented power calculation exists for D-C, and none should be invented. A justified calculation
needs:
- the target estimand (for example, a category prevalence per event, or proxy–human agreement);
- the expected category prevalence (from the pilot);
- the clustering by outlet and syndication group (ICC);
- the desired CI half-width or SESOI;
- the stability or reliability of the human measure.

All of these become available only after the pilot.

---

## 10. Statistical limitations
- **10 events:** event-level inference is descriptive [DOC: master protocol C2].
- **Small events:** they limit equal allocation and leave-one-event-out evaluation.
- **Unequal sizes:** proportional designs are dominated by two events. Equal or minimum-based designs need weights
  for population statements.
- **Weights:** sampling at cluster level changes outlet composition, so weights or caps are needed.
- **Unknown yield** and unknown per-day counts.
- **Single screener:** consistency can only be estimated intra-rater.

---

## 11. Decision framework (no option selected)
| Approach | Optimises | Sacrifices | Assumptions | Risks | Research implication | Workload (raw, 60 s/item) | Appropriate when |
|---|---|---|---|---|---|---|---|
| Full screening | completeness; frame description | effort; fatigue | time is available | fatigue drift; effort concentrated on E002/E003 | exact frame relevance rate | 62–71 h | relevance rates are themselves an output, or the frame is small |
| Fixed per-event target (equal) | event comparability | population representativeness | targets derived from annotation needs; random order | small events cannot meet targets; weights needed | strong leave-one-event-out | e.g. 100/event ≈ 872 items ≈ 14.5 h | event-level evaluation is central |
| Proportional stratified | self-weighting; frame representativeness | small-event coverage | frame frozen; seed recorded | E004/E006 get almost no units | simple population estimates | n-dependent (W1) | population description is central |
| Proportional with minimum m_min (documented default) | balance of both | some weighting complexity | m_min, k and weights fixed in advance | a mis-set m_min | matches the sampling design | n-dependent | default unless reasons favour the others |
| Event-day stratified / systematic-by-time | temporal coverage | simplicity (many small cells) | per-day counts known | tiny cells; quiet-day over-representation if fixed per day | presentation over a story's life | n-dependent | temporal change in presentation matters |
| Exact-duplicate cluster screening | effort; consistency | per-outlet granularity | exact-body clusters computed first | headline differences within clusters | matches the analysis unit | reduces items by the duplicate share (V1: −29 %) | wire-heavy events; the cluster is the analysis unit |

---

## 12. Recommendations (separate from facts; not decisions) [REC]
1. Fix the **annotation** target first. Derive the screening target from it via the measured relevance yield, not the
   reverse.
2. Measure the screening speed, expand-rate and UNSURE-rate on the first 50–100 items; then recompute W1/W2 with
   measured values.
3. Read the per-event-day counts from the **frozen** frame before choosing Option D, or systematic-by-time within
   Option C.
4. If exact-body clustering is adopted, propagate decisions only across exact copies, with logged propagation rows.
5. Whatever the design: a seeded random order per stratum, a frozen and hashed frame, and inclusion probabilities
   recorded.

---

## 13. Decisions still required from the researcher
| ID | Decision |
|---|---|
| W-1 | **Screening scope:** full population vs a sample (Options A–D) |
| W-2 | **Allocation:** equal / proportional / proportional with minimum (m_min value) |
| W-3 | **Time handling:** explicit event-day strata vs systematic-by-time within events |
| W-4 | **Screening unit:** every article vs exact-body cluster representative with propagation |
| W-5 | **Annotation targets** for D-C (pilot, validation set n_val, any Phase 3 description target) and available hours, which together determine the screening target |
| W-6 | **Outlet cap k** in the draw |
| W-7 | **Intra-rater re-screen** share (proposed 10 %, minimum 50) |
| W-8 | **Relevance-criteria decisions D-A…D-H** from the criteria audit (they change the yield) |

## 14. What must wait for the archive fallback to finish
- the final eligible count per event (between 3,736 and 4,280 overall);
- exact-body duplicate clusters (deduplication on final texts);
- per-event-day counts from the frozen frame;
- the frozen, hashed sampling frame and any random draw.
