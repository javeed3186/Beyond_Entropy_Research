# Beyond Entropy: Reliability-Aware Sample Selection for Test-Time Fake News Detection

> **README rewritten 2026-11-26.** The previous version (2026-09-29) described an early Phase 1 in which Media Cloud
> was still being tested. That no longer matches the project. The old text is kept in git history and in
> `data/processed/_backups/readme_20261126/`.

## 1. Research question
Entropy-based test-time adaptation accepts confident pseudo-labels, and some of those are wrong. The project tests
whether **journalistic presentation features** explain part of what entropy misses:
- **S** = sensationalism;
- **D** = headline–body misalignment;
- **F** = framing intensity (secondary; to be dropped if it fails its reliability gate).

- **Primary question (Stage 2):** under a specified distribution shift, do independently and reliably measured
  presentation features explain pseudo-label errors among low-entropy predictions, beyond entropy and known
  confounders?
  - **RQ2a (diagnostic):** among predictions that entropy selection would accept, are human-measured S/F/D associated
    with error?
  - **RQ2b (interventional):** does S/F/D-informed filtering improve test-time adaptation over entropy-only
    selection? Attempted only if RQ2a is positive.
- **Measurement question (Stage 1):** can S, F and D be applied reliably by human annotators who are blind to AI
  labels and veracity?

**Source:** `Beyond Entropy — Recovery Research Design (Stage 1 Stage 2).md` §A. Nothing above is demonstrated yet.

## 2. Project structure: two versions, six phases
Phases:
1. Data collection and dataset preparation
2. Annotation and reliability
3. Statistical analysis
4. ABS (Attention-Bias Score)
5. RS (Reason Score)
6. Hypothesis testing and experiments

| | V1 (completed pilot; protected) | V2 (redesigned programme) |
|---|---|---|
| Phase 1 | 10-event pilot collection (GDELT + Media Cloud); GDELT results truncated by retrieval caps | **In progress.** Media Cloud discovery, publisher retrieval, restricted archive fallback, automated QC (details below) |
| Phase 2 | frozen 759-article dataset with **AI-assisted, researcher-approved** labels (not independent human annotation); Stage 1 pilot α (A1/A2, preliminary); Calibration Round 1 (A3/A4) provisional, not usable as reliability evidence | not started; single annotator (the researcher) |
| Phase 3 | complete: descriptive and inferential analysis with deduplication sensitivity (`Phase3_Analysis/`) | not started |
| Phases 4–6 | ABS an experimental prototype; RS a feature-only prototype; Phase 6 exploratory. None validated against independent human labels (`reports/PHASES_4_5_6_COMPLETION_REPORT_2026-11-23.md`) | not started |

**V1 reproduction:** `REPRODUCE.md`. The frozen V1 dataset is
`Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` (SHA-256
`3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7`).

## 3. V2 Phase 1: current state (checkpoint B33, 2026-11-25)

**Registry:**

| Measure | Count |
|---|---:|
| Events (`event_list.csv`; window = anchor date to anchor + 6 days) | 10 |
| Discovery hits / unique articles | 5,690 / 5,653 |
| Awaiting relevance screening (passed automated QC) | 4,071 |
| Excluded by automated QC (non-English, non-article, press release) | 566 |
| No usable text (robots, HTTP errors, no archive, paywall, wrong page, unreadable) | 984 |
| Teaser only | 32 |

**Done:**
- screening protocol decisions D-A to D-G approved;
- **SP-v1** drafted (`scripts/v2_screening/protocol/SP-v1/`, not frozen);
- a blinded screening tool with tests;
- near-duplicate candidates generated, and an 80-pair review sheet prepared.

**Waiting on the researcher:**
- labelling the 80 pairs;
- reviewing the scope cards;
- approving SP-v1.

**Then:**
1. near-duplicate thresholds and syndication groups;
2. the frame freeze;
3. a seeded sample;
4. blinded relevance screening;
5. an intra-rater re-screen.

**Latest reports:** `reports/v2_execution/`, `reports/phase1_decision_session/`, `reports/post_fallback_qc_20261124/`.

## 4. Repository map
| Path | Content |
|---|---|
| `scripts/v2_data/` | V2 data layer: canonical URLs and IDs, schema and validator (append-only, QC state machine), exact and near-duplicate detection, manifests, language QC |
| `scripts/v2_phase1/` | V2 collection, archive fallback, verification, record corrections, dedup review |
| `scripts/v2_screening/` | blinded local screening tool; SP-v1 protocol bundle |
| `data/processed/` | collected data (git-ignored; contains publisher text) |
| `reports/` | all reports; `reports/research_planning/` holds the V2 planning framework |
| `Phase2_Final/`, `phase2_v1/`, `stage1_pilot_reliability/`, `Phase3_Analysis/`, `models/` | **V1 material (protected)** |
| `env/` | V2 environment specification |
| Root `*.py` scripts | V1-era collection and analysis scripts, kept for provenance |

## 5. Environments
| Environment | Used for |
|---|---|
| `.venv-v2` (CPython 3.14.7; see `env/README_V2_ENVIRONMENT.md`) | V2 collection, QC, data-layer tests |
| `.venv` | screening tool, Excel outputs, figures |

Run scripts from the repository root with `python -I -B`.

**Tests:**
- `.venv/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_screening/tests`
- `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_data/tests`
- `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_phase1/tests`

## 6. Integrity rules
- V1 material is never modified. Data changes are append-only, with backups and checkpoints.
- AI-generated labels are never treated as ground truth or described as human annotation.
- Archive retrieval is used only for technical failures. It never bypasses paywalls, robots.txt or access controls.
- Relevance screening is blinded: outlet, URL, dates and duplicate status are hidden from the screener.
- Intra-rater consistency (single annotator) is reported as such, never as inter-rater reliability.

**Not yet demonstrated:**
- that presentation features explain entropy's errors;
- that ABS or RS are valid measures;
- that reliability-aware selection improves test-time adaptation.
