# Beyond Entropy — Version 2 Execution Tracker

**Governing plan:** `reports/research_planning/` (v1.0 + v1.1). Version 1 records (`reports/PROJECT_WORK_PACKAGE_STATUS_2026-11-23.md`, ledger, phase reports) are unchanged.

**Execution authorised by the researcher on 2026-11-24.** The supervisor's direction is to complete the whole project; methodological and operational decisions are delegated to the research team. Ethics, licences, access conditions and annotator availability are **not** waived.

## 1. Reassessment of S-1 to S-10 (2026-11-24)
| Item | Classification | Resolution / actual requirement |
|---|---|---|
| S-1 adopt the v1.1 framework as Version 2 | OUR DECISION | **Resolved:** adopted; v1 frozen as the pilot |
| S-2 reliability rules and collapse list | OUR DECISION | **Resolved:** as in v1.1 R4; to be fixed in the pre-registration before the freeze |
| S-3 annotators | **EXTERNAL REQUIREMENT** | (a) the institution's rules for paid research assistants or annotators, and whether ethics review is required (human-subjects review usually concerns participants; check the institutional policy); (b) a written consent and confidentiality agreement; (c) **actual availability** of 3 annotators; (d) payment route. Blocks Phase 2 annotation only |
| S-4 benchmarks | OUR DECISION + **EXTERNAL REQUIREMENT** | choice resolved (FakeNewsNet primary, BuzzFeed-Webis secondary; primary shift = source-held-out); **licences, terms and text access must be verified** (task V2-P1-T4) |
| S-5 pre-registration | OUR DECISION | venue: a dated, hashed file in the repository plus an OSF registration if available; values fixed in task V2-S1 |
| S-6 RS name and composite rule | OUR DECISION | **Resolved:** "Reasoning-and-Substantiation profile"; composite rule as in v1.1 R2 |
| S-7 E2 if prerequisites fail | OUR DECISION | to be fixed in the pre-registration (recommended: one clearly labelled exploratory run) |
| S-8 submission correction | OUR DECISION | correct the Stage 1 report's limitations (retrieval truncation), as a dated addendum. Task V2-P1-T0 (wording after T1 evidence) |
| S-9 resources | **EXTERNAL REQUIREMENT** (budget, GPU access) | the annotation budget and compute access depend on the institution or funding; this blocks paid annotation and GPU runs, not CPU work |
| S-10 version control | OUR DECISION | plan to be drafted. **Commits still require the researcher's explicit go-ahead in-session** |
| (new) Ethics sign-off | SUPERVISOR CONSULTATION **only if** the institution requires the supervisor as responsible investigator on an ethics form | check the institutional policy (part of S-3) |

**Consequence for status.** No phase is blocked by optional supervisor decisions.
- Phase 1 can execute now.
- Phase 2 annotation is blocked only by S-3 (external).
- Phase 6 benchmark use is blocked only by the licence verification of S-4.

## 2. Phase status (Version 1 | Version 2)
| Phase | Version 1 | Version 2 | Actual blockers (Version 2) |
|---|---|---|---|
| 1 — Data Collection and Dataset Preparation | COMPLETE WITH LIMITATIONS (7/9 events truncated) | **IN PROGRESS** (T1 started 2026-11-24; Phase 1A foundation milestone COMPLETE 2026-11-24) | none for audits and design; GDELT rate limits (15/27 T1 audit queries rate-limited; 14/27 still missing after T1.1 recovery) |
| 2 — Annotation and Reliability | COMPLETE WITH LIMITATIONS (submission scope); reliability not established | PLANNED; codebook work (v0.6 Part A revisions, Part C draft) can start | annotation blocked by S-3 (annotators, ethics, payment) |
| 3 — Statistical Analysis | COMPLETE WITH LIMITATIONS | PLANNED | depends on V2 Phase 2 labels and V2 corpus |
| 4 — ABS | NEEDS VALIDATION | PLANNED | depends on V2 Phase 2 labels; external datasets need licence audits |
| 5 — RS | NEEDS VALIDATION | PLANNED; Part C design can start | expert reviewers (availability) for content validity; V2 Phase 2 labels |
| 6 — Hypothesis Testing and Experiments | COMPLETE WITH LIMITATIONS (exploratory V1) | PLANNED; classifier pipeline can start after the benchmark licence verification | S-4 licences; S-9 compute for transformers |

