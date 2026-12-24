# Beyond Entropy V2 — Critical Design Consolidation and Pilot Readiness (2026-11-24)

> **DECISION DOCUMENT.** Read-only consolidation of five design reports.
> - Nothing was executed.
> - The running GDELT completeness audit and its files were not inspected or touched.
> - V1 is untouched.
> - All six phases are retained unchanged.

## 1. Executive decision
**The pilot is NOT ready to begin today. It splits into two parts.**
- **Pilot 1A (Phase 1: acquisition, text and QC)** can start once **7 pilot-specific blockers** are cleared
  (D-01–D-07). All are internal and small: audit completion, source and slicing decisions, event choice, two tool
  installs, a minimal data layer, and a frozen pilot protocol.
- **Pilot 1B (Phase 2: training, calibration, reliability, timing)** additionally needs **external** resources:
  annotators, consent and payment, an ethics check (D-08); codebook v0.6 minimal revisions (D-09); and the Part C draft
  (D-10).

Pilot 1B can be prepared in parallel. Its critical path is annotator recruitment, which only the researcher can start.

## 2. Verified repository state (2026-11-24)
| Item | State |
|---|---|
| Git | branch `main`, HEAD `6cbdadd8…`; nothing staged; tracked modified: `collect_gdelt.py` (pre-existing, uncommitted); 83 untracked entries (all V1/V2 work since HEAD) |
| V2 planning | v1.0, v1.1 (read-only copies + manifest), supervisor briefing, README; 5 design reports; `reports/v2_execution/V2_EXECUTION_TRACKER.md` |
| Ledger | 240 rows; last PLAN-V11-01 |
| Phase 1 progress | V2-P1-T1 (GDELT audit) running; feasibility, architecture, QC and sampling designs complete |
| **Environment (verified now)** | **Trafilatura not installed** in the system Python, `.venv` or `.venv-1`, although the V1 extractor `extract_article_text.py` imports it. **No language-identification library** installed (langdetect, langid, fasttext, lingua, pycld2 all absent). `requests` and `mediacloud` are present. The Media Cloud API key is configured (presence only checked). Standard-library `sqlite3` is available |

## 3. Audit consolidation
| Area | Compatible decisions (adopted across the reports) | Open |
|---|---|---|
| A. Acquisition | GDELT DOC as primary, **time-sliced** so no slice hits the cap; Media Cloud random sample as secondary; publisher → Wayback → CC-NEWS for text; raw responses frozen; commercial / retired / scraping sources rejected | slicing granularity; DOC vs GKG; Media Cloud quota; retrospective vs prospective events |
| B. Architecture | file-based layers L0–L5, append-only, manifests and hashes, standard-library validator, optional SQLite index; stable IDs; V1 crosswalk only; split and test locks | `qc_states` extension (from C); language-ID tool; outlet metadata source |
| C. QC | state machine + reason codes; nothing deleted; article quality ≠ credibility; no veracity or construct judgement at QC; two-stage screening with recorded order; teaser stratum separate | thresholds N_min, τ_bp, τ_enc, τ_lang, τ_low, τ_high (pilot) |
| D. Sampling | two systems (corpus S-C; benchmark S-B); syndication group = independence unit; event strata, outlet caps; π recorded; dev-fixed entropy threshold; V1 events excluded from V2 test sets; simulation-based n | m_min, k, n_cell_min, ICC, SESOI, q, r, primary shift condition, P2 status |
| E. Phase 2 | 3 annotators; v0.6 revisions W1–W15; V2 calibration on corpus pilot units (≤ 3 rounds); full crossing for all constructs incl. RS on the reliability sample; adjudication after reliability; `seen_before` flag; rule A2 re-affirmed before V2 data | Part C content; double-coding shares; RS confirmatory status in E1 |

