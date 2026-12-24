# Phase 2 Finalization Status

## Status decision

**PHASE 2 — COMPUTATIONAL RECOVERY COMPLETE, HUMAN VALIDATION PENDING**

Why this status and not a stronger one:
- "Provisionally complete" requires the researcher's canonical-unit, text-quality and event-relevance
  decisions. All three review workbooks are blank.
- "Fully validated" requires independent human annotation, reliability, adjudication and validation.
  None has occurred.
- "Computational recovery complete" is supported: every computational, audit, documentation and
  review-preparation task is done, and the full script lineage reproduces (34/34 final checks).

## Completed

- Preservation: v0 manifest; two verified off-repo backups.
- Canonical units: unit table and similarity evidence (Step 2); human threshold review (round 2); read-only
  audit (Step 3, now reproducible); Strategy F run 01 (Step 4) and run 02 with your length-ratio decision
  (Run A).
- Human-review package: 48 pair items, 49 text-quality items, 28 event-relevance items; a review-pending
  dataset; a sampling frame (Run A).
- Annotation audit of all 759 labels (Run B).
- Proposed codebook draft-0.4, calibration protocol, reliability study design, a tested α tool, and
  end-to-end validation (Run C).

## Unresolved

| Unresolved item | Type |
|---|---|
| 125 review items (48 + 49 + 28) | Researcher judgement |
| Calibration label set, record 559, cluster 746/748 | Researcher judgement |
| 8 codebook decision points | Researcher / supervisor |
| α thresholds, sample sizes, pre-registration | Researcher / supervisor (sizes need calibration data) |
| Annotator recruitment, ethics, funding | Outside repository |
| Independent annotation and reliability | Needs annotators |

## Which decisions are computational and which need the researcher

| Computational (done; reproducible; provisional) | Requires researcher judgement |
|---|---|
| Exact-duplicate clusters, similarity values, boilerplate detection, flags | Whether two texts are the same article |
| Proposed units (Strategy F run 02) | Whether a flagged text is usable |
| Label completeness, provenance classes, duplicate conflicts | Whether a record belongs to its event |
| Sampling frame and exploratory allocation | Codebook definitions; α thresholds; F kept or dropped |
| α tool (self-tested only) | Which calibration labels, if any, are authoritative |

## Where things are

`phase2_v1/00_provenance/` · `phase2_v1/01_units/` · `phase2_v1/02_finalization/run_A_01/` ·
`run_B_01/` · `run_C_01/`. Start with `run_C_01/RUN_C_REPORT.md`.
