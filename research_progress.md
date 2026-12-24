# Research Progress

**Last updated:** 3 December 2026.

**Previous version:** 9 October 2026, kept in git history.

## Where the project stands

| Version | What it is | Status |
|---|---|---|
| **V1** | the completed pilot | Phases 1–3 complete; Phases 4–6 are exploratory prototypes. **Frozen and protected.** |
| **V2** | the redesigned six-phase programme | **Phase 1 (Data) in progress.** Phases 2–6 not started |

The six phases are:
1. data;
2. annotation and reliability;
3. statistical analysis;
4. ABS (Attention-Bias Score);
5. RS (Reason Score);
6. hypothesis testing and experiments.

## Research question
Do journalistic presentation features help explain the confident (low-entropy) mistakes that entropy-based test-time
adaptation lets through? The features are:
- **S** = sensationalism;
- **D** = headline–body misalignment;
- **F** = framing intensity, which is secondary.

## V1 pilot: completed
- **Data:** 10-event pilot. The frozen dataset has **759 records** (733 eligible) and SHA-256 `3f9c81f0…22513b7`.
  GDELT retrieval caps truncated most large events.
- **Labels:** S, F and D are **AI-assisted, researcher-approved labels**, not independent human annotation.
  - The A1/A2 human pilot agreement is preliminary.
  - Calibration Round 1 (A3/A4) is provisional and not usable as reliability evidence.
- **Statistics:** Phase 3 is complete. **Key finding:** syndicated copies inflate event effects. The S event effect
  falls from η²_H 0.232 to 0.043 when each identical article body is counted once, while F does not decline (0.154 →
  0.174). No confidence interval exists yet for these changes.
- **ABS (Phase 4):** an experimental prototype.
  - Cross-validated macro-F1: S 0.33, F 0.43, D 0.26.
  - It fails on held-out events.
  - Against Webis-Clickbait-17 human ratings, ρ ≤ 0.093.
- **RS (Phase 5):** 10 automatic features over 548 input groups; feature-only, not validated.
- **Phase 6:** exploratory analyses only.

## V2 Phase 1: in progress (checkpoint B33)
- **Collection:** Media Cloud discovery for 10 events.

  | Measure | Count |
  |---|---:|
  | Discovery hits | 5,690 |
  | Unique articles | 5,653 |
  | Articles with text (publisher, plus a restricted archive fallback for technical failures only) | 4,675 |
  | Waiting for relevance screening | **4,071** |
  | Excluded automatically | 566 |
  | No usable text | 984 |
  | Teasers | 32 |
- **Quality control:**
  - every change is append-only, with backups and checkpoints;
  - 65 soft-block pages were recovered through the archive (64 recovered);
  - 8 records were corrected (Commands 7–9).
- **Screening protocol SP-v1:** relevance criteria, 10 event scope cards and a screener guide. Status: **draft, not
  frozen**.
- **Blinded screening tool:** built. It hides outlet, URL, dates and duplicate status.
- **Near-duplicates:** 23,699 candidate pairs; an **80-pair review sheet is waiting for the researcher's labels**.
- **Tests:** 61 data-layer, 35 screening and 6 archive-fallback tests, all passing.

## Plan amendment AM1 (registered 27 November 2026)
- **Two parallel V2 tracks:**
  - **measurement:** the news corpus, leading to screening, codebook v0.7, pilot and stability checks;
  - **experiment:** a public veracity benchmark, leading to a classifier, an entropy-based TTA baseline and confident
    errors.
- **Key rule:** human labelling of confident errors waits for frozen codebook v0.7.
- **Annotation:** single annotator, unless a second coder commits to full independent blind coding (undecided).

## Paper A (conference track)
- **Working target:** ICWSM 2027, 15 January 2027 round. Full paper or poster is to be decided.
- **Topic:** how deduplication changes V1 event effects, by measure; plus lessons on collection reliability.
- **Done:**
  - claims sheet (week 1);
  - analysis plan, with amendments A1 and A2, all hashed (week 2);
  - analysis script written: `scripts/paper_a/paper_a_dedup_contrast_20261127.py`.
- **Not yet run:** the analysis script.

## Next steps
1. **Researcher:** label the 80 near-duplicate pairs; review the 10 scope cards; approve SP-v1.
2. **Paper A:** run the script with `--dry-run`, then the full run; then draft the paper.
3. **V2 Phase 1:** set the near-duplicate thresholds and syndication groups; freeze SP-v1 and the dataset; draw a
   seeded sample; run blinded screening and an intra-rater re-screen.
4. **Experiment track:** a data-only audit of the benchmark datasets (licences, article-level labels, text
   availability, splits).
5. **Codebook:** draft-0.5 → v0.6 → v0.7 freeze, then the single-annotator pilot.

## Open decisions
- Second annotator: yes or no.
- Annotation hours budget.
- GPU access.
- Private use of licence-unknown pilot datasets.

## Important
- **Not yet shown:** that presentation features explain entropy's errors; that ABS or RS are valid measures; that
  reliability-aware selection improves test-time adaptation. These are hypotheses.
- **V1 labels are AI-assisted.** They are never described as human annotation.
- **Single-annotator consistency** is reported as intra-rater stability, never as inter-rater reliability.
