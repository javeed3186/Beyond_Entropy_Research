# Paper A Analysis Plan: Amendment A2, decision on A1-C1 (2026-11-27)

**What it amends:**
- `PAPER_A_ANALYSIS_PLAN.md` (SHA-256 `37fb969613009b19c896401ec5a3bf1c260919a19d15de7afb4db0649bf9d8fd`);
- `PAPER_A_ANALYSIS_PLAN_AMENDMENT_A1.md` (SHA-256 `f1a00477a4be9703f72e93757b27e27ed6859dcf930e677384d7098539106c57`).

**Both stay unchanged.** Where they conflict with A2, **A2 governs** for the near-duplicate sensitivity.

**Authority:** Command [N+10], step 1. **Status:** pre-specified. Nothing has been run. The verification below is
read-only counting of saved files.

---

## 1. Researcher decision on A1-C1
- **Reuse, not recompute.** The near-duplicate sensitivity (plan §3) **reuses the existing V1 clusterings** from
  `phase2_v1/01_units/` (run of 2026-11-21).
  - **Only the Jaccard columns are used:** `cand_jac_050`, `cand_jac_060` and `cand_jac_070`. The containment columns
    are not used.
  - **The plan §3 recomputation on the first 2,000 characters is NOT performed.**
- **Rationale:**
  - the clusterings pre-date Paper A, so they are not tuned to its hypothesis;
  - they have a blind 59-pair human review;
  - reusing them avoids two competing clusterings of the same records.
