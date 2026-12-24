# Run Record — Phase 2 v1 Step 2

Generator: `scripts/phase2_v1_step2_canonical_units.py`

## Inputs (read-only)

| File | SHA-256 |
|---|---|
| `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| `data/processed/pilot_text_dataset_review_ready.csv` | `6cebb5b054e8df4622c676a2c5a49e3325108e09e0d7a7bbef2227c3eff7f730` |
| `data/processed/phase4_reconciliation/phase4_reconciliation_record_crosswalk.csv` | `b8a52b3270f00270ca72e4d39b3eb689b26206b6529d9a4b929bf2c5e552454a` |

Canonical text: `full_article_text` from the Phase 2 final dataset.
`date` is taken from the pilot text dataset by URL (metadata only).
Records whose normalized text differs between the two sources: 0.

## Parameters

| Parameter | Value |
|---|---|
| Normalization | lowercase, collapse whitespace, strip |
| Shingle size | 5 tokens |
| Pair floor (stored pairs) | max(Jaccard, containment) >= 0.3 |
| Measures | jaccard, containment |
| Candidate thresholds | 0.50, 0.60, 0.70, 0.80, 0.90 |
| Grouping | single-linkage connected components of exact clusters |
| Common shingle | in exact clusters from >= 3 events |
| Boilerplate flag | common-shingle share of shared shingles >= 0.5 |
| Short-body flag | either body < 100 tokens |
| Review seed / per band | 20261121 / 8 |

These parameters are working choices for generating evidence. The flags are
heuristics for review, not decision rules.

## Integrity checks

| Check | Observed | Expected | Result |
|---|---|---|---|
| records | 759 | 759 | PASS |
| unique record_id | 759 | 759 | PASS |
| included records | 733 | 733 | PASS |
| exact clusters (all) | 542 | 542 | PASS |
| exact clusters (included) | 517 | 517 | PASS |
| input groups (all) | 573 | 573 | PASS |
| input groups (included) | 548 | 548 | PASS |
| largest exact cluster size | 80 | 80 | PASS |
| largest exact cluster event | E001 | E001 | PASS |
| exact clusters spanning >1 event | 0 | 0 | PASS |
| Phase 4 crosswalk: cluster IDs match | 196 | 196 | PASS |
| Phase 4 crosswalk: input-group IDs match | 196 | 196 | PASS |

Compared 196 records present in the Phase 4 crosswalk (text-mismatch records excluded): cluster IDs 196/196, input-group IDs 196/196 identical.

## Scope guarantees

- All 759 records are present, including the 26 excluded records.
- The source dataset is not modified; no record is merged or removed.
- No S/F/D score, rationale or score-derived column appears in any output
  (checked automatically).
- No final near-duplicate grouping exists. Candidate columns are prefixed `cand_`.
