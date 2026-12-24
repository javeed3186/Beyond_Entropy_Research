# RB-04 — Permitted use of the v0 AI-assisted labels

**Decision (research team, 2026-11-21): Option B.**

Applies to the S/F/D labels in the Phase 2 v0 dataset
(`Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`, columns `final_S`, `final_F`,
`final_D` and their predecessors). These labels are AI-assisted and unvalidated (Run B audit: 0 of 759
human; 8 of 31 identical-body clusters with conflicting labels).

## Permitted

1. **Descriptive reporting** of the v0 dataset and its history.
2. **Candidate suggestions for rare-category enrichment**, under all of these conditions:
   - every candidate undergoes **human screening** before inclusion;
   - AI labels are **not the sole candidate-discovery method**: a non-AI search (for example human review
     of headlines or text within the eligible frame) is also used;
   - the enriched sample is **analysed separately** from the random sample and never pooled silently.

## Prohibited

AI-assisted labels may **not** be used as human-annotation reference labels, gold standards, anchor
examples, annotator training targets, validation labels, or converted scores on the draft-0.5 scales.

## Reporting rule for Phase 3 and Phase 4

Phase 3 and Phase 4 results that use these labels must be described explicitly as **results involving
AI-assisted labels**, not as validated human measurements of sensationalism, framing or headline–body
misalignment (historical field `structural_distortion`).

## Phase 4 training targets: not decided here

This Phase 2 decision does **not** authorise the use of AI-assisted labels as Phase 4 model training
targets. Whether Phase 4 may use them as exploratory targets is a **separate Phase 4 design decision**
(ledger item `P4-01`). No Phase 4 file is changed by this decision.

## Relation to other decisions

Consistent with codebook draft-0.5 Part B §1 (AI labels never a reference, anchor or training target for
annotation; never converted), RB-01 (v0 kept unchanged as historical label of record) and the calibration
and annotation protocol draft-0.5 (enriched items analysed separately).
