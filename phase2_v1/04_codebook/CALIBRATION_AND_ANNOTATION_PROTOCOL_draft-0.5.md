# Calibration and Annotation Protocol — draft-0.5

**Applies to:** codebook `draft-0.5` (`PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md`). **Status:** procedure
defined; **not yet executed.** Supersedes `phase2_v1/02_finalization/run_C_01/CALIBRATION_PROTOCOL.md`
and the threshold section (§6–7) of `run_C_01/RELIABILITY_STUDY_DESIGN.md`; both files are kept unchanged.
The rest of `RELIABILITY_STUDY_DESIGN.md` (sampling procedure, sample-size procedure, data format) still
applies, with the changes below.

## 1. Stages (kept distinct)

| Stage | Purpose | Discussion allowed | Counts toward reliability |
|---|---|---|---|
| Stage 1 pilot (done, 40 items) | Preliminary feasibility check on draft-0.4 fields | — | **No.** Preliminary findings only; its 40 units are excluded from reliability and final validation |
| Training | Teach the codebook | Yes | No |
| Calibration (≤ 3 rounds) | Find ambiguities; apply F drop rule and quotation fallback | After each round closes | No |
| Main annotation / reliability round | Measure reliability of the frozen codebook | No, until all scores are submitted | **Yes** |
| Adjudication | Produce analysis labels | Yes, documented | No (α is never recomputed on adjudicated scores) |
| Headline-variation sub-study | S_head and D across headline variants of one unit | No | Separate analysis only |

## 2. What annotators receive and what is hidden

| Annotators receive | Hidden from annotators |
|---|---|
| Codebook Part A only | Codebook Part B, study hypotheses, veracity labels |
| Item ID, headline and body of the representative copy | Record IDs, canonical-unit IDs, event IDs, URL, publisher where removable without changing the text |
| Blank annotation workbook (one evidence field per construct) | v0 AI-assisted labels and rationales; other annotators' scores |
| Self-declaration form | Which stratum (random/enriched) an item belongs to |

Item order is randomised per annotator with a recorded seed.

**Outlet names and branding (A1, A2; researcher decision 2026-11-22).** Source texts are shown verbatim; outlet
names inside the text are not masked, and the affected units are listed in the confidential build report.
Outlet branding at the end of the headline (Part B §2 definition) is stripped. Annotators are told to ignore who
published an article. **Sensitivity analysis (pre-specified):** for each calibration round and for RELIABILITY, α
per primary construct and the score distributions are reported separately for units with and without an outlet
mention; this is descriptive only, and no unit is excluded on this basis.

## 3. Annotation workbook layout

One row per item. Columns: `item_id`, `headline`, `body`, then for each construct a value, an evidence
field and (S only) a quotation flag:
`S_head`, `S_head_evidence`, `S_head_quote_affected`, `S_body`, `S_body_evidence`,
`S_body_quote_affected`, `D`, `D_evidence`, `F1`, `F1_rationale`, `F2`, `F2_evidence`, `F3`,
`F3_evidence`, `F4`, `F4_evidence`, `F5`, `F5_rationale`, `insufficient_evidence_codes`, `rationale`,
`notes`, `minutes` (timed per item). Returned workbooks are converted to the long format
`templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv` by script.

**Entry format (C01, C04; researcher decision 2026-11-22; no change to codebook rules).** `rationale` holds one
sentence per construct that requires a rationale under Part A §8 (S_head, S_body, D, F2–F4), each beginning with
the construct name and a colon, separated by semicolons: `D: …; S_body: …`. A required construct without its
labelled sentence counts as a missing rationale. F1 and F5 rationales stay in `F1_rationale` and `F5_rationale`.
If S_head or S_body is left blank with a code, its `quote_affected` stays empty.

## 4. Training

1. Annotators read codebook Part A.
2. A 60–90 minute session walks through each construct with HYPOTHETICAL examples, then designated
   training units.
3. Annotators score 10 training units together, with open discussion (the only stage where discussion of
   items is allowed before scoring).
4. Each annotator scores the remaining training units alone; the group reviews them.
5. Pilot items may be used in training discussion, never as anchor answers.

## 5. Calibration rounds

1. **Sample.** Fresh units from the finalised sampling frame assigned to CALIBRATION, `ELIGIBLE`,
   stratified by event, fixed recorded seed; disjoint from training, reliability and final-validation
   units (checked by script). The 40 pilot units are never used for reliability or final validation.
   **Round structure (E1, researcher decision 2026-11-22):** round 1 uses all 40 CALIBRATION units. Each later
   round uses 20 fresh units drawn from units that are `ELIGIBLE`, unallocated, not pilot units and not used in an
   earlier round; the 20 are apportioned across events in proportion to that pool (largest remainder), and within
   an event units are taken in ascending `rank_key`. The draw is recorded as a frame amendment. The researcher-only
   pilot unit list (`07_annotation_package_PREP/CONFIDENTIAL/PILOT_EXCLUSION_UNITS_RESEARCHER_ONLY.csv`) is
   always passed to the packet builder (C17).
2. **Independent scoring** in the workbook, with `ai_tools_used = NONE`, no contact about items until the
   round closes.
