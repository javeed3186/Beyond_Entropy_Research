# Run C Report — Phase 2 Final Consolidated Report

**PHASE 2 — COMPUTATIONAL RECOVERY COMPLETE, HUMAN VALIDATION PENDING** · 2026-11-21 · nothing committed

## A. What Phase 2 is now

A **759-record pilot corpus** with:
- verified provenance and two tested off-repo backups;
- a reproducible, provisional canonical-unit structure: 498 proposed units, 97 of them awaiting review;
- a complete, blind human-review package;
- an audited but **unvalidated** set of AI-assisted S/F/D labels;
- a proposed revised codebook, calibration protocol and reliability design, with a tested α tool.

It is **not** a human-annotated dataset, and nothing in it is reliability-validated.

## B. Final status and justification

See `PHASE2_FINALIZATION_STATUS.md`. All computational work is done and reproduces; every remaining step
requires researcher judgement or independent annotators. A higher status would claim evidence that does
not exist.

## C. Work completed (all runs)

| Stage | Result |
|---|---|
| Step 1 | v0 manifest (315 files); verified backups on D: and OneDrive |
| Step 2 | Unit table (759 records, 542 exact clusters), 191 candidate pairs, threshold consequences, blind pair sheet |
| Pair review | Round 1 (AI-summary-assisted, team; historical); round 2 (researcher, no AI; 59 pairs) |
| Step 3 | Read-only audit; connected components rejected; Strategy F recommended |
| Step 4 | Strategy F run 01 |
| Run A | Run 02 (length ratio diagnostic); 48 + 49 + 28 blind review items; review-pending dataset; sampling frame |
| Run B | Audit of all 759 labels; 22-item issues register |
| Run C | Codebook draft-0.4 (proposed); calibration protocol; reliability design; α tool; recovered Step 3 script; end-to-end validation; Phase 2 documentation |

## D. Files created in Run C

`phase2_v1/02_finalization/run_C_01/`:
- `RUN_C_REPORT.md`, `PHASE2_FINALIZATION_STATUS.md`, `CANONICAL_UNIT_METHODS.md`, `PHASE2_DATA_PROVENANCE.md`,
  `PHASE2_LIMITATIONS.md`, `PHASE2_COMPLETION_CHECKLIST.md`;
- `CODEBOOK_v0.4_PROPOSED.md`, `CALIBRATION_PROTOCOL.md`, `RELIABILITY_STUDY_DESIGN.md`;
- `templates/ANNOTATION_DATA_TEMPLATE.csv`;
- `validation/PHASE2_FINAL_VALIDATION_RESULTS.md`, `validation/protected_files_snapshot_before_run_C.sha256`;
- `RUN_C_OUTPUT_HASHES.sha256`.

Scripts: `scripts/phase2_v1_runC_krippendorff_alpha.py`, `scripts/phase2_v1_runC_final_validation.py`, and
`scripts/phase2_v1_step3_unit_audit_recovered.py` (an exact copy of the Step 3 audit script).

## E. Files preserved

The Phase 2 v0 dataset and all v0 files, Steps 1–4, both review rounds, Run A, Run B, Phase 3, Phase 4, all
earlier scripts and root files: 582 files hashed at the start of Run C, all unchanged.

## F. Validation results (actual)

`validation/PHASE2_FINAL_VALIDATION_RESULTS.md`: **34 of 34 checks passed.**
- Source hash unchanged.
- v0, Run A, Run B and run-02 manifests verify; both backup archives verify.
- **Every generator reproduces its stored outputs:** Step 2 (8 files), Step 3 (the audit report's figures),
  Step 4 (10 files), Run A run 02 (13 files) and package (14 files), Run B (6 files).
- All 5 output-producing generators refuse to overwrite.
- The α tool reproduces Krippendorff's published example in all four metrics, agrees with an independent
  formulation, and refuses AI-assisted input.
- All 759 IDs appear exactly once in every record-level output; source text, events and eligibility are
  preserved.
- All review decision fields are still blank.
- HEAD is unchanged, nothing is staged, and the only new files are Run C's.

## G. Canonical-unit findings

- 759 records → 542 exact clusters → **498 proposed units** (474 among included records).
- 26 multi-cluster merges (135 records); no complete-link conflicts; no chaining.
- Largest units: 80-record iHeart exact duplicate (E001); 20-record E008 AP merge.
- **Pending review: 97 units / 141 records.** 380 units are eligible for sampling now, 94 are pending
  and 24 are ineligible.
- Required reviews: 48 pairs, 49 text-quality items, 28 event-relevance items.
- Known problem records: laist 459–461 share a 26,421-character block of site content and contain no E006
  keyword; 22 records match no event keyword.

## H. Annotation audit (Run B)

- Labels are complete and well-formed: 0 malformed; every blank is explained.
- **0 human labels.** 389 are unapproved carried-forward drafts, 352 batch-accepted keyword-scan proposals,
  18 pending.
- **8 of 31 exact-duplicate clusters conflict (171 records), 6 with identical input.** The conflicts all
  originate in the AI draft; the cause can't be determined.
- Codebook versions conflict (0.3 / 0.2 / 0.1, and no 0.1 text exists). S is truth-dependent. The process
  contradicts the written protocol.

## I. Human work still required (priority order)

1. Complete the three Run A review workbooks (`run_A_01/HUMAN_REVIEW_GUIDE.md`).
2. Decide the codebook decision points DP-S1, S2, D1, F1, U1, E1, C1 and A1 (`CODEBOOK_v0.4_PROPOSED.md` §10).
3. Decide the Run B items: which calibration label set is authoritative; record 559; cluster 746/748.
4. Get supervisor approval of the revised scope, the α thresholds and the pre-registration.
5. Recruit at least two external blind annotators; settle ethics, consent and payment.
6. Then: training → calibration (≤ 3 rounds) → sample-size calculation → codebook freeze → reliability round.

## J. Reliability status

**Independent inter-annotator reliability is not established.** No reliability statistic has been computed
on any Phase 2 data, and none can be computed from existing materials. The α tool is ready and tested only
on Krippendorff's published example.

## K. Limitations

See `PHASE2_LIMITATIONS.md`. The decisive ones:
- no human annotation and no reliability;
- inconsistent AI labels;
- unvalidated constructs and thresholds;
- a non-random pilot corpus with tiny strata and E004 missing;
- a researcher who isn't blind to the pilot records.

## L. Readiness for the next research phase

**Phase 2 is not ready to support a substantive Phase 3 analysis.**
- Re-running Phase 3 now would only describe AI-assisted labels again. The earlier "S differs most by event"
  result already collapsed when duplicates were removed.
- Phase 3 should be redone only on **human-annotated, reliability-tested labels at the canonical-unit level**.
- Possible now: descriptive reporting of the corpus and of the units, explicitly labelled provisional.

## M. Final recommendation

The recovery has turned Phase 2 from an AI-labelled dataset with unclear provenance into a **transparent,
reproducible measurement-study setup**. The scientific bottleneck is now entirely human: the 125 review
decisions, the codebook decisions and, above all, independent annotators.
- **Without annotators**, the honest thesis contribution from Phase 2 is a documented pilot: corpus
  construction, duplicate structure, and an audit showing why the AI-assisted labels can't be used as
  measurements.
- **With two or more blind external annotators**, Stage 1 can proceed exactly as designed.

The next action is the review workbooks, followed by a supervisor meeting on scope, codebook decisions and
annotator recruitment.