## 3. Version 2 task log
| ID | Phase | Task | Prerequisites | Status | Output |
|---|---|---|---|---|---|
| V2-P1-T1 | 1 | GDELT retrieval-completeness audit of the V1 queries + re-collection feasibility (day-sliced retrieval pilot, one capped event) | network; GDELT public API; no bulk download | **IN PROGRESS** — audit run verified complete (exit 0, 71 requests) and summary produced 2026-11-24; 12/27 queries returned data, 15/27 rate-limited (HTTP 429 on all attempts; missing, not zero); E001 and E007 fully missing; E002 day slicing covers days 0–1 only (both at the 250 cap). After T1.1 recovery: 13/27 with data, 14/27 still missing | raw: `data/raw/v2_phase1_gdelt_audit_20261124/` (unchanged); summary: `reports/v2_execution/gdelt_completeness_summary_20261124/` (`T1_*`, incl. `T1_SUMMARY_NOTES.md`) |
| V2-P1-T1.1 | 1 | One-time controlled recovery of the 15 rate-limited T1 queries (sequential, one attempt each, ≥ 60 s gaps, no automatic retry) | T1; researcher approval 2026-11-24 | **COMPLETE** (2026-11-24) — 15 attempted: 1 RECOVERED (E010 all-languages, 317 matches, so V1's 20 = 6.3%), 12 RATE_LIMITED_FINAL (E001 ×2, E002 English, E003 all-languages, E005 all-languages, E008 English, E009 all-languages, E002 days 2–6), 2 FAILED (E007 ×2, network connection error, no HTTP response). Coverage improved for E010 only; E001 and E007 still fully missing. Original audit and summary unchanged (hashes verified) | `scripts/v2_phase1/gdelt_rate_limit_recovery_20261124.py`; `reports/v2_execution/gdelt_rate_limit_recovery_20261124/` |
| V2-P1-T0 | 1 | V1 submission-report addendum: retrieval truncation (S-8) | T1 evidence | PLANNED | dated addendum |
| V2-P1-T2 | 1 | Corpus v2 sampling design (events ≥ 20, paginated retrieval, random within-window sample, metadata) | T1 | PLANNED | design document |
| V2-P1-T3 | 1 | Collector v2 + completeness pilot (2 events) | T2 | PLANNED | collector + report |
| V2-P1-T4 | 1 | Benchmark licence, terms and access verification (FakeNewsNet, BuzzFeed-Webis) — metadata only | web | PLANNED | licence audit |
| V2-P1-T5 | 1 | External-dataset licence/access audits (PARC 3.0, NewsClaims, XSum faithfulness, Webis-Editorials-16, Upworthy, UCI) | web | PLANNED | audits |
| V2-S1 | all | Pre-registration document (fixes all [U] values) | T1–T2 (for sampling parameters) | PLANNED | hashed protocol |
| V2-P2-T1 | 2 | Annotator requirements check (institutional policy, consent template, payment route) | — | PLANNED (external) | requirements note |
| V2-P1-1A | 1 | Phase 1A foundation (milestone): isolated environment, pinned dependencies, language-ID QC module, minimal data layer, synthetic tests | researcher approval 2026-11-24 | **COMPLETE** (2026-11-24) | `.venv-v2/` (untracked), `env/`, `scripts/v2_data/` |
| V2-P1-1A.1 | 1 | Isolated V2 environment `.venv-v2/` (CPython 3.14.7); V1 environments unchanged | — | **COMPLETE** | `.venv-v2/`, `env/README_V2_ENVIRONMENT.md` |
| V2-P1-1A.2 | 1 | Pinned dependencies: trafilatura 2.2.0, langdetect 1.0.9, requests 2.34.2; Trafilatura chain pinned to V1 versions; `pip check` clean | 1A.1 | **COMPLETE** | `env/v2_requirements.in`, `env/v2_constraints_v1_extraction.txt`, `env/v2_requirements.lock.txt` |
| V2-P1-1A.3 | 1 | Language-identification QC module (QC flag only, never excludes; threshold not frozen) | 1A.2 | **COMPLETE** | `scripts/v2_data/v2_lang.py` |
| V2-P1-1A.4 | 1 | Minimal V2 data layer: schema validator, URL canonicalisation and IDs, exact/near-duplicate detection (thresholds not frozen), syndication groups from decisions, append-only writes, freeze manifests and reproducibility checks | 1A.2 | **COMPLETE** | `scripts/v2_data/v2_schema.py`, `v2_ids.py`, `v2_dedup.py`, `v2_manifest.py` |
| V2-P1-1A.5 | 1 | Synthetic tests (synthetic fixtures only): **43/43 PASS**, 0 failed, 0 skipped; reported line coverage **94.3%** (613/650 lines, standard-library `trace`) | 1A.3, 1A.4 | **COMPLETE** | `scripts/v2_data/tests/test_v2_data.py` |

**Status note (2026-11-24).**
- **Data:** no real V2 research data has been collected.
- **Phases:** no V2 phase is complete. Phase 1A is a milestone within Phase 1, and Phase 1 overall remains
  **IN PROGRESS**.
- **T1:** the GDELT audit and its summary are recorded above only after verification. The audit outputs were hashed
  before and after the summary run and are unchanged.

**Status note (2026-11-24, later; appended; earlier notes kept as history).**
- **Pre-collection (Step 1):**
  - Media Cloud terms read (effective 2023-05-16; permits academic research use within API limits).
  - Internet Archive terms not verifiable by script; the archive fallback is gated on a researcher check.
  - Short-text dedup fix applied and v2_schema `retrieval_attempts` added; **50/50 tests pass**.
- **V2 Phase 1 collection (IN PROGRESS):**
  - Batch 0 query plan complete; per-event query choices in `reports/v2_execution/phase1_collection_20261124/QUERY_CHOICES.json`.
  - Discovery complete and checkpointed for **9/10 events**; E002 still paging.
  - Interim snapshot (11:24 UTC): 3,737 stories; 3,700 unique articles; 336 outlets.
  - Registry, publisher retrieval, QC, screening, dedup and the frame are still to come.
- **Execution protocol:** `reports/research_planning/V2_REMAINING_PHASES_MASTER_EXECUTION_PROTOCOL.md`. Its §10 is
  now the primary milestone checklist; new work uses those milestone IDs.
- **Comprehensive project report** (V1 results + V2 interim + new exploratory RS analyses):
  `reports/project_report_20261124/` (.md / .docx / .pdf).
- **Phase status unchanged:** V2 Phase 1 IN PROGRESS; Phases 2–6 PLANNED or NOT YET EXECUTABLE. No V2 phase is
  complete.
- **Tracker correction:** row S-3 ("3 annotators") is superseded by Addendum A1: one annotator, no recruitment.
