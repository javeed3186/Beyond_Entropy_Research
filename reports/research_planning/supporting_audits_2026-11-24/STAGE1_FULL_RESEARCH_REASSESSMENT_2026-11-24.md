> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Supporting audit (input to v1.0): repository inventory, phase audit, retrieval-truncation finding, risks.
> Preserved copy made 2026-11-24 from the planning workspace file `STAGE1_FULL_RESEARCH_REASSESSMENT_2026-11-24.md` (source SHA-256 `6170e472364cb86d6f3a147efb9f6212242d8a27f65e1304e66b201bf852bfae`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Beyond Entropy — Full Research Reassessment, Stage 1: Understanding and Audit (2026-11-24)

**Read-only.** Nothing in the repository was modified, downloaded, installed, trained or staged.

Tags:
- **[V]** verified fact (file, code, data or rerun in this session);
- **[Doc]** documented but not independently verified;
- **[I]** inference;
- **[Rec]** recommendation;
- **[?]** unknown.

This reassessment builds on, and does not repeat, three earlier audits in this scratchpad:
- `HUMAN_DEPENDENCY_AUDIT_AND_DESIGN_2026-11-24.md`;
- `WHOLE_PROJECT_COMPLETION_AND_DATASET_FEASIBILITY_AUDIT_2026-11-24.md`;
- `PROGRESS_DASHBOARD_2026-11-24.md`.

---

## A. Executive assessment
**What the research is now.** A Stage 1 pilot measurement and exploratory-modelling study:
- 759 GDELT-collected English news articles about 9 events;
- AI-assisted S/F/D labels;
- two small human-agreement exercises;
- descriptive statistics;
- weak text-classifier proxies (ABS);
- an RS feature prototype.

**What it set out to do** (README, research_progress, Recovery Research Design). Test whether journalistic
presentation features (S, D, perhaps F) explain **confident pseudo-label errors that entropy misses**, under
distribution shift in veracity classification (test-time adaptation). The motivating Stage 2 question has **not been
started** [V].

**Genuinely completed** [V]:
- a reproducible, hashed pilot corpus with syndication clusters;
- codebook draft-0.5 and a tested annotation toolchain;
- verified statistical descriptions;
- clean, tested prototype code;
- honest negative results;
- audit trails (a 239-row ledger and the trackers).

**Strongest components:**
- integrity infrastructure: hashes, refusal gates, reproducible reruns;
- the codebook redesign (S separated from truth; S_head/S_body split; 3-level D; Entman-based F);
- syndication-aware analysis;
- candid documentation of failure.

**Weakest components:**
1. **No reliable human measurement** of any construct (calibration α 0.10–0.34 for the primary constructs).
2. **The corpus is retrieval-capped** (new finding below): event sizes are artefacts of the API limit, not coverage.
3. **All analysed labels are AI-assisted.** The researcher is non-blind on the corpus.
4. **ABS learns event identity**, and its misalignment component cannot represent a headline–body pair.
5. **RS has no construct.**
6. **The core research question is untested.**

**Major risk.** The project could finish as a well-documented pilot whose central measurement still fails. That
outcome is reportable (a measurement study), but it is not the original thesis.

**Completable?** Yes, with substantial new resources:
- two or three trained external annotators;
- a properly sampled, larger corpus, or uncapped re-collection;
- a veracity benchmark for Stage 2.

The fastest acceptable path is to complete Stage 1 measurement properly, then test RQ2a on one benchmark. RS and the
ABS composite are dropped.

**Scientific potential:** moderate.
- **Measurement contribution:** a reliable, truth-independent sensationalism and misalignment instrument for news is
  useful and feasible, given an iterated codebook.
- **Stage 2:** plausible but not novel at the level of "test-time adaptation for misinformation". The contribution
  must be the style-shortcut diagnosis of confident errors, which needs a prior-work check (Design §G novelty note).

---

## B. Repository and research inventory (meaningful artefacts)
| Area | Location | Purpose | State |
|---|---|---|---|
| Collection | `collect_gdelt.py` (modified, uncommitted), `collect_mediacloud*.py`, `event_list.csv`, `data/raw/online/` | Phase 1 retrieval | collector history matters (see C1) [V] |
| Text and units | `data/processed/pilot_text_dataset_review_ready.csv`, `scripts/reconcile_phase4_labels.py` | text, clusters | verified [V] |
| Frozen labels dataset | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` (`3f9c81f0…`) | analysis input | AI-assisted labels [V] |
| Phase 2 v1 | `phase2_v1/00–09` (provenance, units, Run A/B/C, codebook draft-0.5, sampling frame, package, training, calibration) | measurement infrastructure | partially executed [V] |
| Annotation tools | `scripts/phase2_draft05/` | intake, convert, α, round analysis, adjudication | 60 tests [V] |
| Pilot | `stage1_pilot_reliability/` | A1/A2 | caveated [V] |
| Phase 3 | `Phase3_Analysis/`, `scripts/phase3_*` | statistics | verified [V] |
| Phase 4 | `scripts/phase4_abs/`, `models/phase4_abs_v1/`, older `models/phase4/` | ABS prototype | 31 tests [V] |
| Phase 5 | `scripts/phase5_rs/`, `models/phase5_rs_v1/` | RS features | 14 tests [V] |
| Phase 6 | `scripts/phase6/`, `models/phase6_v1/` | exploratory analyses | verified [V] |
| Governance | `reports/Phase2/PHASE2_DECISION_LEDGER.csv` (239 rows), trackers v4–v6, `PROJECT_WORK_PACKAGE_STATUS_2026-11-23.md`, `REPRODUCE.md` | audit trail | current [V] |
| Design | `Beyond Entropy — Recovery Research Design (Stage 1 Stage 2).md`; `phase2_v1/03_supervisor/SUPERVISOR_BRIEFING_2026-11-21.md` | research design; decisions requested | **supervisor decisions not recorded** [V] |
| Submission | `reports/final_submission_20261124/` | Stage 1 report, scope, external-dataset report | written [V] |
| External | `data/external/webis_clickbait17/` | Clickbait-17 (2,459 posts) | audited [V] |
| Environment | `requirements.txt` | **lists pandas, numpy, matplotlib, scipy, openpyxl, tabulate only**: scikit-learn, joblib and sentence-transformers (all used) are missing | **reproducibility gap** [V] |
| Version control | `.gitignore` excludes `/Phase2_Final/`, `/data/raw/`, `/data/processed/`, `/reports/Phase2/audit/`; most work since HEAD `6cbdadd` is untracked | — | **no version history for most research artefacts** [V] |

---

## C. Phase-by-phase audit

### C1. Phase 1 — Data
- **Objective (original):** 50–100 events, multiple media including social and TV, documented stratified selection
  (research_progress) [V].
- **Current:** a 10-event pilot, GDELT only [V].
- **New verified finding: retrieval truncation.**
  - Raw GDELT files hold exactly **200** records for E001, E002, E008 and E009, the cap of the current collector
    (`MAX_RECORDS = 200`).
  - They hold exactly **20** records for E003, E007 and E010. These files date from 15 Sep; the committed collector at
    HEAD has `max_records=20`.
  - Only E005 (30) and E006 (135) are below the cap.
  - **So 7 of 9 events are truncated by the retrieval limit.**
  - [Doc] The supervisor briefing mentions the 200-cap for 4 events only. The 20-cap events are not documented
    anywhere I found.
  - [I] Which articles GDELT returns under a cap depends on its ordering, so the per-event samples are neither complete
    nor random. Event sizes and between-event comparisons partly reflect the retrieval limits.
- **Other limitations:**
  - near-duplicate syndication is not audited;
  - E004 is empty;
  - MediaCloud was tried for E004 only;
  - there is no medium or engagement metadata [V].
- **Disagreement between documents:** the final report (24 Nov) does not disclose truncation; the supervisor briefing
  does (partly). The raw files are the more reliable evidence.
- **Preserve:** the corpus as the version-1 pilot.
- **Redo or improve:** a version-2 corpus with a documented, uncapped (paginated) or uniformly random within-window
  sampling design; a larger event set if event-level claims are wanted.
- **[Rec]** Correct the submission report's limitations now (truncation), whatever else is decided.

### C2. Phase 2 — Annotation and codebook
- **Objective:** a reliable human-annotated measurement of S, F and D.
- **Current state:**
  - v0 labels AI-assisted (all 759) [V];
  - a 27-record single-researcher pass (draft-0.3, 1 Nov) [Doc];
  - A1/A2 pilot (draft-0.4) [V];
  - A3/A4 Calibration Round 1 (draft-0.5): α S_head 0.25, S_body 0.28, D 0.10, F1 0.84, F2–F5 ≤ 0.34 [V];
  - a review packet prepared, but no meeting [V];
  - protocol 8 / 14 [V].
- **Weaknesses:**
  - calibration failure;
  - A4 provenance turbulence (five file versions; original overwritten) [V];
  - self-declarations missing;
  - the pilot's metadata discrepancy;
  - the researcher is non-blind on the corpus [V];
  - D is near-degenerate (most units 0), so α is unstable for D.
- **Supervisor feedback:** **none documented.** The briefing *requests* decisions D1–D5 [V].
- **Preserve:** the codebook draft-0.5, the tools, the frame, all returns and the provenance records.
- **Redo:** the calibration cycle (review → draft-0.6 → rounds 2–3), then the reliability round, then adjudication.
- **[Rec]** 3 trained external annotators (2 is the minimum), and a rare-category enrichment for D and S ≥ 3.

### C3. Phase 3 — Statistics
- **Correctly implemented and verified:** 95 / 95 numbers; Kruskal–Wallis, Mann–Whitney and Holm appropriate; the
  label corrected to η²_H [V].
- **Robustness:** dependence addressed by deduplication and cluster/domain bootstrap [V]. S effects are not robust [V].
- **New weakness:** retrieval truncation (C1) affects event comparisons. With caps of 20 or 200 depending on the event,
  "event differences" are differences between non-random, capped samples.
- **Labels:** they describe AI labels only.
- **[Rec]**
  - Keep the version-1 results as historical.
  - In version 2, rerun the same pre-registered analysis on human (adjudicated) labels and on a properly sampled corpus.
  - No further tests on version-1 data are justified, beyond a cap-sensitivity note.

### C4. Phase 4 — ABS
- **State:** 4 components, no composite (decided) [V].
- **Results:**
  - C1 / C2 weak and event-shortcut (prediction event η²_H 0.15 / 0.60 vs labels 0.08 / 0.17) [V];
  - C3b structurally cannot model the pair [V];
  - C3a AUC ≈ 0.5 [V];
  - C4 near-constant, ρ ≈ 0 with S and with external clickbait [V].
- **Two integrity notes:**
  1. The 19 Nov S eligibility rules were defined after the error review. That affects only the superseded
     `models/phase4/` S work, not `phase4_abs_v1`, which uses the frozen Phase 2 eligibility [V].
  2. The supervisor briefing (21 Nov) recommended **removing ABS/RS**. Prototypes were built afterwards, with no
     recorded supervisor decision [V].
- **[Rec]**
  - In version 2, retrain C1 (S) on **human** labels with event-held-out testing.
  - Replace C3b with a **pair-based** model (cross-encoder / NLI over headline + body).
  - Drop C2 (construct withdrawn) unless F passes calibration.
  - Keep C4 only as descriptive features.
  - No composite unless a theory and an external target exist.

### C5. Phase 5 — RS
- **State:** 13 surface features, no construct [V]. The Design (§I) and the supervisor briefing (D1) recommend dropping
  RS [V].
- **[Rec]** Drop RS from the thesis scope (record it as future work). If it must stay, define one narrow, observable
  construct ("source attribution and evidential support in the outlet's voice"), give it its own codebook and
  reliability study, and benchmark it externally (e.g. Webis-Editorials-16 for argument structure).

### C6. Phase 6 — Hypotheses
- **Exploratory analyses done.** The original hypotheses split into three groups:
  1. Stage 1 internal: ABS–RS, ablation, error analysis and robustness (done).
  2. Data-missing: engagement and cross-medium.
  3. Stage 2: RQ2a/b, P1–P5, not started.
- **[Rec]** Restructure around the Design's RQ2a (diagnostic, human S/D on a benchmark sample) and RQ2b (conditional).
  Engagement becomes an optional external sub-study (Upworthy). Cross-medium is dropped.

---

## D. Research questions and hypotheses audit
| ID | Original wording (source) | Status | Data needed | Feasibility | Weakness | Decision | Justification |
|---|---|---|---|---|---|---|---|
| MQ | "Can S, F and D be defined so that independent human annotators, blind to AI labels and veracity, apply them with acceptable reliability, adequate category coverage and empirical distinctness?" (Design §A) | calibration failed once | human annotations (≥ 2–3 annotators) | feasible with annotators | rare categories; D degenerate | **KEEP** | prerequisite for everything |
| RQ2a | human-measured S/F/D associated with error among low-entropy predictions, controlling for entropy, class, topic, source, length (Design) | not started | veracity benchmark + classifier + human S/D on a sample | feasible (needs benchmark + annotation) | confounding; coverage | **KEEP** | the thesis's core claim |
| RQ2b | S/F/D-informed filtering improves TTA over entropy-only (Design) | not started | validated proxy + TTA | conditional on RQ2a and proxy validity | proxy validity | **KEEP (conditional)** | — |
| P1–P5 | predictions (Design §B4) | not started | as RQ2a/b | feasible | pre-registration needed | **KEEP** (pre-register) | falsifiable |
| R-1 | ABS–RS relationship (roadmap) | exploratory done | validated ABS and RS | low | both unvalidated | **DROP** (or exploratory appendix) | no construct for RS |
| R-2 | engagement regression (roadmap) | untestable on corpus | engagement data | external only (Upworthy) | different population | **REVISE** → optional external sub-study | — |
| R-3 | cross-medium (roadmap) | untestable | multi-medium data | not feasible | — | **DROP** | no data; out of scope |
| R-4 | held-out generalisation (roadmap) | done (ABS fails) | event-held-out human labels | feasible in version 2 | — | **KEEP** (as part of proxy validation) | — |
| R-5 | ablation (roadmap) | input ablation done | — | done | — | **KEEP** (for the version-2 proxy) | — |
| R-6 | weight sensitivity (roadmap) | N/A | composite | — | no composite | **DROP** | no theory or target |
| R-7 | error analysis; robustness (roadmap) | done | — | — | — | **KEEP** | — |
| S1–S4 (report RQ1–RQ4) | submission framing | answered (bounded) | — | — | — | **REPLACE** by MQ + RQ2a/b in version 2 | — |

---

## E. Dataset audit
- **The 759-article corpus can support:** pilot calibration, a codebook study, syndication analysis, and training and
  testing of proxies on human labels, if those exist.
- **It cannot support:**
  - representative event comparisons (caps, 9 events, 3 of them tiny);
  - veracity or Stage 2 work (no veracity labels);
  - engagement or medium analyses;
  - blind annotation by the researcher.
- **Gaps:**
  - uncapped coverage;
  - more events for event-level generalisation;
  - rare categories (S ≥ 3: 11 records; D ≥ 3: 4, by AI labels).
- **[Rec] Version-2 data:**
  1. A new or re-collected corpus with a documented sampling design: paginated or full-window retrieval, a fixed random
     sample per event and day, ≥ 20 events across categories. The current 759 are preserved, never mixed silently.
  2. A **Stage 2 veracity benchmark**, kept separate (article-level labels, full text, documented shift). BuzzFeed-Webis
     2016 is a candidate but small (1,627 articles, 9 publishers; licence [?]). A verified shortlist is still required
     (Design §G).
  3. External human datasets only as separate benchmarks: Clickbait-17 (S_head-adjacent), XSum faithfulness (a D-model
     benchmark), Upworthy (engagement).

  **No unified dataset.**

---

## F. Annotation audit
- **Quality of existing annotation:** pilot high but caveated; calibration low; required spans complete [V]. The
  disagreement is systematic: one annotator scored higher in 80 of 96 cells [V]. That points to threshold and
  definition ambiguity, which revision can address.
- **Human judgement is required for** S_head, S_body, D, F (if retained) and RS (if retained), and for the Stage 2
  sample. It is not required for formatting features or for similarity metrics.
- **[Rec] Revised annotation design:**
  1. Recruit 3 trained annotators: journalism or communication students or RAs. Crowd workers are not recommended for
     a nuanced codebook; the Clickbait-17 crowd α was 0.29.
  2. Hold the written review of round 1 (with A3 and A4 if available), then draft-0.6 with anchors.
  3. Run 1–2 more calibration rounds of 20 units, with rule A2 targets.
  4. Size the reliability sample by the protocol §6 calculation. Expect about 150 units, plus an enrichment set
     analysed separately.
  5. Adjudicate by majority across 3 annotators, plus discussion of ties.
  6. Annotate a training set for proxies (single annotation, with about 20 % double annotation for drift checks),
     disjoint from the reliability and test units, using event-held-out splits.
  7. Annotate the Stage 2 benchmark sample, blind to veracity.
- **Metrics:** Krippendorff's α (ordinal or nominal) with bootstrap CIs; per-category agreement; confusion matrices;
  prevalence. For D, also report binary D > 0 agreement, because ordinal α is unstable at extreme prevalence.

---

## G. ABS feasibility
- **Coherence:** "attention bias" as four heterogeneous indicators is **not one construct**. The components are
  defensible only individually.
- **Feasible redesign:**
  - an S proxy trained on human S (body and headline separately), with event-held-out tests and calibration;
  - a D proxy with a pair-based architecture, trained on human D (and pretrained NLI), benchmarked on XSum
    faithfulness;
  - formatting features (C4) as descriptives only.
- **Major weaknesses:** label scarcity (rare categories), topic shortcuts, outlet confounding.
- **[Rec] Mitigations:**
  - group splits by event and by outlet;
  - adversarial checks (performance within event);
  - report against a lexical-overlap baseline.
- **Validation:** criterion validity against held-out human labels; discriminant checks against length, event and
  outlet. The protocol v1 and its harness already exist [V].

## H. RS feasibility
- **Construct:** undefined. The features count surface markers. Theoretical coherence with "reasoning" is weak.
- **Human labels:** a new codebook and reliability study would be needed, roughly doubling the annotation burden (the
  Design's own estimate).
- **Model:** infeasible without labels.
- **[Rec]** Drop (future work). If retained, redesign narrowly as "attribution and evidential support" with 3–4
  observable items, and validate as for S.

## I. Phase 6 feasibility
| Analysis | Existing data | Needs dataset | Needs annotation | Needs experiment | Decision |
|---|---|---|---|---|---|
| MQ reliability, coverage, distinctness (gates G1–G3) | no | — | yes | — | do |
| Event generalisation of reliability (G6) | partial | new corpus | yes | — | do (version 2) |
| RQ2a (P1–P4) | no | veracity benchmark | yes (benchmark sample) | classifier + entropy | do |
| RQ2b (P5) | no | benchmark | proxy validated vs humans | TTA | conditional |
| Engagement | no | Upworthy | no | analysis | optional |
| Cross-medium | no | none suitable | — | — | drop |
| ABS–RS | exploratory | — | — | — | drop or appendix |

---

## J. Proposed Version-2 architecture (recommendation only)
```
research_v1/  (frozen; current repository content, read-only, hashes recorded)
research_v2/
  00_protocol/     pre-registration: RQs, gates G1–G7, α_min, sample sizes, P1–P5, smallest effect of interest (hashed)
  01_corpus_v2/    collection code + sampling design; raw; processed; clusters (version-1 corpus referenced, not copied)
  02_annotation/   codebook v0.6+ (versioned), packets, returns (immutable), long data, reliability, adjudication
     splits/       TRAINING | CALIBRATION | RELIABILITY | DEV | TEST (event- and outlet-disjoint where required) — test locked
  03_external/     one folder per dataset: raw (unchanged), licence, audit, derived (never merged)
  04_stats/        Stage 1 analyses on human labels
  05_models/       S proxy, D pair model; configs; seeds; model cards
  06_stage2/       benchmark, classifier, entropy/TTA, RQ2a/b analyses
  07_reports/      versioned
  env/             full lock file (requirements with all packages and versions)
```
Rules:
- Every split is created once, by script, with a recorded seed. The test split's hash is fixed before any model is
  trained.
- Annotation returns are immutable. Corrections are new versions.
- External datasets are never merged with project labels.
- Every result traces to a script, an input hash and a seed.

---

## K. Work estimate
Measured basis: 5–7 minutes per unit per annotator for the full draft-0.5 set (A3/A4); existing scripts run in
minutes. Rates and costs depend on the institution; cost = hours × local rate.

| Work | Human effort | Notes |
|---|---|---|
| Codebook review + draft-0.6 | researcher 8–12 h; annotators 2–3 h each | written review |
| Calibration rounds 2–3 (20 units each, 3 annotators) | 2 h per annotator per round | — |
| Reliability (≈ 150 units × 3) | ≈ 15–18 h per annotator | §6 calculation may change n |
| Proxy training set (e.g. 600 units, 20 % double-coded) | ≈ 60–85 annotator-hours in total | only if proxies are retrained |
| Stage 2 benchmark sample (e.g. 300–400 items × 2) | ≈ 60–95 annotator-hours | blind to veracity |
| Corpus v2 collection and QA | researcher 15–30 h | pagination; rate limits |
| Stage 2 classifier + entropy + TTA | researcher 30–60 h; GPU helpful | depends on the benchmark |
| Modelling (S, D proxies) | 20–40 h | CPU feasible for linear models; GPU for cross-encoders |
| Analysis, reporting, reproducibility | 30–50 h | — |

- **Fastest acceptable path:** MQ on the existing frame + RQ2a on one benchmark. About 150–250 annotator-hours and
  about 100–150 researcher hours, over 2–3 months.
- **Full rigorous path:** + corpus v2, proxies, RQ2b. About 300–400 annotator-hours and about 200–300 researcher hours,
  over 4–6 months.
- **Bottlenecks:** annotator recruitment and consent (ethics), the benchmark choice and its licence, and the supervisor
  decisions D1–D5.

## L. Risks (ranked)
| # | Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|---|
| 1 | Codebook never reaches reliability for S or D | high | medium–high | iterate calibration; collapse scales; binary D > 0; accept a measurement-study outcome |
| 2 | Annotator availability and provenance problems recur | high | high (has happened) | contracts, self-declarations, direct-to-intake submission, no researcher handling of files |
| 3 | No suitable veracity benchmark (article-level labels, full text, shift, licence) | high | medium | early verified shortlist; narrow to one shift |
| 4 | Retrieval and sampling bias (caps) undermines event claims | medium–high | certain for version 1 | version-2 sampling design; disclose in version 1 |
| 5 | Shortcut learning in proxies (event/topic/outlet) | high | high | event- and outlet-disjoint splits; within-event evaluation |
| 6 | Rare categories → unstable α, no power for P2 | medium | high | enrichment; collapsed categories; a power simulation (G2) |
| 7 | Scope creep (ABS composite, RS, engagement, cross-medium) | medium | high | supervisor-approved scope (D1) |
| 8 | Version-control gaps (data ignored; most work untracked) | medium | certain | commit plan; data archived with hashes (e.g. institutional storage) |
| 9 | Novelty: TTA for misinformation already exists | medium | medium | a prior-work search on style-aware selection before Stage 2 |
| 10 | Environment drift (requirements incomplete) | low–medium | certain | full lock file |

## M. Roadmap (dependency order)
| ID | Task | Phase | Depends on | Output | Acceptance | Type | Human? | External? | Effort | Priority |
|---|---|---|---|---|---|---|---|---|---|---|
| R0.1 | Supervisor decisions D1–D5 (scope incl. RS/ABS, α_min, annotators/ethics, pre-registration) | all | — | signed decision record | logged in the ledger | decision | supervisor | — | 1–2 h meeting | **1** |
| R0.2 | Correct the version-1 report: retrieval truncation; requirements gap | 1 | — | addendum | facts traced to raw files | documentation | no | — | 1 h | 1 |
| R1.1 | Corpus v2 sampling design (pagination, random within-window, events ≥ 20) | 1 | R0.1 | design document | pre-registered | design | no | GDELT | 4–8 h | 2 |
| R1.2 | Collect, QA and cluster corpus v2 | 1 | R1.1 | corpus v2 | hashes; QA report; caps documented | data | no | GDELT | 15–30 h | 2 |
| R2.1 | Recruit and consent 3 annotators; ethics | 2 | R0.1 | roster, consent | approvals | admin | yes | — | weeks | **1** |
| R2.2 | Written review of round 1 → draft-0.6 | 2 | R2.1 | codebook v0.6 | CR register; anchors from agreed cases | annotation | yes | — | 10–15 h | 2 |
| R2.3 | Calibration rounds 2–3 | 2 | R2.2 | α per round | protocol rules | annotation | yes | — | 6–12 h | 2 |
| R2.4 | Sample-size calculation + freeze | 2 | R2.3 | frozen codebook; n | §6 recorded | analysis | no | — | 4 h | 2 |
| R2.5 | Reliability round + adjudication | 2 | R2.4 | α; analysis labels | rule A2 per construct (pass or fail reported) | annotation | yes | — | 45–55 h | 2 |
| R3.1 | Stage 1 statistics on human labels (pre-registered) | 3 | R2.5 | results | gates G1–G3, G6 | analysis | no | — | 10–15 h | 3 |
| R4.1 | Proxy training set annotation | 4 | R2.5 | labels | disjoint splits | annotation | yes | — | 60–85 h | 4 |
| R4.2 | S proxy + D pair model; event/outlet-held-out test; XSum benchmark | 4 | R4.1 | models + model cards | protocol v1 criteria | modelling | no | Hugging Face models | 20–40 h | 4 |
| R5.1 | RS decision (drop, or define and validate) | 5 | R0.1 | decision | logged | decision | supervisor | — | — | 2 |
| R6.1 | Benchmark shortlist (labels, text, shift, licence) + prior-work search | 6 | R0.1 | shortlist | verified properties | research | no | web | 8–15 h | 2 |
| R6.2 | Baseline veracity classifier + entropy selection on the benchmark | 6 | R6.1 | model + predictions | documented shift; calibration reported | modelling | no | benchmark | 30–60 h | 3 |
| R6.3 | Human S/D annotation of a stratified low-entropy sample (blind to veracity) | 6 | R2.5, R6.2 | labels | G7 transfer check | annotation | yes | — | 60–95 h | 3 |
| R6.4 | RQ2a tests P1–P4 (pre-registered) | 6 | R6.3 | results | pre-registered rules | analysis | no | — | 10–20 h | 3 |
| R6.5 | RQ2b (P5), only if P1 holds and a proxy passes validation | 6 | R6.4, R4.2 | TTA results | matched retention | experiment | no | — | 20–40 h | 5 |
| R6.6 | Optional engagement sub-study (Upworthy) | 6 | R0.1 | results | pre-registered, confirmatory split | analysis | no | OSF | 10–20 h | 6 |
| R7 | Final reporting + reproducibility audit | all | all | thesis/report | every number traced | documentation | no | — | 30–50 h | — |

## N. Recommended next step (one)
**R0.1: obtain and record the supervisor's decisions D1–D5.** The briefing is already prepared
(`phase2_v1/03_supervisor/SUPERVISOR_BRIEFING_2026-11-21.md`). The decisions are:
- scope (RS and the ABS composite out; Stage 1 → Stage 2);
- α thresholds;
- the codebook decision points;
- annotator pool, ethics and payment;
- pre-registration.

They need updating with two facts:
- the Calibration Round 1 result;
- the retrieval-truncation finding.

Every version-2 task depends on these decisions, and no annotation, collection or modelling should start before them.

Not executed. Awaiting review and approval.
