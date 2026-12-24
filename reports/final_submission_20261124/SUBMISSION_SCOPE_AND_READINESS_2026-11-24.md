# Submission Scope and Readiness (2026-11-24)

Companion to `BEYOND_ENTROPY_FINAL_REPORT_2026-11-24.md`. The scope below is the researcher-side recommendation. Items
marked **[SUPERVISOR]** need approval (Recovery Research Design §K, step 1).

## 1. Final research scope
**Stage 1: measurement and exploratory modelling study** of sensationalism (S), framing (F) and headline–body
misalignment (D) in a 759-article, nine-event pilot corpus. It addresses four questions:
1. human agreement on S, F and D;
2. robust description of the AI-assisted labels;
3. whether text-based proxies (ABS components) reproduce the labels and generalise across events;
4. exploratory relations between ABS outputs and RS surface features.

The entropy and test-time-adaptation hypotheses (Stage 2) are motivation and future work, not results.
**[SUPERVISOR]** Approval needed for the scope and the title.

## 2. Component classification
| Component | Decision | Reason |
|---|---|---|
| Corpus, eligibility, syndication clusters | KEEP | foundation of every result |
| S (S_head, S_body), D | KEEP | core constructs (Design §C) |
| Human agreement evidence (pilot, Calibration Round 1) | KEEP | answers RQ1; failures reported |
| Phase 3 event analysis with deduplication and effect-size CIs | KEEP | answers RQ2 |
| ABS components C1–C4 with leave-one-event-out and audit | KEEP | answers RQ3; negative result |
| F (framing) | REDUCE | secondary; only F1 reached the floor; drop rule pending |
| Phase 6 analyses | REDUCE | association, input ablation, error analysis only; exploratory |
| RS | REDUCE (feature prototype, descriptive) | no construct; score not defined |
| Calibration rounds 2–3, reliability round, adjudication | DEFER | need external annotators |
| ABS human validation (protocol v1 ready) | DEFER | needs reliable human labels |
| RS construct, codebook and labels | DEFER (or REMOVE) **[SUPERVISOR]** | Design §I recommends dropping RS |
| Stage 2 (veracity benchmark, entropy/TTA, P1–P5) | DEFER | needs new data |
| Engagement and cross-medium analyses | DEFER | no data |
| ABS composite score; component weight sensitivity | REMOVE | no theory or target; already not built |

## 3. Completed analyses (all executed and verified in the repository)
- **Corpus:** collection, quality control and freeze (hash `3f9c81f0…`).
- **A1/A2 pilot:** agreement recomputed independently, with two implementations.
- **A3/A4 Calibration Round 1:** α computed (provisional) and checked independently; disagreement inventory.
- **Phase 3:**
  - descriptive statistics;
  - Kruskal–Wallis and Mann–Whitney tests with Holm correction;
  - deduplication sensitivity;
  - η²_H with cluster and domain bootstrap CIs;
  - leave-one-domain-out (95 / 95 report numbers verified).
- **Phase 4:** ABS components with cross-validation, leave-one-event-out, a leakage audit and a feature audit
  (31 / 31 tests; rerun identical).
- **External check:** ABS C4 and C1 vs five-rater human judgments in Webis-Clickbait-17 (2,343 posts; ρ 0.04, 0.01,
  0.09; human α 0.30). See `EXTERNAL_HUMAN_ANNOTATED_DATASET_INVESTIGATION_2026-11-24.md`. No external dataset can
  replace the planned annotation.
- **Phase 5:** RS features (14 / 14 tests; rerun identical).
- **Phase 6:** associations, robustness checks, input ablation and error analysis (plan frozen before analysis; rerun
  identical).

## 4. External dependencies remaining
1. Two external annotators for the remaining calibration and reliability work (the existing A3 and A4, or replacements).
2. Annotator self-declarations (A3, A4).
3. Supervisor decisions:
   - scope and title;
   - RS and the ABS composite;
   - a reduced reliability sample (75 units recommended);
   - α_min use and the gate margins;
   - the ABS acceptance criteria;
   - the adjudication method;
   - the Phase 3 review questions.
4. A veracity benchmark (Stage 2) and new-event data (ABS generalisation).

## 5. Limitations that must be disclosed
All are stated in report §9:
- AI-assisted labels, researcher-approved, not human-verified; the researcher is non-blind on the corpus;
- pilot (unapproved codebook, enriched items, provenance discrepancy);
- calibration round provisional (self-declarations; researcher-reported provenance of one return);
- no reliability round, no codebook freeze, no adjudication;
- pilot corpus scope (nine events, GDELT, rare high categories, E004 empty);
- non-independence and event–outlet confounding;
- ABS trained and evaluated on AI labels, failing across events, with C3b structurally unable to model misalignment;
- RS has no theory;
- exploratory analyses with multiple comparisons.

## 6. Submission-readiness assessment
- **Ready to submit as a Stage 1 measurement and exploratory study.** The report is complete and internally
  consistent. Every number traces to a repository file (report Appendix A). Claims are limited to the evidence, and
  deferred work is labelled as such.
- **Not ready to claim:**
  - validated constructs;
  - inter-annotator reliability;
  - human-validated ABS or RS;
  - results about entropy-based pseudo-label selection.
- **Before submission, the researcher should:**
  1. obtain or record supervisor agreement on the scope and title;
  2. convert the Markdown report to the required format (Word or PDF), with Figures 1–2 embedded from
     `reports/final_evidence/task4_figures_v2/`;
  3. check any institution-specific formatting and reference-style requirements.
