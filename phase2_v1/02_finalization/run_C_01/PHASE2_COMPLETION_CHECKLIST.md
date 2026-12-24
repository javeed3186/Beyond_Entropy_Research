# Phase 2 Completion Checklist

Statuses: **COMPLETE** · **COMPLETE — PROVISIONAL** · **HUMAN ACTION REQUIRED** · **NOT COMPLETED** · **BLOCKED**.
Generating a file never by itself makes an item complete.

## A. Data preservation and provenance

| Item | Status | Evidence |
|---|---|---|
| v0 dataset preserved and hashed | COMPLETE | `00_provenance/`; SHA-256 unchanged in every run |
| Off-repo backups (D: + OneDrive), restore-tested | COMPLETE | Both archives verified in Run C |
| Phase 2 files under version control | NOT COMPLETED | 314 of 315 v0 files untracked; committing is the researcher's decision |
| Full script lineage reproducible | COMPLETE | Run C final validation: Steps 2–4, Run A, Run B all reproduce |

## B. Canonical units

| Item | Status | Evidence |
|---|---|---|
| Unit table, candidate pairs, threshold evidence | COMPLETE | `01_units/` |
| Near-duplicate threshold evidence reviewed by a human | COMPLETE — PROVISIONAL | Round 2, single researcher, 59 pairs |
| Methodology documented | COMPLETE — PROVISIONAL | `run_A_01/CANONICAL_UNIT_METHODS_PROVISIONAL.md` |
| Length-ratio decision implemented (run 02) | COMPLETE — PROVISIONAL | Researcher decision 2026-11-21 |
| Pair review (48) | HUMAN ACTION REQUIRED | `run_A_01/review_packets/01_PAIR_REVIEW_BLIND.xlsx` |
| Text-quality review (49) | HUMAN ACTION REQUIRED | `02_TEXT_QUALITY_REVIEW.xlsx` |
| Event-relevance review (28, incl. laist 459–461) | HUMAN ACTION REQUIRED | `03_EVENT_RELEVANCE_REVIEW.xlsx` |
| Researcher-approved canonical-unit dataset | NOT COMPLETED | Depends on the three reviews |

## C. Annotation

| Item | Status | Evidence |
|---|---|---|
| Audit of v0 labels, provenance, duplicates | COMPLETE | `run_B_01/` |
| Decisions on calibration label set, record 559, cluster 746/748 | HUMAN ACTION REQUIRED | Run B §9 |
| Revised codebook | COMPLETE — PROVISIONAL | `CODEBOOK_v0.4_PROPOSED.md`, 8 decision points open |
| Codebook decision points approved | HUMAN ACTION REQUIRED | Codebook §10 |
| Calibration protocol | COMPLETE — PROVISIONAL | `CALIBRATION_PROTOCOL.md` (not executed) |
| Independent annotators recruited | BLOCKED | Outside the repository; supervisor, funding and ethics |
| Training, calibration rounds | NOT COMPLETED | Need annotators |
| Independent human annotation | NOT COMPLETED | — |

## D. Reliability

| Item | Status | Evidence |
|---|---|---|
| Reliability study design | COMPLETE — PROVISIONAL | `RELIABILITY_STUDY_DESIGN.md` |
| α tool implemented and self-tested | COMPLETE | Reproduces Krippendorff's published example; refuses non-independent input |
| α thresholds fixed in advance | HUMAN ACTION REQUIRED | Supervisor decision |
| Sample-size calculation | BLOCKED | Requires calibration data |
| Inter-annotator reliability established | NOT COMPLETED | **Not established** |

## E. Governance

| Item | Status | Evidence |
|---|---|---|
| Supervisor approval of revised scope (ABS/RS removed; Stage 1 / Stage 2) | HUMAN ACTION REQUIRED | No record in repository |
| Pre-registration of gates and thresholds | NOT COMPLETED | — |
