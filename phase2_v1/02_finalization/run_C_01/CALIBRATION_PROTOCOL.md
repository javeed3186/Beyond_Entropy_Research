# Annotator Calibration Protocol (PROPOSED — NOT EXECUTED)

**Status: proposed procedure. None of these steps has been carried out.** It applies to codebook
`draft-0.4` after its decision points are approved (`CODEBOOK_v0.4_PROPOSED.md` §10).

## 1. Training procedure

1. Annotators read the codebook Part A only. Part B and the study hypotheses are withheld.
2. A 60–90 minute session led by the researcher walks through each construct, with HYPOTHETICAL examples
   first, then designated **training units** (Run A frame, `exploratory_set = TRAINING` once finalized).
3. Annotators score 10 training units together with open discussion. Discussion is allowed **only** in
   training.
4. Each annotator then scores the remaining training units alone, and the group reviews them.

## 2. Calibration sample selection

- Calibration units come from the Run A sampling frame, from units that are `ELIGIBLE` and assigned to
  CALIBRATION, stratified by event (fixed seed, recorded).
- They must be disjoint from reliability and final-validation units (checked by script before use).
- Previously seen material (the 27 calibration records and the 59 reviewed pairs) may be used as **training**
  material for external annotators, but not as reliability items.

## 3. Independent annotation

Each annotator scores every calibration unit alone, in the annotation template, with `ai_tools_used = NONE`.
No contact with other annotators about items until the round is closed.

## 4. Blind annotation

| Hidden from annotators | Why |
|---|---|
| v0 AI-assisted labels and rationales | Prevents anchoring on unvalidated labels |
| Other annotators' scores | Independence |
| Veracity labels and Stage 2 hypotheses | Prevents annotation contamination |
| Publisher name and URL, where removable without changing the text (decision required) | The codebook forbids inference from publisher |

Item order is randomized per annotator with a recorded seed.

## 5. Discussion and adjudication

After each calibration round closes:
1. Compute agreement per construct (α with bootstrap CI; per-category agreement; confusion matrices).
2. Discuss **every disagreement of ≥ 2 points and every blank-vs-score disagreement**, plus a random sample
   of 1-point disagreements.
3. Record each discussed item: original scores, the reason for disagreement (codebook ambiguity /
   annotator error / text problem), and the resolution.
4. Adjudicated scores are stored **separately**. Reliability is never recomputed on adjudicated scores.

## 6. Codebook revision

- Ambiguities found in discussion become numbered change requests.
- Approved changes produce a new codebook version (`draft-0.5`, …) with a change log.
- Anchor examples may be added from calibration items only.
- A new calibration round uses **fresh** calibration units.
- Stop rule: at most 3 calibration rounds. A construct that still fails its gate is revised in definition
  or dropped. Thresholds are never lowered after seeing results.

## 7. Codebook freeze and final validation sample

- The codebook is frozen (version and date recorded and committed) before the reliability round.
- The reliability round uses the pre-registered reliability sample (`RELIABILITY_STUDY_DESIGN.md`).
- A separate final-validation sample, disjoint from all previous sets, is reserved for checking the
  frozen instrument and, later, any automated proxy.

## 8. Reliability calculation procedure

Krippendorff's α, computed with `scripts/phase2_v1_runC_krippendorff_alpha.py`. The script was self-tested
against Krippendorff's published example and refuses input not marked `INDEPENDENT_HUMAN_BLIND`. It is
run on **pre-adjudication** scores only. Details in `RELIABILITY_STUDY_DESIGN.md`.

## 9. Handling disagreement

| Situation | Handling |
|---|---|
| Disagreement in calibration | Discussed, logged, may change the codebook |
| Disagreement in reliability round | Not discussed until all scores are submitted; never changes reliability |
| Analysis labels after reliability round | Adjudicated by a third annotator or the researcher (if blind to the item); method recorded |
| Systematic disagreement in one construct | Gate decision (revise / drop), not ad-hoc fixes |

## 10. Annotator qualification criteria

An annotator may enter the reliability round only if they:
1. completed training;
2. completed at least one calibration round with all items scored;
3. used the codebook correctly in spot checks (no veracity-based judgements; blanks coded correctly);
4. have not seen the v0 AI-assisted labels for any pilot record;
5. confirm in writing that no AI tool was used.

Qualification is recorded per annotator. Unblinded annotators (including the researcher, for pilot records)
are excluded from the reliability round.