## 4. Contradictions and resolution status
| # | Contradiction | Source | Resolution status |
|---|---|---|---|
| C1 | Codebook Part B §5.4 decides the D collapse on the final main sample; v1.1 R4 forbids post-freeze collapse | Phase 2 audit | **resolved in principle:** the v1.1 R4 timing governs; document in v0.6 |
| C2 | v1.1: "850–950 double-annotated" vs the simulation-derived n | sampling | **resolved in principle:** the figure is withdrawn as a target; n from simulation (v1.2) |
| C3 | v1.1 primary shift C1 within PolitiFact may yield too few confident errors | sampling | **open**: needs the benchmark audit (Phase 6, **not a pilot blocker**) |
| C4 | Entropy threshold not specified as dev-fixed | sampling | resolved: fix on target-dev |
| C5 | v1.0 "calibration rounds 2–3" continue V1 | Phase 2 audit | resolved: V2 calibration restarts on the corpus pilot; V1 round = history |
| C6 | Unit = Run A canonical unit (Part B §2) vs V2 syndication groups | Phase 2 audit | resolved in principle: update in v0.6 |
| C7 | RS 30 % double coding vs the RS confirmatory family | Phase 2 audit | resolved in principle: full crossing on the reliability sample |
| C8 | Researcher as adjudicator, though not blind on benchmark items | Phase 2 audit | resolved: a third annotator for E1 |
| C9 | `articles.status` too coarse for the QC states | QC | resolved: a `qc_states` table |
| C10 | Teaser items: codebook allows S_head; frame excludes them | QC | resolved: a separate stratum |
| C11 | ≥ 20 events weak for event-level inference | sampling | open: target ≥ 30 if feasible (full study; not a pilot blocker) |
| C12 | No rule excluding V1 events from V2 test sets | sampling | resolved: adopt |

Items "resolved in principle" still need a recorded plan revision (v1.2) and codebook v0.6 entries. None of them blocks Pilot 1A.

## 5. Critical decision register
Classes:
- **1** must resolve before the pilot;
- **2** during the pilot;
- **3** after the pilot;
- **4** not a current blocker.

| ID | Issue | Options | Recommendation | Reason | Risk if unresolved | Evidence needed | Owner | Stage | Class |
|---|---|---|---|---|---|---|---|---|---|
| D-01 | Complete V2-P1-T1 and summarise it; re-query any rate-limited items | wait / re-run failed items only | wait, then summarise; re-query only the missing items at slower spacing | the pilot design depends on the slice and volume evidence | wrong slicing; capped pilot | audit summary | researcher + Claude | pre-pilot | **1** |
| D-02 | Discovery sources and slicing for the pilot | DOC day / DOC hour / GKG; Media Cloud yes or no | per audit evidence (feasibility §I triggers) | completeness | non-random sample | D-01 | team | pre-pilot | **1** |
| D-03 | Choose the two pilot events | per sampling §8 criteria | one V1 capped event + one new event, different categories | V1 comparison + generalisation | biased pilot | D-01 | team | pre-pilot | **1** |
| D-04 | Text extractor | install Trafilatura (pinned) / alternative | install the pinned Trafilatura used by V1 code | not installed (verified) | no text | — | researcher approval (environment change) | pre-pilot | **1** |
| D-05 | Language-identification tool | langdetect / lingua / fastText-lid / pycld2 | choose one, pinned; accuracy checked on pilot items | none installed (verified); QC LG-2 needs it | inconsistent language filter | brief comparison on the pilot | team | pre-pilot | **1** |
| D-06 | Minimal data layer (validator, canonicaliser, clusters, manifest) | architecture §K A1–A4 | implement A1–A4 only | provenance from the first record | untraceable pilot | synthetic tests | Claude (approved code task) | pre-pilot | **1** |
| D-07 | Freeze the pilot acquisition and QC protocol (queries, slices, recovery order, robots/terms, go/no-go criteria §9) | — | one short frozen pilot-protocol file | prevents forking paths | post-hoc pilot criteria | — | team | pre-pilot | **1** |
| D-08 | Annotators (3), consent, payment, ethics check | institution route | start now | the longest lead time | blocks 1B | institutional policy | **researcher** | pre-1B | **1 (for 1B)** |
| D-09 | Codebook v0.6 minimal revisions (§8) | — | do before training | round-1 failures | repeat failure | V1 round-1 evidence | team | pre-1B | **1 (for 1B)** |
| D-10 | Part C (RS) draft + expert content review | — | draft now; expert review before calibration | no RS items exist | no RS data | expert availability | team + 2 experts | pre-1B calibration | **1 (for 1B)** |
| D-11 | QC thresholds (N_min, τ_bp, τ_enc, τ_lang, τ_low, τ_high) | — | set from pilot gold data | empirical | — | pilot | team | pilot | **2** |
| D-12 | Outlet cap k, m_min, n_cell_min | — | from pilot outlet distributions | — | — | pilot | team | pilot | **2** |
| D-13 | Media Cloud quota sufficiency | — | measure in the pilot | — | — | pilot | team | pilot | **2** |
| D-14 | Double-coding shares, τ_fast, drift rules | — | from pilot timing and drift | — | — | pilot | team | pilot | **2** |
| D-15 | Reliability n (protocol §6), D-collapse choice | — | after calibration | protocol | — | calibration α and prevalence | team | post-pilot | **3** |
| D-16 | Full-study event register (≥ 20, target ≥ 30); retrospective vs prospective | — | after the pilot | — | — | pilot yield | team | post-pilot | **3** |
| D-17 | Benchmark licences; primary shift condition; CE availability | — | the benchmark audit (V2-P1-T4) | Phase 6 | P1 untestable | benchmark counts | team | post-pilot | **4** (for the pilot) |
| D-18 | SESOI, q, r, P2 status, RS confirmatory status | — | pre-registration | Phase 6 | — | simulation inputs | team | pre-registration | **4** |
| D-19 | External datasets (PARC, NewsClaims, XSum, Upworthy, …) licence audits | — | V2-P1-T5 | Phases 4–6 | — | — | team | later | **4** |
| D-20 | Commit and archiving plan (S-10) | — | draft; commit only on explicit go-ahead | provenance needs a code hash | untraceable code | — | researcher | before the full study | **3** |

