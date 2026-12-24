> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Historical tracking aid computed under the no-new-annotation strategy (task counts as of 2026-11-24). SUPERSEDED by v1.1 for planning; kept for the record.
> Preserved copy made 2026-11-24 from the planning workspace file `PROGRESS_DASHBOARD_2026-11-24.md` (source SHA-256 `9e1c7e829fcda651330d50ff195675eadbf643cf9602458e92c5349aec66fc9d`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Beyond Entropy Research — Phase-by-Phase Progress Dashboard (2026-11-24)

**A tracking aid, not research evidence.**
- It is derived from repository evidence verified in this session.
- No repository status file was changed.
- Statuses: COMPLETE, COMPLETE WITH LIMITATIONS (both count as done), PARTIAL, NOT STARTED, BLOCKED, N/A.
- Task types:
  - **IMPL** implementation;
  - **EVAL** computational evaluation or verification;
  - **HVAL** human or scientific validation;
  - **DOC** documentation;
  - **DEC** decision or approval.

**Calculation method.**
- Every core task has equal weight. Progress = done tasks ÷ core tasks of that type.
- N/A tasks (weight sensitivity) and **optional** workstreams (pair-based D model; RS external association) are listed
  but excluded from every percentage.
- Plans, proposals and unrun code count as not done. A prepared protocol counts only as a DOC/IMPL task where a tested
  artefact exists, and never as validation.
- The bars come from a script (`build_dashboard.py`, scratchpad) over the task list in §B. They are not estimates.

## A. Master dashboard
| Phase | Name | Original status (repository) | Verified current status | Proposed status under the no-new-annotation strategy | Impl. | Comp. eval. | Human val. | Done / core | Remaining | Blocked | Main dependencies | Expected final deliverable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Data collection | 4/4 = 100 % (pilot scope) | complete; near-duplicate audit open | COMPLETE WITH LIMITATIONS (pilot scope) | 6/6 | 1/2 | n/a | 8/9 | 1 | 0 | — | frozen corpus + integrity note |
| 2 | Annotation & codebook | 100 % submission scope; protocol 8/14 | as recorded; AI-vs-human comparison partial | COMPLETE WITH LIMITATIONS (submission scope); reliability NOT ESTABLISHED | 6/7 | 2/4 | 0/4 | 9/17 | 8 | 6 | annotators (blocked); key authorisation | closure package + AI-vs-human comparison |
| 3 | S/F/D statistics | 8/8 = 100 %; supervisor review pending | verified (95/95) | COMPLETE WITH LIMITATIONS | 4/4 | 4/5 | n/a | 9/11 | 2 | 0 | P2-09; supervisor | Phase 3 results + bounded-claims addendum |
| 4 | ABS | 8/8 implementation; 4/4 audits; human validation blocked | verified | COMPUTATIONALLY COMPLETE — SCIENTIFIC VALIDATION INCOMPLETE | 4/4 | 6/6 | 0/1 | 13/16 | 3 | 1 | supervisor (M1–M3, S1–S2); Phase 2 reliability | prototype + audits + external check + acceptance audit |
| 5 | RS | 5/5 feature prototype; validation 0/3 | verified | COMPUTATIONALLY COMPLETE — SCIENTIFIC VALIDATION INCOMPLETE (feature prototype) | 3/3 | 1/1 | 0/2 | 5/9 | 4 | 2 | supervisor (RS decision) | feature prototype + acceptance audit |
| 6 | Hypothesis testing | 7/7 defensible analyses | verified; engagement untested | PARTIAL → COMPLETE WITH LIMITATIONS once the engagement study (P6-10–P6-17) is done | 0/3 | 5/8 | n/a | 10/18 | 8 | 0 | Upworthy licence | exploratory results + engagement study + untestable matrix |
| **All** | | | | | **23/27 (85 %)** | **19/26 (73 %)** | **0/7 (0 %)** | **54/80** | **26** | **9** | | |

Human-validation tasks (7) are all **BLOCKED** or **NOT STARTED**, because no new human annotation is available. Under
this strategy they cannot reach 100 %.

## Notes by phase (scope of the remaining work)
- **Phase 1:** only the near-duplicate audit remains (P1-07). No recollection.
- **Phase 2:** the AI-vs-human comparisons (P2-09, P2-10) are the only remaining non-human tasks. Reliability, review,
  freeze and adjudication stay BLOCKED and must not be relabelled complete.
- **Phase 3:** no further tests. Only the claim-bounding addendum (after P2-09) and the supervisor review remain.
- **Phase 4:** these are not applicable to the actual architecture:
  - calibration of a composite;
  - weight sensitivity;
  - composite training.

  Training, baselines, leakage prevention, held-out evaluation, external evaluation, error analysis and ablation are
  done. The optional pair-based D model is the only new modelling candidate.
- **Phase 5:** no model training is possible without a construct and labels. Optional: an external feature association.
- **Phase 6:** the hypotheses are those of the 13 Nov roadmap and the Recovery Research Design. None was invented.
  Engagement is the only testable open one, as a separate external study.

## C. Progress bars (core tasks; equal weights; optional and N/A excluded)

**Overall project (Phases 1–6)**
```
Implementation            █████████░  85%  (23/27)
Computational evaluation  ███████░░░  73%  (19/26)
Human validation          ░░░░░░░░░░   0%  (0/7)
Tasks completed           54/80   Remaining: 26   Blocked: 9   Partial: 1
```
**Phase 1 — Data collection**
```
Implementation            ██████████ 100%  (6/6)
Computational evaluation  █████░░░░░  50%  (1/2)
Human validation          —           n/a   (no task of this type)
Tasks completed           8/9   Remaining: 1   Blocked: 0   Partial: 0
```
**Phase 2 — Annotation & codebook**
```
Implementation            █████████░  86%  (6/7)
Computational evaluation  █████░░░░░  50%  (2/4)
Human validation          ░░░░░░░░░░   0%  (0/4)
Tasks completed           9/17   Remaining: 8   Blocked: 6   Partial: 1
```
**Phase 3 — S/F/D statistics**
```
Implementation            ██████████ 100%  (4/4)
Computational evaluation  ████████░░  80%  (4/5)
Human validation          —           n/a   (no task of this type)
Tasks completed           9/11   Remaining: 2   Blocked: 0   Partial: 0
```
**Phase 4 — Attention-Bias Score (ABS)**
```
Implementation            ██████████ 100%  (4/4)
Computational evaluation  ██████████ 100%  (6/6)
Human validation          ░░░░░░░░░░   0%  (0/1)
Tasks completed           13/16   Remaining: 3   Blocked: 1   Partial: 0
```
**Phase 5 — Reason Score (RS)**
```
Implementation            ██████████ 100%  (3/3)
Computational evaluation  ██████████ 100%  (1/1)
Human validation          ░░░░░░░░░░   0%  (0/2)
Tasks completed           5/9   Remaining: 4   Blocked: 2   Partial: 0
```
**Phase 6 — Hypothesis testing**
```
Implementation            ░░░░░░░░░░   0%  (0/3)
Computational evaluation  ██████░░░░  62%  (5/8)
Human validation          —           n/a   (no task of this type)
Tasks completed           10/18   Remaining: 8   Blocked: 0   Partial: 0
```

**Workstreams within Phase 4**

| Workstream | Done / tasks | Status of remaining |
|---|---|---|
| Framework | ██████████ 2/2 | — |
| Components | ██████████ 3/3 | — |
| Evaluation | ██████████ 4/4 | — |
| External | ██████████ 1/1 | — |
| Composite | ██████████ 1/1 | — |
| Validation | ███░░░░░░░ 1/3 | NOT STARTED 1, BLOCKED 1 |
| Reproducibility | ██████████ 1/1 | — |
| Documentation | ░░░░░░░░░░ 0/1 | NOT STARTED 1 |
| Pair model (optional) | ░░░░░░░░░░ 0/5 | NOT STARTED 5 |

**Workstreams within Phase 5**

| Workstream | Done / tasks | Status of remaining |
|---|---|---|
| Construct | █████░░░░░ 1/2 | NOT STARTED 1 |
| Features | ██████████ 4/4 | — |
| Validation | ░░░░░░░░░░ 0/2 | BLOCKED 2 |
| Documentation | ░░░░░░░░░░ 0/1 | NOT STARTED 1 |
| External (optional) | ░░░░░░░░░░ 0/2 | NOT STARTED 2 |

**Workstreams within Phase 6**

| Workstream | Done / tasks | Status of remaining |
|---|---|---|
| Plan | ██████████ 1/1 | — |
| ABS–RS | ██████████ 1/1 | — |
| Ablation | ██████████ 1/1 | — |
| Error analysis | ██████████ 1/1 | — |
| Robustness | ██████████ 1/1 | — |
| Cross-medium | ██████████ 1/1 | — |
| Weights | ██████████ 1/1 | — |
| Stage 2 | ██████████ 1/1 | — |
| Engagement | █░░░░░░░░░ 1/9 | NOT STARTED 8 |
| Report | ██████████ 1/1 | — |


## B. Phase task trackers


### Phase 1 — Data collection

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P1-01 | Define the 10-event register with anchor dates | COMPLETE | 100% | IMPL | event_list.csv | — | event register | 10 events with anchor dates [F] | core |
| P1-02 | Collect GDELT records within anchor to +7-day windows | COMPLETE | 100% | IMPL | data/raw/online/*_gdelt.json | P1-01 | raw records | windows reproduced byte-identically (EVENT_SOURCES_AND_WINDOWS.csv) [X] | core |
| P1-03 | Extract full text and run text-quality QA | COMPLETE | 100% | IMPL | pilot_text_dataset_review_ready.csv | P1-02 | text dataset | every eligible record has text and headline (load_records refuses otherwise) [C] | core |
| P1-04 | Record eligibility decisions and exclusion reasons | COMPLETE | 100% | IMPL | frozen dataset | P1-03 | 733 eligible / 26 excluded | reasons per excluded record [D] | core |
| P1-05 | Freeze and hash the dataset | COMPLETE | 100% | IMPL | Phase2_Final/…759….csv | P1-04 | SHA-256 3f9c81f0… | hash re-verified at every run [D] | core |
| P1-06 | Define content clusters and input groups (syndication) | COMPLETE | 100% | IMPL | reconcile_phase4_labels.py | P1-03 | 548 groups / 517 clusters | definition reproduced by tests [C] | core |
| P1-07 | Audit near-duplicate (lightly edited) syndication missed by exact hashing | NOT STARTED | 0% | EVAL | text dataset | P1-06 | near-duplicate audit table + documented rule | rule fixed before use; count of affected clusters reported; no data changed | core |
| P1-08 | Verify collection windows and per-event record counts | COMPLETE | 100% | EVAL | EVENT_SOURCES_AND_WINDOWS.csv | P1-02 | verified table | rerun byte-identical [X] | core |
| P1-09 | Document the E004 zero-result event | COMPLETE | 100% | DOC | E004 validation notes | — | documentation | 0 records explained [F] | core |

### Phase 2 — Annotation & codebook

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P2-01 | Release v0 AI-assisted S/F/D labels for 759 records | COMPLETE WITH LIMITATIONS | 100% | IMPL | frozen dataset | P1-05 | labels | labelled AI-assisted everywhere [D] | core |
| P2-02 | Write codebook draft-0.5 and protocol | COMPLETE | 100% | IMPL | phase2_v1/04_codebook | — | codebook + protocol | versioned; not frozen [F] | core |
| P2-03 | Install annotation tools and tests | COMPLETE | 100% | IMPL | scripts/phase2_draft05 | P2-02 | tools | 60/60 tests + e2e PASS [X] | core |
| P2-04 | Preserve and audit the A1/A2 pilot returns | COMPLETE WITH LIMITATIONS | 100% | IMPL | stage1_pilot_reliability | — | preserved returns | hashes verified; provenance caveat [X] | core |
| P2-05 | Recompute A1/A2 agreement independently | COMPLETE WITH LIMITATIONS | 100% | EVAL | closure package | P2-04 | α + CIs | two implementations identical; pooled only [X] | core |
| P2-06 | Run intake on the A3/A4 Calibration Round 1 returns | COMPLETE WITH LIMITATIONS | 100% | IMPL | 09_calibration_round1 | — | intake reports | ACCEPTED_PENDING_DECLARATION [X] | core |
| P2-07 | Compute calibration α with an independent check | COMPLETE WITH LIMITATIONS | 100% | EVAL | analysis_PROVISIONAL_20261124 | P2-06 | α per construct | second implementation diff ≤ 1e-16; PROVISIONAL [X] | core |
| P2-08 | Build the disagreement inventory and review packet | COMPLETE | 100% | IMPL | CAL1_DISAGREEMENT_REVIEW_20261124_v2 | P2-07 | 96-cell inventory | 11/11 build checks [X] | core |
| P2-09 | Compare AI-assisted labels with A3 and A4 separately on the 40 calibration units | PARTIAL | partial | EVAL | item key + returns + frozen dataset | P2-07 | crosstabs, Spearman, exact agreement per annotator | plan frozen first; A3 and A4 separate; all units listed (only v0 vs A3 exists, Phase 6 §6.3c) | core |
| P2-10 | Compare AI-assisted labels with A1/A2 on the 40 pilot units | BLOCKED | 0% | EVAL | PRIVATE key (item→record) | researcher authorisation | crosstabs per annotator | key use authorised and logged; draft-0.4 kept separate | core |
| P2-11 | Obtain the A3/A4 self-declarations | BLOCKED | 0% | HVAL | annotators | external | signed forms | both received and recorded | core |
| P2-12 | Hold the disagreement review (78 cells) | BLOCKED | 0% | HVAL | packet | no new human input | review log | causes and resolutions recorded by annotators | core |
| P2-13 | Revise and freeze the codebook | BLOCKED | 0% | IMPL | — | P2-12 | frozen version | change requests approved; version hashed | core |
| P2-14 | Run the reliability round (rule A2) | BLOCKED | 0% | HVAL | annotators | P2-13 | α per construct | rule A2 evaluated on the random sample | core |
| P2-15 | Adjudicate disagreements | BLOCKED | 0% | HVAL | annotators | P2-14 | analysis labels | method recorded per item | core |
| P2-16 | Produce the submission-scope closure package | COMPLETE | 100% | DOC | PHASE2_SUBMISSION_CLOSURE_20261124 | — | closure package | 23/23 checks [X] | core |
| P2-17 | Supervisor review of Phase 2 scope | NOT STARTED | 0% | DEC | — | supervisor | decision record | decision logged | core |

### Phase 3 — S/F/D statistics

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P3-01 | Compute descriptive statistics and frequencies | COMPLETE | 100% | IMPL | Phase3_Analysis/tables | P1-05 | tables | recomputed exactly [X] | core |
| P3-02 | Run Kruskal–Wallis tests and Holm-corrected pairwise tests | COMPLETE | 100% | IMPL | tables | P3-01 | tests | recomputed exactly [X] | core |
| P3-03 | Run domain and source-composition analyses | COMPLETE | 100% | IMPL | tables | P3-01 | tables | verified [X] | core |
| P3-04 | Produce report figures | COMPLETE | 100% | IMPL | task4_figures_v2 | P3-01 | Figures 1–2 | rerun byte-identical [X] | core |
| P3-05 | Deduplication sensitivity (B/C) | COMPLETE | 100% | EVAL | task3 | P1-06 | dedup table | A reproduces original [X] | core |
| P3-06 | Effect-size CIs (cluster and domain bootstrap) | COMPLETE | 100% | EVAL | phase3_audit_20261123 | P3-02 | CIs | rerun identical [X] | core |
| P3-07 | Leave-one-domain-out influence | COMPLETE | 100% | EVAL | phase3_audit_20261123 | P3-02 | table | rerun identical [X] | core |
| P3-08 | Independent recomputation of all reported numbers | COMPLETE | 100% | EVAL | phase3_audit_20261123 | P3-01 | 95 checks | 95/95 [X] | core |
| P3-09 | Bound Phase 3 claims using the AI-vs-human comparison | NOT STARTED | 0% | EVAL | P2-09 output | P2-09 | addendum paragraph | wording follows the comparison result | core |
| P3-10 | Prepare the supervisor review package | COMPLETE | 100% | DOC | reports/phase3 | — | package | complete [F] | core |
| P3-11 | Supervisor review of Phase 3 | NOT STARTED | 0% | DEC | — | supervisor | decision record | 5 questions answered | core |

### Phase 4 — Attention-Bias Score (ABS)

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P4-01 | Write the conceptual framework | COMPLETE | 100% | DOC | WP1 | — | framework | [F] | core |
| P4-02 | Decide the target labels (P4-01) | COMPLETE | 100% | DEC | ledger | — | decision | [F] | core |
| P4-03 | Implement C1–C4 with tests | COMPLETE | 100% | IMPL | scripts/phase4_abs | P4-02 | components | 21 tests pass [X] | core |
| P4-04 | Units, cluster-grouped folds, leakage audit | COMPLETE | 100% | IMPL | run_20261122b | P1-06 | folds + audit | 0 clusters across folds [X] | core |
| P4-05 | Majority baselines | COMPLETE | 100% | IMPL | run_20261122b | P4-04 | baselines | reported per fold [X] | core |
| P4-06 | Cross-validated evaluation with cluster-bootstrap CIs | COMPLETE | 100% | EVAL | run_20261122b | P4-03 | metrics | rerun 21/21 identical [X] | core |
| P4-07 | Leave-one-event-out held-out evaluation | COMPLETE | 100% | EVAL | run_20261122b | P4-03 | LOEO tables | no cluster overlap (refusal check) [X]; result: fails | core |
| P4-08 | Construct, feature, model and error audits | COMPLETE | 100% | EVAL | audit_20261123b | P4-06 | audit report | diagnostics reproducible [X] | core |
| P4-09 | Input ablation (headline vs body) | COMPLETE | 100% | EVAL | phase6_v1 | P4-06 | ablation table | paired CIs [X] | core |
| P4-10 | External clickbait check (C4, C1) | COMPLETE | 100% | EVAL | external_clickbait17_20261124 | P4-03 | ρ + CIs | pre-specified; rerun identical [X] | core |
| P4-11 | Composite-score decision | COMPLETE | 100% | DEC | P4-SCOPE-01 | — | decision: no composite | justified (no theory or target) [F] | core |
| P4-12 | Weight sensitivity | N/A | — | EVAL | — | no composite | — | not applicable | na |
| P4-13 | Validation protocol v1 + harness with refusal gates | COMPLETE | 100% | IMPL | validate_against_human.py | P4-03 | harness | 10 synthetic tests [X] | core |
| P4-14 | Record decisions M1–M3, S1–S2 and freeze the protocol | NOT STARTED | 0% | DEC | ledger | supervisor | frozen protocol hash | decisions logged; hash recorded | core |
| P4-15 | Human validation of C1/C3 on reliability-round labels | BLOCKED | 0% | HVAL | — | P2-14 | validation results | protocol §7 criteria applied | core |
| P4-16 | Reproducibility rerun of the full pipeline | COMPLETE | 100% | EVAL | scratch rerun | P4-03 | comparison | 21/21 identical [X] | core |
| P4-17 | Final Phase 4 acceptance audit (claims vs evidence) | NOT STARTED | 0% | DOC | reports/phase4 | P4-10 | audit note | every claim traced; no validation claimed | core |
| P4-18 | Specify a pair-based D model as a protocol amendment (frozen) | NOT STARTED | 0% | DEC | — | approval | amendment + hash | frozen before any result | optional |
| P4-19 | Acquire and audit XSum faithfulness annotations (licence, schema) | NOT STARTED | 0% | IMPL | XSum faithfulness | P4-18 | audit note | licence verified; judgments per pair counted | optional |
| P4-20 | Implement a zero-shot NLI headline–body scorer | NOT STARTED | 0% | IMPL | pretrained model | P4-18 | scorer + tests | deterministic; no tuning on the benchmark | optional |
| P4-21 | Evaluate the scorer on the XSum benchmark (external) | NOT STARTED | 0% | EVAL | XSum | P4-19, P4-20 | AUC/ρ + CIs | pre-specified; reported regardless | optional |
| P4-22 | Apply the scorer to the corpus; compare with v0 D and A3/A4 D descriptively | NOT STARTED | 0% | EVAL | corpus | P4-20 | descriptives | descriptive only | optional |

### Phase 5 — Reason Score (RS)

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P5-01 | Document the RS scope (what features do / do not measure) | COMPLETE | 100% | DOC | RS spec | — | spec | [F] | core |
| P5-02 | Freeze the feature specification before computation | COMPLETE | 100% | IMPL | RS_SPEC_v1.sha256 | P5-01 | hash | [F] | core |
| P5-03 | Implement the features with tests | COMPLETE | 100% | IMPL | scripts/phase5_rs | P5-02 | code | 14/14 tests [X] | core |
| P5-04 | Compute features and internal checks for 548 groups | COMPLETE | 100% | IMPL | run_20261123 | P5-03 | features | [X] | core |
| P5-05 | Reproducibility rerun | COMPLETE | 100% | EVAL | — | P5-04 | comparison | 5/5 identical [X] | core |
| P5-06 | Define the RS construct or formally defer RS | NOT STARTED | 0% | DEC | Design §I | supervisor | decision record | logged | core |
| P5-07 | RS codebook and human labels | BLOCKED | 0% | HVAL | — | P5-06 + annotators | labels | reliability evaluated | core |
| P5-08 | RS scoring model validated on held-out human labels | BLOCKED | 0% | HVAL | — | P5-07 | score | held-out evaluation | core |
| P5-09 | Final Phase 5 acceptance audit | NOT STARTED | 0% | DOC | reports/phase5 | — | audit note | no reasoning-quality claim | core |
| P5-10 | Acquire and audit Webis-Editorials-16 (licence, schema, units) | NOT STARTED | 0% | IMPL | Webis-Editorials-16 | P5-06 | audit note | licence verified; unit labels counted | optional |
| P5-11 | Compute RS features on the editorials; ρ with human argument-unit shares (pre-specified) | NOT STARTED | 0% | EVAL | Webis-Editorials-16 | P5-10 | ρ + CIs | plan frozen; reported regardless | optional |

### Phase 6 — Hypothesis testing

| Task ID | Task | Status | Progress | Type | Dataset/Source | Dependency | Expected output | Acceptance criteria | Scope |
|---|---|---|---|---|---|---|---|---|---|
| P6-01 | Freeze the Phase 6 analysis plan | COMPLETE | 100% | DOC | PHASE6_ANALYSIS_PLAN_v1 | — | hash | [F] | core |
| P6-02 | Run the ABS–RS associations with robustness and Holm adjustment | COMPLETE | 100% | EVAL | run_20261123c | P6-01 | 66 ρ + CIs | rerun 11/11 identical [X] | core |
| P6-03 | Input ablation | COMPLETE | 100% | EVAL | run_20261123c | P6-01 | table | [X] | core |
| P6-04 | Error analysis (v0; A3; label sources) | COMPLETE | 100% | EVAL | run_20261123c | P6-01 | tables | [X] | core |
| P6-05 | Cluster-level, short-text and event-stability variants | COMPLETE | 100% | EVAL | run_20261123c | P6-02 | tables | [X] | core |
| P6-06 | Audit medium-variable availability → NOT TESTABLE decision | COMPLETE | 100% | DEC | frozen dataset | — | decision | no medium variable [D] | core |
| P6-07 | Weight sensitivity → not applicable (no composite) | COMPLETE | 100% | DEC | P4-11 | — | decision | [F] | core |
| P6-08 | Record P1–P5 / RQ2a–b as not testable without human S/D and a benchmark | COMPLETE | 100% | DEC | Design | — | untestable matrix | [F] | core |
| P6-09 | Audit corpus engagement variables | COMPLETE | 100% | EVAL | frozen dataset | — | finding: none | column search [D] | core |
| P6-10 | Verify the Upworthy Archive data licence and access | NOT STARTED | 0% | IMPL | OSF / Scientific Data | — | licence note | data licence confirmed in writing | core |
| P6-11 | Acquire Upworthy; audit the schema and the exploratory/confirmatory split | NOT STARTED | 0% | IMPL | Upworthy | P6-10 | audit table | counts per split; headline-only variation identified | core |
| P6-12 | Freeze the engagement analysis plan (features, model, tests) | NOT STARTED | 0% | DOC | — | P6-11 | plan + hash | frozen before the confirmatory data are read | core |
| P6-13 | Compute headline features (C4 + pre-specified) on the exploratory split | NOT STARTED | 0% | IMPL | Upworthy exploratory | P6-12 | feature table | deterministic; tests | core |
| P6-14 | Specify and check within-test models (conditional logit / paired) on the exploratory split | NOT STARTED | 0% | EVAL | Upworthy exploratory | P6-13 | model spec | assumptions checked; no confirmatory access | core |
| P6-15 | Run the confirmatory test once, Holm across features | NOT STARTED | 0% | EVAL | Upworthy confirmatory | P6-14 | results | one run; all results reported | core |
| P6-16 | Robustness: headline-only arms; per-year stability | NOT STARTED | 0% | EVAL | Upworthy | P6-15 | robustness table | pre-specified variants only | core |
| P6-17 | Interpret, decide the hypothesis and word the bounded claim | NOT STARTED | 0% | DOC | — | P6-16 | report section | no transfer to the corpus claimed | core |
| P6-18 | Phase 6 exploratory results report | COMPLETE | 100% | DOC | PHASE6_EXPLORATORY_RESULTS | P6-02 | report | [F] | core |

## E. Task completion rules
A task is COMPLETE only when all five hold:
1. its output exists;
2. the output was inspected;
3. its acceptance criteria (column above) are met;
4. its required check was run;
5. the evidence is in the repository.

Where computation is finished but validation is not, both are shown, for example "Phase 4: COMPUTATIONALLY COMPLETE —
SCIENTIFIC VALIDATION INCOMPLETE".

## F. Session report format (use after every implementation session)
```
Completed:   <task IDs>        Verified: <how: rerun / tests / hash / inspection>
Failed:      <task IDs + reason>
Remaining:   <count per phase>  Blockers: <IDs + dependency>
Progress:    <updated bars from build_dashboard.py>
Next task:   <one task ID>
```
Official repository status files are changed only with your explicit approval.

## G. Phase completion gates
| Phase | Implementation gate | Validation gate | Scientific acceptance gate | Documentation gate | Expected final label |
|---|---|---|---|---|---|
| 1 | P1-01–P1-06 done | P1-07, P1-08 done | corpus fit for the pilot RQs; limits stated | E004 and near-duplicate notes | COMPLETE WITH LIMITATIONS |
| 2 | P2-01–P2-08 done | reliability (P2-14) — **cannot pass without annotation** | claims limited to the pilot and provisional calibration; AI-vs-human comparison reported | closure package + comparison | COMPLETE WITH LIMITATIONS (submission scope); reliability NOT ESTABLISHED |
| 3 | P3-01–P3-04 | P3-05–P3-08 | claims bounded by P3-09 | review package; supervisor decision | COMPLETE WITH LIMITATIONS |
| 4 | P4-03–P4-05, P4-13 | P4-06–P4-10, P4-16 done; P4-15 blocked | no validation claim; negative results reported | P4-17 acceptance audit | COMPUTATIONALLY COMPLETE — SCIENTIFIC VALIDATION INCOMPLETE |
| 5 | P5-02–P5-04 | P5-05 done; P5-07, P5-08 blocked | "feature prototype" wording only | P5-09 | COMPUTATIONALLY COMPLETE — SCIENTIFIC VALIDATION INCOMPLETE |
| 6 | P6-10, P6-11, P6-13 | P6-14–P6-16 | each hypothesis has a decision: supported / not supported / not testable | P6-12, P6-17, P6-18 | COMPLETE WITH LIMITATIONS (after the engagement study) |

## Single next task
**P2-09:** compare the AI-assisted labels with A3 and A4 separately on the 40 calibration units (plan frozen first).
Then **P2-10**, if you authorise use of the private key for the pilot mapping.
