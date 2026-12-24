# Canonical-Unit Methods (Provisional)

**Status: PROVISIONAL — NOT HUMAN APPROVED.** Every threshold and pattern below is a working value
supported by the Step 3 audit and the 59-pair round-2 review. None has been independently validated.

Implementation: `scripts/phase2_v1_runA_strategy_f_run02.py` → `strategy_f_reproducible_run_02/`.

---

## 1. What a canonical unit is

A **canonical unit** is one underlying written article. All publication records that carry the same
underlying article belong to the same unit. Records that are independently written, or that only quote
part of another article, belong to different units.

Five relationship categories are used, both for the algorithm's evidence and for human review:

| Category | Meaning | Same unit? |
|---|---|---|
| **Exact duplicate** | Identical body after normalization (lowercase, whitespace collapsed). | Always |
| **Edited / syndicated copy** (`SAME_UNDERLYING_ARTICLE`) | Same written text, trimmed, re-headlined, lightly edited or updated (e.g. a wire story and its update). | Yes |
| **Independent same-event coverage** (`SAME_EVENT_INDEPENDENT`) | Same event, separately written. Shared quotes, facts or official statements do not change this. | No |
| **Quotation or partial reuse** (`QUOTATION_OR_PARTIAL_REUSE`) | One article quotes or embeds part of another but is otherwise its own article (an explainer pasting one wire paragraph; a live blog embedding dispatches). | No |
| **Unresolved** | The text does not support a defensible decision. | Not decided; review pending |

## 2. Operational rules

| # | Rule | Value / procedure | Status | Evidence |
|---|---|---|---|---|
| 1 | Exact duplicates | Identical normalized body → one exact cluster (`C_` + SHA-256 prefix). Always one unit, whatever the headline. | Computational, stable | Reproduces Step 2 IDs and Phase 4 IDs (196/196) |
| 2 | Same-event restriction | Only clusters with the same `event_id` can merge. Cross-event pairs are recorded as evidence only. | Design rule | Step 2: no exact cluster spans events; round-2 cross-event pairs all DIFFERENT |
| 3 | Boilerplate handling | A line of ≥ 30 characters is boilerplate if it occurs in clusters from ≥ 2 events, or in ≥ 3 clusters of one domain. Removed **for similarity only**; original text kept. 158 lines found; 78 clusters affected; all logged. | Provisional | Step 3: removes laist false group (0.88 → 0.08) and paywall similarity (R001, R003) |
| 4 | Similarity measure | Content containment: share of the shorter text's 5-token sequences (after boilerplate removal) found in the other text. | Provisional | Step 2/3: containment separates round-2 categories far better than Jaccard |
| 5 | Threshold | Content containment ≥ 0.50 qualifies a pair. | **Provisional, not validated** | Round 2: no false merges above 0.50 outside contaminated pages; 4 copies at 0.40–0.47 |
| 6 | Borderline band | Same-event pairs with 0.40 ≤ content containment < 0.50 → human review. | Provisional | Round 2: 4 of 8 reviewed pairs in 0.40–0.50 were copies |
| 7 | Complete-link rule | Within each event, complete-linkage clustering: every member pair of a multi-cluster unit must qualify. **Connected components are not used.** | Design rule | Step 3: connected components chained through a teaser and a live blog (min. 0.23) |
| 8 | Length ratio | **Diagnostic only** (researcher decision 2026-11-21). Ratio < 0.50 is recorded as `LENGTH_ASYMMETRY`; units containing such a pair are `merge_review_recommended`. It never blocks a merge. | Researcher decision | Run 01 vs run 02 comparison (`analysis/length_ratio_changed_*.csv`) |
| 9 | Short text | < 150 content tokens → `SHORT_CONTENT` flag. Not merged automatically; relationships go to review. | **Provisional, configurable** | Teasers chained groups in Step 3; cut-off not validated |
| 10 | Live blog / roundup | Title matches a live-update / highlights pattern → flag. Not merged automatically. | Provisional, lexical | Live blogs act as hubs embedding many dispatches (E002) |
| 11 | Paywall / teaser | A removed boilerplate line contains paywall wording → flag. Not merged automatically. | Provisional, lexical | Manila Times and Winnipeg pages |
| 12 | Boilerplate contamination | ≥ 50% of tokens are boilerplate → flag. | Provisional | laist 459–461 (≈ 87%) |
| 13 | Corrupted text | ≥ 2% replacement characters → flag. | Provisional | Records 501, 559 (≈ 48–50%; both excluded in v0) |
| 14 | Quotation / partial reuse | No automatic rule can reliably separate an excerpt from an embedding. Asymmetric pairs, live blogs and round-2 "copies/embeds" cases go to human review. | Human decision required | R022, R026, R005, R008, R024 |
| 15 | Exclusions | v0 eligibility decisions (AI-assisted) are preserved unchanged. Excluded records still receive a unit so all 759 are accounted for, but are ineligible for sampling. | Preserved, not re-reviewed | Phase 2 v0 dataset |

