# Paper A Analysis Plan: Amendment A1 (2026-11-27; written before any script is written or run)

**What it amends:** `PAPER_A_ANALYSIS_PLAN.md` (same folder), SHA-256
`37fb969613009b19c896401ec5a3bf1c260919a19d15de7afb4db0649bf9d8fd`. **The original plan is unchanged.** Where the two
conflict, this amendment governs.

**Authority:** Command [N+9]. **Status:** pre-specified. Nothing has been computed, and no analysis script exists.

**Name collision avoided:** "A1" here means **Paper A plan Amendment A1**. It is unrelated to Addendum A1 (single
annotator) and to plan amendment AM1.

---

## 1. Decision rule: replaces original §5, condition (b)

**"Measure-dependent distortion"** is claimed **only if**, at **both** exact hashing (L2) **and** Jaccard 0.6 (L2(0.6)):
- **(a)** the 95% percentile CI of **(L0 − L2)_S** excludes 0; **and**
- **(b)** for **each** of the five R1 features *j*, the 95% percentile CI of the **paired difference
  Δ_j = (L0 − L2)_S − (L0 − L2)_j** excludes 0.
  - Δ_j is computed **within the same bootstrap resamples**, with the same resampled clusters and the same
    representative draws.
  - The five R1 features: `attribution_verbs_per_1k_words`, `according_to_per_1k_words`,
    `quoted_spans_per_1k_words`, `attributed_sentence_share`, `named_attribution_sentence_share`.

**Rules that follow:**
- The CIs of (L0 − L2) for individual features are **descriptive only**.
- **"CI includes 0" is never reported as evidence of stability.**
- When a feature's change is not established, the wording is **"the change was not statistically established"**,
  never "stable".
- **Rationale (recorded):**
  - the original condition (b), "CI of (L0 − L2)_j includes 0", **rewarded wide intervals**: less precision made the
    claim easier;
  - η²_H is **truncated at 0** (max(0, ·)), so intervals near 0 are bounded and asymmetric;
  - a paired between-measure contrast tests the claim itself: S is distorted **more** than attribution.

**Sign, stated before computation:** condition (b) as worded is two-sided ("excludes 0").
- **If every Δ_j CI lies above 0:** S's deduplication change exceeds attribution's. That matches the Paper A
  narrative.
- **If any Δ_j CI lies below 0:** the measures do differ, but in the opposite direction. That is reported as such,
  and the **narrative claim "S is distorted more than attribution" is not made**.

**Otherwise,** the contrast is reported descriptively (original plan §5, last part, unchanged).

## 2. Truncation reporting (addition)
- **What is reported:** per measure, level (L0, L1, L2, L2(J)) and clustering, the **share of bootstrap resamples in
  which η²_H = 0** (truncated), next to every CI. The same goes for the draw distributions in original §1.
- **For the differences:** report the share of resamples in which **either** term was truncated.

## 2.1 Inferential scope (new)
- **What the bootstrap supports:** the event-stratified content-cluster bootstrap supports inference about **content
  clusters within the six observed events**, conditional on those events.
- **What it does not support:** generalisation to **new events**. Six events are too few, and events are not
  resampled.
- **Paper A must state this scope** in its methods and its limitations.

## 3. Label provenance: new §4.0 (read-only finding from code and annotation records)

**Finding:** V1 S/F/D labels were assigned **per record**. **No propagation** within content clusters or input groups
was found.

**Evidence:**
1. **Batch construction is per record.** `scripts/prepare_phase2_annotation_batch.py` (SHA-256
   `006218d94ab3850d188635fe47fbdc55e34132e63ead38b89928908859e1e421`) builds the annotation batch one row per
   record.
   - `duplicate_text` is used only as a quality flag (lines 67–80, `eligibility_status`), never to copy labels.
   - No label-copying code was found in that script. A repository search for `duplicate_text` found it only as a flag
     or descriptor in `scripts/phase2_v1_step2_canonical_units.py` (lines 186, 410–412) and in audit scripts.
2. **Identical-text groups carry different labels in a saved file.**
   `data/processed/phase4_reconciliation/phase4_reconciliation_input_groups.csv` (SHA-256
   `6947bd0e8706f5e553af51e5dc480f660d7e0df1d10c1d4b332de21183a9753d`), produced by
   `scripts/reconcile_phase4_labels.py` (lines 164–200: per input group, `S_conflict = len(unique S) != 1`; the
   expected values are asserted at lines 15–16).
   - **Coverage:** **E001 and E006 only** (line 81): 196 records, 51 input groups, 16 multi-record groups covering
     161 records.
   - **Result:** identical normalised headline + body groups with different labels: **S 3, F 4, D 2** (counted from
     the saved file).
   - **Implication:** labels were **not** propagated, at least within these two events.