3. **After each round:**
   - compute α per construct with bootstrap CI, per-category agreement and confusion matrices;
   - count **missing required evidence spans** per annotator (codebook Part A §8) as calibration errors;
   - discuss every disagreement of ≥ 2 points, every blank-vs-score disagreement, and a random sample of
     1-point disagreements; log original scores, the cause (codebook ambiguity / annotator error / text
     problem) and the resolution.
4. **Final calibration round decisions** (codebook Part B §5), applied mechanically:
   - **F drop rule:** keep an F item only if α ≥ 0.667; unestimable α = failed; drop F if fewer than two of
     F2–F4 remain.
   - **Quotation fallback:** if S_head or S_body has α < 0.667 and ≥ one third of its disagreements involve
     an item with `quote_affected = YES` from at least one annotator, switch to outlet voice only.
   - Record the outcome of each rule with its numbers.
5. **Codebook revision:** ambiguities become numbered change requests; accepted changes create a new
   version with a change-history entry; anchors may be added from calibration units only; a new round uses
   fresh units. At most 3 rounds.
   **Anchors (E3, researcher decision 2026-11-22):** no researcher-scored real anchors before round 1 (round 1
   uses the HYPOTHETICAL examples only). After a round closes, real anchors may be added only from disagreement
   cases discussed and agreed in the round review; they apply from the next round.

## 5a. Rare-category enrichment (RB-04, 2026-11-21)

If an enrichment sample is drawn: v0 AI-assisted labels may only **suggest** candidates; every candidate is
screened by a human before inclusion; AI labels are not the sole discovery method (a non-AI search of the
eligible frame is also used); the enriched sample is analysed separately from the random sample. AI labels
are never used as reference labels, anchors, training targets, validation labels or converted scores
(`phase2_v1/05_run_B_decisions/RB-04_AI_ASSISTED_LABEL_USE_POLICY.md`).

## 6. Sample size and D collapse threshold

After the final calibration round, before any main-round data are collected:
1. estimate category prevalences and α with CI from calibration data;
2. project the main-sample size needed for rule A2 (point α ≥ 0.800 and CI lower bound ≥ 0.667), confirmed
   by bootstrap resampling of calibration data;
3. run the power simulation that sets **N** for the D collapse rule; if it cannot be run, N = 20 is used and
   reported as **provisional, not empirically justified**;
4. record the calculation, the size and N with a date.

## 7. Codebook freeze

The codebook version is frozen (version and date recorded) before the main round. Reliability is computed
only within that frozen version.

## 8. Main annotation round and reliability

- Fully crossed: every annotator scores every reliability unit. Minimum 2 external annotators, preferably 3.
- Reliability is computed on **pre-adjudication** scores of the **random** reliability sample with
  `scripts/phase2_draft05/tools/alpha_draft05.py` (refuses input not marked `INDEPENDENT_HUMAN_BLIND`; validated
  against Krippendorff 2011; F1, researcher decision 2026-11-22). The earlier
  `scripts/phase2_v1_runC_krippendorff_alpha.py` is kept unchanged as history.
  Enriched items are analysed separately.
- Pass/fail uses rule A2 for S_head, S_body and D; F items retained after calibration are judged the same
  way and used descriptively only if they meet only the 0.667 floor.
- Missing values: blanks are missing in α; scorability agreement is reported separately (nominal α).

## 9. Adjudication

After all main-round scores are submitted: disagreements are adjudicated by a third annotator or by the
researcher where the researcher is blind to the item; the method is recorded per item. Adjudicated labels
are stored separately from the original annotations, with provenance.

## 10. Submission, timing and self-declaration

- Annotators return the workbook unchanged in structure, saved in the spreadsheet program they used.
- `minutes` is the time actually spent on the item, recorded as it is spent.
- With each returned workbook, each annotator signs the self-declaration
  (`templates/ANNOTATOR_SELF_DECLARATION_draft-0.5.md`): device and program used, how time was recorded,
  no AI tools, no discussion of items with other annotators.
- Each return goes through a recorded intake check (file hash, structure, completeness) before use.
- **Researcher decisions 2026-11-22 (C03, D2, D3):** returns must be Excel Workbooks (`.xlsx`); any other format
  is refused. A return with invalid values is NOT_ACCEPTED: the annotator corrects only the flagged cells, before
  any results are shared; the original is preserved unchanged and hashed; the correction is a new, logged version,
  and a change to any cell that was not flagged makes the correction NOT_ACCEPTED. Intake records the saving
  program and file timestamps as descriptive provenance evidence; these never by themselves decide acceptance,
  and person-name fields of the file are not recorded.

## 11. Annotator qualification

An annotator may enter the main round only if they completed training and at least one calibration round
with all items scored; used the codebook correctly in spot checks; have not seen the v0 AI-assisted labels;
and signed the self-declaration. The researcher is not a reliability annotator for units they have already
seen with labels.

## 12. Changes to instructions

Any change to annotation instructions after a round has started is recorded with date and reason in
`CODEBOOK_CHANGE_HISTORY.md` and applies only from the next round.