- **Recorded differences from arXiv 2611.09203 and from plan §3:**
  - **Text span:** the Step 2 run uses the **full normalised body**, not the first 2,000 characters.
  - **Similarity:** exact Jaccard, not MinHash.
  - **Shingle tokenisation of that run**, quoted from `scripts/phase2_v1_step2_canonical_units.py` (SHA-256
    `7a24c5ecff5ff1e7ebf8bfdebe17aaa3dd6df95805d3100b6936cfa95cb01fd4`, docstring lines 30–39):
    > "Normalization (identical to scripts/reconcile_phase4_labels.py and check_article_quality.py): lowercase,
    > collapse all whitespace, strip. … Shingles: contiguous 5-token sequences of [a-z0-9'] tokens of the normalized
    > body. Jaccard: |A & B| / |A | B| … Candidate groups: single-linkage connected components of exact-body clusters
    > linked at similarity >= threshold."
  - **Linkage:** single-linkage components, so chaining is possible. The Step 2 report flags chained groups.

## 2. Verification before use (read-only; results)

**Files and SHA-256 (all recorded):**

| File | SHA-256 |
|---|---|
| `phase2_v1/01_units/canonical_unit_table.csv` | `c665db8ed1a0f20a9f59b4ee92142f1cf49ab6492540ab0cf3b468f756c5203a` |
| `phase2_v1/01_units/THRESHOLD_CONSEQUENCES_REPORT.md` | `75074a9bbef90d5f333123b46a82504d297a5ca43c1c8383fee74008b1f6a12b` |
| `phase2_v1/01_units/RUN_RECORD.md` | `6e00f0bb0170aba812eafa8889eec3e9f3f6d43b1ab214bcdaf6f96fd90ac1fd` |
| `phase2_v1/01_units/near_duplicate_candidate_pairs.csv` (not an analysis input) | `09804f60366e5e7869dc78a94403bc4df44faab14b80744913835f45d79611c8` |
| `phase2_v1/01_units/PAIR_REVIEW_PROVENANCE.md` | `c3ba41f8798e59721344b648be0531fb9381482222b2502e4ca9fc3c5947aaff` |
| `phase2_v1/01_units/CANONICAL_UNIT_READ_ONLY_AUDIT.md` | `ed50109bdcefebd6baabb4c460edbe6da57bcdbce8dd5e5b4f84d4b8f7162e48` |
| `phase2_v1/01_units/pair_review_sheet_1.xlsx` (round 2, primary) | `71aea1cdba52b287635a012abefe47234c2e5f40fce851dc12df87a1069f3264` |
| `phase2_v1/01_units/pair_review_sheet_BLIND.xlsx` | `cd4df2da152c9dd463bf395dc8b283df233086e936e0216b90f2f9b8154f7418` |
| `phase2_v1/01_units/pair_review_key.csv` | `8c95ff9b3f4e66817e4537e126c3603db3eda1f65f36803bb4a940cb7de5495b` |

The analysis depends only on `canonical_unit_table.csv` among these files.

**(a) Per-record component labels: PASS.**
- `canonical_unit_table.csv` has one row per record (759 rows; `included` = True for 733).
- `cand_jac_050/060/070` hold a **component label per record**, for example `N_e0b621b4cb13`. They are not pair flags.
- There are 0 missing values in the 6 events.
- **Nesting:** every (event, exact cluster) lies inside **exactly one** component at each threshold. Exact clusters
  spread over more than one component: **0, 0, 0**.

**(b) Cross-event components in the 6 events: 0 at each of 0.5 / 0.6 / 0.7.**
- The within-event split rule (split any component by event) is still applied by the script, and it splits **0**
  components.

**(c) Unit counts, 6 events (E001, E002, E005, E006, E008, E009); 702 included records:**

| Clustering | Units | E001 | E002 | E005 | E006 | E008 | E009 |
|---|---:|---:|---:|---:|---:|---:|---:|
| exact hash (L2) | **486** | 50 | 138 | 24 | 59 | 128 | 87 |
| `cand_jac_070` (L2(0.7)) | **458** | 44 | 135 | 24 | 51 | 120 | 84 |
| `cand_jac_060` (L2(0.6)) | **453** | 44 | 132 | 24 | 50 | 120 | 83 |
| `cand_jac_050` (L2(0.5)) | **446** | 42 | 131 | 24 | 47 | 119 | 83 |

- **Other counts:**
  - input groups (L1): **517**.
  - **Exact-hash per-event counts** are the Step 3 audit's Strategy A row (`CANONICAL_UNIT_READ_ONLY_AUDIT.md` §4).
- **Cross-check against the saved report** (all events, 733 records; `THRESHOLD_CONSEQUENCES_REPORT.md`): exact 517,
  J0.5 477, J0.6 484, J0.7 489, all **reproduced**.
- **Units merged beyond exact hashing** (6 events): J0.7 −28, J0.6 −33, J0.5 −40.

**(d) The 59-pair blind review, as saved.**
- **Primary evidence:** `pair_review_sheet_1.xlsx` (round 2: "One researcher, full original texts, no AI tools or
  summaries"; `PAIR_REVIEW_PROVENANCE.md`).
- **Judgements** (`CANONICAL_UNIT_READ_ONLY_AUDIT.md` §2.1, verbatim counts): **SAME_TEXT_EDITED 42;
  SAME_EVENT_INDEPENDENT 10; DIFFERENT 7**. 54 pairs are same-event and 5 cross-event.
- **Saved agreement is for the containment strategies only** (§4, "Agreement with the 59 human judgements"):

  | Strategy | False merges | Missed duplicates |
  |---|---:|---:|
  | B (raw containment ≥ 0.50) | 2 | 4 |
  | D | 0 | 7 |
  | F | 0 | 6 |

- **Limitations as saved:**
  - "Single rater; no second independent judgement";
  - round 2 was "Not independent of Round 1 … agreement (57/59) is therefore not a reliability estimate";
  - the sample was drawn "up to 8 per containment band plus up to 8 cross-event pairs" (seed 20261121).
- **Not saved:** no agreement of the **Jaccard** columns (`cand_jac_050/060/070`) with the 59 judgements exists in
  the saved files.

## 3. Consequences and new conflicts (recorded, not resolved)

| # | Item | Handling |
|---|---|---|
| A2-C1 | The rationale "has a blind 59-pair human review" holds only in part: the saved agreement evaluates **containment** rules, and the review sample was stratified by **containment** bands, not Jaccard | Paper A must report the 59-pair review as **evidence about the candidate pairs**, not as validation of the Jaccard thresholds. Computing Jaccard-rule agreement with the 59 judgements would be a **new analysis** (it joins the key's pair IDs to `cand_jac_*`); it is **not** in the script, and needs a separate pre-run amendment if wanted |
| A2-C2 | The Step 3 audit's own recommendation leaned to containment-based strategies, while the researcher chose the Jaccard columns, following arXiv 2611.09203's measure | recorded; Jaccard governs for Paper A |

## 4. Status of plan §3 under A2
- **Replaced items:** "shingles of the first 2,000 characters", "all pairs within an event", and "connected
  components" are replaced by **reading the saved component labels**.
- **Unchanged:** thresholds 0.5 / 0.6 / 0.7; the within-event rule; and repeating §1–§2 at each threshold.
- **The decision rule (A1 §1) uses L2(0.6) = `cand_jac_060`.**

**STOP for step 1.** Step 2, the script, is written but not run.
