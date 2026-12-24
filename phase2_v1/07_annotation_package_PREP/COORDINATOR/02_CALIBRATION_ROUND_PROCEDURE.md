# Calibration Round Procedure (protocol §5, §5a; codebook Part B §5)

**Status:** procedure defined, not yet executed. The frame is finalised (v1, 2026-11-22, AMD-013) (calibration
units are "fresh units from the finalised sampling frame assigned to CALIBRATION, ELIGIBLE, stratified by event,
fixed recorded seed; disjoint from training, reliability and final-validation units (checked by script). The 40
pilot units are never used for reliability or final validation.").

## For each round (at most 3)

1. **Sample** (E1, researcher decision 2026-11-22) — round 1 uses all 40 CALIBRATION units; each later round uses
   20 fresh units drawn by the pre-specified rule in protocol §5.1 (ELIGIBLE, unallocated, not pilot, not used
   before; apportioned by event; ascending `rank_key`), recorded as a frame amendment. The researcher-only pilot
   list is always passed to the builder (C17). Disjointness checked by script.
2. **Independent scoring** — each annotator alone, `ai_tools_used = NONE`, no contact about items until the round
   closes. Item order randomised per annotator (seed recorded).
3. **Intake** — every return through `06_INTAKE_CHECKLIST.md`.
4. **After the round closes** (protocol §5.3):
   - α per construct with bootstrap CI, per-category agreement and confusion matrices;
   - count missing required evidence spans per annotator (Part A §8) as calibration errors;
   - discuss **every** disagreement of ≥ 2 points, **every** blank-vs-score disagreement, and a **random sample**
     of 1-point disagreements; log original scores, cause (codebook ambiguity / annotator error / text problem)
     and resolution in `04_DISAGREEMENT_LOG_TEMPLATE.csv`.
5. **Codebook revision** (§5.5) — ambiguities become numbered change requests; accepted changes create a new
   version with a change-history entry; anchors may be added from calibration units only; a new round uses
   fresh units.
   **Anchors (E3):** none before round 1; after a round closes, only from disagreement cases discussed and
   agreed in the round review, applying from the next round.

## Final calibration round decisions (applied mechanically, §5.4)

- **F drop rule:** keep an F item only if α ≥ 0.667; unestimable α = failed; drop F entirely if fewer than two of
  F2–F4 remain.
- **Quotation fallback:** if S_head or S_body has α < 0.667 and ≥ one third of its disagreements involve an item
  with `quote_affected = YES` from at least one annotator, switch that construct to outlet voice only.
- Record the outcome of each rule with its numbers.

## Rare-category enrichment (only if used; RB-04, §5a)

AI-assisted labels may only **suggest** candidates; every candidate is screened by a human; a non-AI search is also
used; the enriched sample is analysed separately. AI labels are never reference labels, anchors, training targets,
validation labels or converted scores.

## Qualification for the main round (§11)

Completed training and at least one calibration round with all items scored; used the codebook correctly in spot
checks; has not seen the v0 AI-assisted labels; signed the self-declaration.