## 3. How units are assigned

1. Group records into exact clusters (rule 1).
2. Detect and remove boilerplate for similarity (rule 3).
3. Flag clusters (rules 9–13).
4. Compute content containment for every pair of clusters that shares any 5-token sequence.
5. A pair **qualifies** if it is same-event, content containment ≥ 0.50, and neither cluster is
   flagged. Length ratio is recorded but does not affect this.
6. Form units per event by complete linkage over qualifying pairs (rule 7).
7. Record every pair decision and every unit with its evidence; route flagged, borderline and
   asymmetric cases to human review.

**Run 02 result:** 759 records → 542 exact clusters → **498 units** (474 among included records);
26 multi-cluster merges; 0 complete-link conflicts.

## 4. Human review requirements

Algorithm output is a **proposal**. A unit assignment becomes researcher-approved only after the
relevant blind review items are completed (see `HUMAN_REVIEW_GUIDE.md`):

- every pair item involving the unit's clusters (48 pair items);
- the text-quality decision for every flagged cluster in it (49 items);
- the event-relevance decision for every doubtful cluster in it (28 items);
- units marked `merge_review_recommended` (2 units: E001 NPR/WGLT, 14 records; E001 SNAP, 3 records).

## 5. Annotation unit (recommendation)

| Option | What is counted | Assessment |
|---|---|---|
| Unique article body (exact cluster) | 542 bodies | Treats edited/syndicated copies as independent; overstates independent units |
| Headline–body combination (input group) | 573 pairs | Needed for D (a headline–body property), but multiplies one article by its headline variants (up to 17 in one unit) |
| **Canonical unit** | 498 units | Counts underlying articles; matches the independence structure of the data |

**Recommendation (for researcher decision):** the **canonical unit** is the sampling and independence
unit. Each sampled unit is annotated through **one representative headline–body pair** (the lowest
included `record_id`, recorded as `representative_record_id`).

- **Body-level constructs (S body, F):** identical for all members of an exact cluster by construction;
  for edited copies the representative body stands for the unit.
- **D (headline–body misalignment):** depends on the headline. 32 units contain more than one distinct
  headline (261 records). The representative pair is annotated; headline variants are listed so that an
  optional D sub-study can be designed, but they are not counted as independent articles.
- **Independent reporting:** separate units. **Partial reuse:** separate units, with the relationship
  recorded. **Text-quality problems:** units with an unresolved flag are not eligible for sampling until
  the text-quality review accepts them.
- Whether S is split into headline and body ratings is a codebook decision (Run C).

## 6. Sampling frame (design only)

`sampling/sampling_frame_PROVISIONAL.csv` lists all 498 units with records, event, size, number of
distinct headlines, text-quality status, inclusion status, sampling eligibility and stratum (event).

| Eligibility | Units |
|---|---:|
| ELIGIBLE | 380 |
| REVIEW_PENDING_NOT_YET_ELIGIBLE | 94 |
| INELIGIBLE_ALL_RECORDS_EXCLUDED_IN_V0 | 24 |

Eligible units per event: E001 34, E002 106, E003 4, E005 23, E006 34, E007 10, E008 99, E009 58,
E010 12. E004 has no records.

An **exploratory** allocation (seed 20261121; deterministic hash-based ranking within each event;
proportional largest-remainder quotas) fills four disjoint sets with **placeholder** sizes:
training 20, calibration 40, reliability 150, final validation 100. **These sizes are placeholders,
not a sample-size decision.** The reliability size must come from the Run C sample-size plan.
Disjointness is enforced and checked. Only training and calibration units are `anchor_example_eligible`;
anchor examples may never come from reliability or final-validation units.

## 7. What remains provisional and why

- The 0.50 threshold, 0.40 borderline floor, 150-token short cut-off and boilerplate rules were set
  from one pilot corpus and a single reviewer's 59 judgements.
- Lexical live-blog and paywall patterns can miss or over-flag pages.
- Quotation versus excerpt cannot be decided automatically.
- v0 eligibility decisions are AI-assisted and were not re-reviewed (except the event-relevance packet).