## 6. Pilot readiness assessment
| Can the pilot test…? | Pilot part | Yes / partly | Note |
|---|---|---|---|
| Retrieval completeness | 1A | yes | slices vs TimelineVolRaw matched volume |
| Usable-text recovery rate | 1A | yes | per method |
| Relevance screening | 1A | yes | two screeners on a gold set |
| Deduplication performance | 1A | yes | gold pairs |
| QC reproducibility | 1A | yes | α per decision type |
| Annotation usability, construct clarity | 1B | yes | v0.6 + Part C |
| Inter-annotator reliability | 1B | **partly**: pilot-scale only, not confirmatory | wide CIs at n of about 40–70 |
| Annotation time and fatigue | 1B | yes | per-item minutes; drift |
| Familiarity / recognition | 1B | partly | news events in the corpus pilot; benchmark recognition only in the Phase 6 sample |
| Sample-design feasibility | 1A | yes | frame sizes per event-day; outlet distribution |

Nothing above is claimed as successful.

## 7. Sample-size assessment
| Sample | Size now | Basis | Status |
|---|---|---|---|
| Pilot 1A (QC gold) | ≈ 200 records + ≤ 150 candidate pairs | operational; sampling and QC designs | provisional |
| Pilot 1B | training 20; calibration round 30; formal pilot 40 | operational; Phase 2 audit | provisional |
| Calibration (full study) | 20–30 per round, ≤ 3 rounds | protocol + audit | provisional |
| Reliability (D-C) | **not determinable**: protocol §6 calculation from calibration α and prevalence | — | after the pilot |
| Main descriptive corpus | **not determinable**: needs events, frame yield, ICC (event, outlet), target precision | — | after the pilot |
| Confirmatory E1 (D-B) | **not determinable**: needs CE prevalence in L, benchmark size, outlet clustering, SESOI, reliability, class balance | simulation (sampling §6) | after the benchmark audit and pilot |

**850–950 is withdrawn as a target** (C2). Inputs for the E1 simulation:
- confident-error prevalence per q;
- benchmark N and outlet sizes;
- S/D distributions and length correlation;
- annotation α;
- class balance;
- the SESOI;
- the bootstrap structure (outlet clusters within strata).

## 8. Minimal Phase 2 codebook revisions (v0.6, before 1B training)
Minimal set (from the Phase 2 audit W-list):
1. **S_head:** a two-step device tree (strong-type vs mild-type; closed list) (W1).
2. **S_body:** a count- and position-based tree; the fractions are pilot values (W2).
3. **`central_claim` field** for D, R1 and R2 (W3).
4. **D mismatch checklist** replacing "material / misleadingly" (W4).
5. **Quotation "restated"** defined (W5).
6. **F2** = responsibility or cause attributed to an actor or policy; natural causation excluded (or the explicit
   alternative) (W6).
7. **F3:** an explicit evaluative predicate; labels alone excluded (W7).
8. **F5:** a perspective definition (W9).
9. **Unit** wording: V2 syndication group (W13).
10. **D collapse** timing per v1.1 R4 (W14).
11. **Part C (RS R1–R4)** with spans and NA rules (W15).
12. **Workbook fields:** `central_claim`, `seen_before`.

**Unchanged:** the quotation-adoption principle, the evidence-span thresholds, insufficient-evidence coding, blinding,
reliability on pre-adjudication data, and adjudication after reliability.

## 9. Pilot go/no-go criteria
Labels:
- **EJ** empirically justified;
- **PROV** provisional operational threshold;
- **ND** not yet determinable.

