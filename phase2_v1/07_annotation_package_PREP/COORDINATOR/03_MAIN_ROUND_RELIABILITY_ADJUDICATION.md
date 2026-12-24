# Main Round, Reliability and Adjudication (protocol §6–§9; codebook Part B §5)

## Before the main round (§6, §7)

1. From calibration data: category prevalences and α with CI.
2. Project the main-sample size needed for rule A2, confirmed by bootstrap resampling of calibration data.
3. Run the power simulation that sets **N** for the D collapse rule; if it cannot be run, N = 20 is used and
   reported as **provisional, not empirically justified**.
4. Record calculation, size and N with a date.
5. **Freeze the codebook** (version and date recorded). Reliability is computed only within the frozen version.

## Main round (§8)

- Fully crossed: every annotator scores every reliability unit. Minimum 2 external annotators, preferably 3.
- Independent; no discussion until all scores are submitted.
- Reliability is computed on **pre-adjudication** scores of the **random** reliability sample with
  `scripts/phase2_draft05/tools/alpha_draft05.py` (it refuses input not marked `INDEPENDENT_HUMAN_BLIND`; protocol §8
  as amended 2026-11-22, F1). The earlier `scripts/phase2_v1_runC_krippendorff_alpha.py` is kept as history.
  Enriched items are analysed separately.
- **Pass/fail (rule A2)** for S_head, S_body and D: Krippendorff's α (ordinal) point estimate ≥ 0.800 **and**
  95% bootstrap CI lower bound ≥ 0.667. Thresholds are not lowered after results are seen. Retained F items are
  judged the same way and used descriptively only if they meet only the 0.667 floor.
- Missing values: blanks are missing in α; scorability agreement is reported separately (nominal α).

## Adjudication (§9)

- Only after all main-round scores are submitted.
- Disagreements adjudicated by a third annotator, or by the researcher where the researcher is blind to the item;
  the method is recorded per item (`05_ADJUDICATION_LOG_TEMPLATE.csv`).
- Adjudicated labels are stored **separately** from the original annotations, with provenance.
  **α is never recomputed on adjudicated scores.**

## Final validation

FINAL_VALIDATION units are not used for training, calibration or anchors. Their use follows the research design
after the codebook is frozen; the 40 pilot units are excluded (DP-C1).