3. **The frozen dataset's provenance column** (`final_decision_provenance`) reads, for all 759 records:
   "AI-assisted; researcher authorized assistant to make final identification decisions in chat on 2026-10-25".
   - `duplicate_text` is True for 248 records.
   - **Limitation:** the label assignment itself happened in **chat**, so its procedure **cannot be fully audited from
     code**. In particular, whether duplicate copies were shown together in a batch, which would encourage copying,
     is not recorded.

**Consequence for the original §4:** the label-consistency check is **evidence about AI-label noise**, not
"consistent by construction".
- **Paper A's wording:** L0 inflation is described as **repeated counting of near-identical items**, whose labels are
  **mostly but not always identical**. It is not described as counting identical labels repeatedly.
- **Pre-specified fallback:** if §4 later finds **zero** disagreement in the six events, the paper says that labels
  for identical text were identical in these events. It does not infer that they were propagated.

## 4. P-2: verified by the researcher
- **The threshold source is verified by the researcher.** arXiv 2611.09203 uses:
  - 5-word shingles of the **first 2,000 characters**;
  - **MinHash**, with estimated Jaccard ≥ 0.6;
  - and it reports 0.5 / 0.6 / 0.7.
- **Deviation in method, not in threshold:** this plan uses **exact Jaccard** (all pairs within an event, pure Python)
  instead of MinHash estimates. The thresholds 0.5, 0.6 and 0.7 and the 2,000-character prefix are kept.
- **Status:** P-2 was [UNVERIFIED] in the original plan; it is now **verified by the researcher**. It was not
  re-checked in this command, which allows no network access.

## 5. RS "before" values: L0 replaces Table 19's input-group values (recorded)
- **For this analysis,** Paper A's RS "before" values are computed at **L0 (702 records)**. Each record carries its
  input group's feature values, as in original §1.
- **What they replace:** the published Table 19 "before" values (**517 input groups**,
  `T15_v1_rs_event_tests.csv`).
- **Why:** one **common unit across all 13 measures**. The S/F/D "before" was 702 records; Table 19's RS "before" was
  517 input groups, which already merged identical headline + body copies (claims sheet A6 / D9).
- **The Table 19 comparison is still reproduced,** as **L1 → L2**, and reported. It is not dropped.

## 6. New conflicts recorded (not resolved)

| # | Conflict | Where | Handling |
|---|---|---|---|
| A1-C1 | **A V1 near-duplicate candidate analysis already exists.** `scripts/phase2_v1_step2_canonical_units.py` (SHA-256 `7a24c5ecff5ff1e7ebf8bfdebe17aaa3dd6df95805d3100b6936cfa95cb01fd4`; run recorded in `phase2_v1/01_units/RUN_RECORD.md`, 2026-11-21) computed **exact Jaccard and containment** on contiguous 5-token `[a-z0-9']` shingles of the **full** normalised body, single-linkage components at thresholds 0.5–0.9, with candidate columns `cand_jac_050/060/070…` in `canonical_unit_table.csv`. `THRESHOLD_CONSEQUENCES_REPORT.md` gives, over 733 records and all events: exact 517 units; Jaccard 0.5 → 477; 0.6 → 484; 0.7 → 489. A blind 59-pair review sheet exists (`PAIR_REVIEW_PROVENANCE.md`); the AI-summary-assisted round 1 is marked "NOT used for the threshold decision" | original plan §3 / amendment §4 vs existing V1 Step 2 outputs | **not resolved.** Plan §3 (first 2,000 characters; different tokenisation) would produce a **second, different** set of near-duplicate clusters for the same V1 records. **Researcher decision needed before the script is written:** (i) reuse the existing `cand_jac_050/060/070` columns (full body; already computed; no recomputation), recording the 2,000-character difference from arXiv 2611.09203; or (ii) keep §3 as amended and report both, with the existing Step 2 results cited; or (iii) another rule. These files are V1 material: read-only either way |
| A1-C2 | The sign of condition (b) | amendment §1 | pre-specified above: two-sided for "measure-dependent"; the narrative "S more than attribution" needs every Δ_j > 0 |
| A1-C3 | The label-assignment procedure was partly in chat | amendment §3 | stated as a limitation; §4 is reported as evidence of AI-label noise, with the fallback wording if there are zero disagreements |
| A1-C4 | Original plan §1 says RS at exact L2 has about zero draw variability, while the decision rule uses (L0 − L2)_j | original §1 / amendment §1 | no conflict in logic (L0 − L2 still varies across bootstrap resamples); noted so that zero draw-range is not misread as precision |

---

**STOP:** this amendment is written and hashed only. No script was written and nothing was run.