| Criterion | Rule | Label |
|---|---|---|
| Retrieval adequacy | no discovery slice returns the cap | EJ in logic (the V1 cap problem), PROV as a single rule |
| Text usability | ≥ 90 % of relevant candidates reach TEXT_OK after recovery | PROV |
| QC agreement | α ≥ 0.667 for relevance and type decisions | PROV (convention) |
| Deduplication | auto-merge precision ≥ 0.95 on gold pairs; review queue ≤ 20 % of pairs | PROV |
| Sampling feasibility | each pilot event yields ≥ m_min eligible syndication groups | ND (m_min from the pilot) |
| Annotation time | median ≤ 10 min per unit (Part A + C) | PROV (observed Part A 5–7 min in V1, self-reported) |
| Fatigue | no significant within-session drift in time or severity | PROV |
| Construct clarity | ≤ 1 recurrent disagreement category per construct after round-2 review | PROV |
| Reliability (pilot scale) | primary constructs α point ≥ 0.667 → GO; 0.40–0.667 → GO WITH REVISIONS / REPEAT; < 0.40 after 2 rounds → STOP / REDESIGN that construct | PROV |
| Familiarity | `seen_before` rate reported; no threshold | ND |

**Outcome logic:**
- **GO:** all PROV criteria met.
- **GO WITH REVISIONS:** acquisition and QC met, and annotation criteria fail only on fixable wording.
- **REPEAT PILOT:** retrieval, text or dedup criteria fail, or reliability is in the 0.40–0.667 band after revision.
- **STOP / REDESIGN:** retrieval cannot avoid caps by any source option, or a primary construct stays below 0.40 after
  2 rounds.

## 10. Minimal execution sequence
| # | Step | Depends on | Parallel with |
|---|---|---|---|
| 1 | Finish the GDELT audit; summarise it; re-query missing items | — | 8–10 |
| 2 | Decide sources and slicing (D-02) | 1 | — |
| 3 | Select the two pilot events (D-03) | 1 | — |
| 4 | Install the pinned extractor and language-ID tool (D-04, D-05) after approval | — | 1 |
| 5 | Implement the minimal data layer A1–A4 (D-06) | — | 1 |
| 6 | Freeze the pilot protocol, including §9 (D-07) | 2, 3 | — |
| 7 | Pilot 1A: limited retrieval → text recovery → QC → dedup review → freeze the pilot sample | 4–6 | 8–10 |
| 8 | Annotator recruitment, consent, ethics check (D-08) | — | 1–7 |
| 9 | Codebook v0.6 minimal revisions (D-09) | — | 1–7 |
| 10 | Part C draft + expert review (D-10) | — | 1–7 |
| 11 | Pilot 1B: training → calibration → formal pilot reliability + timing | 7–10 | — |
| 12 | Analyse the pilot; decide GO / REVISE / REPEAT / STOP; set the class-2 values | 11 | — |

This is the requested sequence, changed only in one way: annotator, codebook and RS preparation run in parallel with
Pilot 1A rather than after it. They have no dependency on the audit.

## 11. Risks
- **Annotator recruitment delay** stalls 1B (critical path).
- GDELT rate limiting slows pilot retrieval. Mitigation: ≥ 30 s spacing; re-query logs. An earlier progress check,
  before this task, observed rate-limited responses.
- Extractor version differences vs V1, which affect the comparability of texts.
- The language-ID choice affects frame composition.
- Pilot reliability may look promising but is imprecise (wide CIs). It must not be over-read.
- Scope creep from the class-4 items.

## 12. Decisions that can be frozen now
- two sampling systems;
- syndication group as the independence unit;
- event strata and outlet caps (values later);
- inclusion probabilities recorded;
- the dev-fixed entropy threshold;
- V1 events excluded from V2 test sets;
- the append-only file architecture with manifests;
- the QC state machine and reason codes;
- article quality ≠ credibility; no veracity at QC;
- Krippendorff α per construct with event-stratified bootstrap;
- rule A2 / 0.667 thresholds (re-affirm before V2 data);
- collapse only before the freeze (v1.1 R4);
- adjudication after reliability, by a third annotator for E1;
- full crossing on the reliability sample for all constructs;
- the blinding schema;
- 850–950 withdrawn as a target.

## 13. Decisions that must wait for pilot evidence
- QC thresholds (N_min, τ_bp, τ_enc, τ_lang, τ_low, τ_high);
- outlet cap k, m_min, n_cell_min;
- the Media Cloud role;
- slicing granularity, if the audit is inconclusive;
- the S_body fractions and F5 thresholds;
- double-coding shares;
- τ_fast and the drift rules;
- the calibration round size after round 1;
- the reliability n (§6);
- the D-collapse choice;
- the full event register size;
- all E1 simulation inputs, which come from the pilot and the benchmark audit.
