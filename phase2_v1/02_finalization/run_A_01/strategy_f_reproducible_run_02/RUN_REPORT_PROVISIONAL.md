# Strategy F — Provisional Canonical Units (Run Report)

**PROVISIONAL — NOT HUMAN APPROVED**

Generator: `scripts/phase2_v1_runA_strategy_f_run02.py` (SHA-256 `9d01d1c93cdddfb101aec1790196c12d6dc6e029d0514072014500d3b4e8e165`)

Run: `strategy_f_reproducible_run_02`. Derived from run 01
(`scripts/phase2_v1_step4_strategy_f_units.py`, output `phase2_v1/01_units/strategy_f_reproducible_run_01/`),
which is preserved unchanged.

## Difference from run 01

Researcher decision dated 2026-11-21: *article length ratio is a diagnostic flag only; it is not a
hard veto against canonical-unit merging.* Run 01 sent qualifying pairs with length ratio < 0.50 to
manual review. Run 02 lets them qualify, records `length_ratio_diagnostic`, and marks the resulting
unit `merge_review_recommended`. All other rules, thresholds and patterns are identical to run 01.
New diagnostic column `boilerplate_affected`: raw and content containment fall on different sides
of the threshold.

## Inputs (read-only)

| File | SHA-256 |
|---|---|
| `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| `phase2_v1/01_units/canonical_unit_table.csv` | `c665db8ed1a0f20a9f59b4ee92142f1cf49ab6492540ab0cf3b468f756c5203a` |

No Phase 3 or Phase 4 output, and no S/F/D score, is read.

## Configuration (provisional values)

| Key | Value |
|---|---|
| `status` | `PROVISIONAL — NOT HUMAN APPROVED` |
| `run_id` | `strategy_f_reproducible_run_02` |
| `researcher_decision_2026_11_21` | `length ratio is a diagnostic flag only, not a merge veto` |
| `shingle_tokens` | `5` |
| `containment_threshold` | `0.5` |
| `borderline_low` | `0.4` |
| `evidence_floor` | `0.3` |
| `length_ratio_diagnostic_below` | `0.5` |
| `boilerplate_min_line_chars` | `30` |
| `boilerplate_min_events` | `2` |
| `boilerplate_min_same_domain_clusters` | `3` |
| `short_content_tokens` | `150` |
| `boilerplate_heavy_share` | `0.5` |
| `corruption_replacement_char_share` | `0.02` |
| `live_blog_title_pattern` | `\blive\s*(updates?|blog|coverage)\b|\[\s*live\s*\]|\blive\s*:|updating\s+live|\blive\s*$|\bhighlights\b|as it happened|minute-by-minute` |
| `paywall_line_pattern` | `to continue reading|ad-free access|already a subscriber|subscribe to (continue|read)|sign in to (continue|read)|subscribe now to read` |
| `linkage_method` | `complete` |

## Method

1. **Exact-body clusters.** Body text is lowercased and whitespace-collapsed; identical
   normalized bodies form one cluster (`C_` + SHA-256 prefix), identical to Step 2.
2. **Boilerplate.** A text line of at least 30 characters is boilerplate if it
   occurs in clusters from at least 2 events, or in at least
   3 clusters of the same domain. Boilerplate lines are removed
   **for similarity measurement only**; `cluster_texts_original_and_content_PROVISIONAL.csv`
   keeps the original text unmodified next to the content text. Every removed line is logged in
   `boilerplate_lines_removed_PROVISIONAL.csv`.
3. **Text-quality flags.** SHORT_CONTENT (< 150 content tokens; provisional),
   BOILERPLATE_HEAVY_EXTRACTION (>= 50% of tokens are boilerplate),
   PAYWALL_OR_TEASER_BLOCK (a removed boilerplate line matches the paywall pattern),
   LIVE_BLOG_OR_ROUNDUP_TITLE (title pattern), CORRUPTED_TEXT (>= 2%
   replacement characters). Flagged clusters are never merged automatically.
4. **Pair decisions** (exhaustive over all cluster pairs sharing any 5-token sequence):
   - `CROSS_EVENT_PROHIBITED`: different events; never merged.
   - `QUALIFYING`: same event, content containment >= 0.5, and neither cluster flagged.
     **Run 02: length ratio does not affect this decision.** Pairs with length ratio below
     0.5 carry `length_ratio_diagnostic = LENGTH_ASYMMETRY`, and any unit
     containing such a pair is marked `merge_review_recommended`.
   - `MANUAL_REVIEW`: same event, content containment >= 0.5, but at least one cluster is flagged.
   - `BORDERLINE_MANUAL_REVIEW`: same event, content containment in [0.4, 0.5).
   - `QUALIFYING_SPLIT_BY_COMPLETE_LINK`: qualifying, but complete linkage placed the two clusters in
     different units because some other member pair does not qualify. Reported as a conflict.
   - `BELOW_THRESHOLD`: otherwise.
5. **Units.** Within each event, complete-linkage clustering on distance `1 − content containment`
   for qualifying pairs and `1` for every other pair, cut at `1 − 0.5`. Every member pair of a
   multi-cluster unit is therefore a qualifying pair. Connected components are not used.

## Results

| Measure | Value |
|---|---:|
| Records | 759 |
| Records included in v0 | 733 |
| Exact-body clusters | 542 |
| Provisional units (all records) | 498 |
| Provisional units (records included in v0) | 474 |
| Proposed multi-cluster merges | 26 (covering 135 records) |
| Exact-duplicate cluster units | 18 |
| Single-record units | 454 |
| Units with a complete-link conflict | 0 |
| Boilerplate lines detected | 158 |
| Flagged clusters / records | 49 / 51 |
| Records needing manual review | 115 (112 included in v0) |

**Flag reasons (clusters):** BOILERPLATE_HEAVY_EXTRACTION 3, CORRUPTED_TEXT 2, LIVE_BLOG_OR_ROUNDUP_TITLE 18, PAYWALL_OR_TEASER_BLOCK 6, SHORT_CONTENT 23

**Manual-review reasons (records; a record can have several):**
BORDERLINE_MANUAL_REVIEW 37, MANUAL_REVIEW 32, MERGE_REVIEW_RECOMMENDED_LENGTH_ASYMMETRY 17, TEXT_QUALITY_FLAG 51

**Manual-review queue items:** BORDERLINE_MANUAL_REVIEW 22, MANUAL_REVIEW 16, TEXT_QUALITY_FLAG 49

**Pair decisions:** BELOW_THRESHOLD 74, BORDERLINE_MANUAL_REVIEW 22, CROSS_EVENT_PROHIBITED 5, MANUAL_REVIEW 16, QUALIFYING 76

**Unit size distribution (records per unit: number of units):**
1: 454, 2: 20, 3: 6, 4: 3, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1, 10: 1, 12: 1, 14: 1, 15: 1, 18: 1, 19: 1, 20: 1, 80: 1

**Units per event (records included in v0):**
E001 40, E002 130, E003 6, E005 24, E006 47, E007 11, E008 118, E009 84, E010 14

### Largest units overall

| unit_id        | event_id   | unit_type                    |   n_exact_clusters |   n_records |   min_member_content_containment | member_rep_records      |
|:---------------|:-----------|:-----------------------------|-------------------:|------------:|---------------------------------:|:------------------------|
| U_a4d3723bf776 | E001       | EXACT_DUPLICATE_CLUSTER      |                  1 |          80 |                       nan        | 92                      |
| U_c1f3ec8fdb60 | E008       | MULTI_CLUSTER_PROPOSED_MERGE |                  6 |          20 |                         0.882133 | 499;518;502;503;515;511 |
| U_19928f354c35 | E006       | MULTI_CLUSTER_PROPOSED_MERGE |                  2 |          19 |                         0.920253 | 447;449                 |
| U_a1c94a24a116 | E006       | EXACT_DUPLICATE_CLUSTER      |                  1 |          18 |                       nan        | 434                     |
| U_7520b7eea8f8 | E009       | EXACT_DUPLICATE_CLUSTER      |                  1 |          15 |                       nan        | 640                     |

### Largest proposed multi-cluster merges

| unit_id        | event_id   |   n_exact_clusters |   n_records |   min_member_content_containment | conflict_with_other_unit   | member_rep_records      |
|:---------------|:-----------|-------------------:|------------:|---------------------------------:|:---------------------------|:------------------------|
| U_c1f3ec8fdb60 | E008       |                  6 |          20 |                         0.882133 | False                      | 499;518;502;503;515;511 |
| U_19928f354c35 | E006       |                  2 |          19 |                         0.920253 | False                      | 447;449                 |
| U_db1d05fb2faf | E001       |                  4 |          14 |                         0.979516 | False                      | 112;115;111;245         |
| U_c29ca53bfa33 | E001       |                  5 |          12 |                         0.582479 | False                      | 216;122;217;149;124     |
| U_25f52d67060a | E002       |                  3 |           8 |                         0.777778 | False                      | 382;348;324             |
| U_84fe658356ed | E006       |                  2 |           7 |                         0.857143 | False                      | 44;400                  |
| U_da3a0d18a7de | E009       |                  2 |           6 |                         0.891204 | False                      | 627;670                 |
| U_07b026307c26 | E002       |                  5 |           5 |                         0.634715 | False                      | 13;12;267;258;6         |
| U_749f872cdd37 | E006       |                  4 |           4 |                         0.596958 | False                      | 417;43;418;34           |
| U_d6a155c80fa2 | E006       |                  3 |           4 |                         0.846939 | False                      | 435;427;464             |

## Validation (performed before writing)

| Check | Result | Detail |
|---|---|---|
| 759 records, unique IDs | PASS | 759 rows |
| every record has a unit | PASS |  |
| no unit spans more than one event | PASS |  |
| every exact cluster lies in exactly one unit | PASS |  |
| complete link: every member pair of every multi-cluster unit is QUALIFYING | PASS | 0 non-qualifying member pairs |
| flagged clusters are never merged with another cluster | PASS |  |
| no qualifying pair involves a flagged cluster | PASS |  |
| no cross-event qualifying pair | PASS |  |
| length ratio is not a veto: every unflagged same-event pair >= threshold qualifies | PASS | 76 pairs |
| no MANUAL_REVIEW decision without a text-quality flag | PASS |  |
| length ratio still recorded as a diagnostic | PASS |  |
| exact-cluster IDs identical to Step 2 table | PASS |  |
| no S/F/D or score columns in outputs | PASS |  |

## Limitations

- All thresholds and patterns are provisional working values. None is validated.
- Run 02 implements the researcher decision that length ratio is diagnostic only. As a consequence,
  an asymmetric pair can merge automatically even if the shorter text is a quotation or excerpt of
  the longer one. Such units are marked `merge_review_recommended` and listed for human review.
- Complete linkage is order-independent in definition, but when a cluster qualifies with members of
  two incompatible groups the assignment is one of several valid partitions. Such cases are listed as
  conflicts and need human review.
- The live-blog and paywall patterns are lexical and can miss or over-flag pages.
- Units are proposals. **PROVISIONAL — NOT HUMAN APPROVED**
