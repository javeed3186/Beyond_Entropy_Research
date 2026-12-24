# Near-Duplicate Threshold Consequences (Phase 2 v1, Step 2)

**Status: EVIDENCE ONLY. No near-duplicate threshold has been chosen.
No record has been merged, removed or relabelled.** Every `cand_*` column in
`canonical_unit_table.csv` is a candidate, not a decision.

Unit counts below are *independent text units* under each candidate rule,
counted over the 733 included records. The exact-body
row is the baseline already used in the audits.

## Overall consequences

| candidate_column   |   linked_pairs |   units_included |   largest_group_records_included |   multi_cluster_groups |   chained_groups |   cross_event_groups |   boilerplate_flagged_links |
|:-------------------|---------------:|-----------------:|---------------------------------:|-----------------------:|-----------------:|---------------------:|----------------------------:|
| exact_body_only    |              0 |              517 |                               80 |                      0 |                0 |                    0 |                           0 |
| cand_jac_050       |             61 |              477 |                               80 |                     26 |                2 |                    0 |                           0 |
| cand_jac_060       |             51 |              484 |                               80 |                     22 |                2 |                    0 |                           0 |
| cand_jac_070       |             43 |              489 |                               80 |                     19 |                0 |                    0 |                           0 |
| cand_jac_080       |             27 |              497 |                               80 |                     15 |                2 |                    0 |                           0 |
| cand_jac_090       |             16 |              503 |                               80 |                     11 |                1 |                    0 |                           0 |
| cand_con_050       |             93 |              463 |                               80 |                     31 |                2 |                    0 |                           0 |
| cand_con_060       |             82 |              471 |                               80 |                     26 |                2 |                    0 |                           0 |
| cand_con_070       |             72 |              472 |                               80 |                     27 |                2 |                    0 |                           0 |
| cand_con_080       |             63 |              477 |                               80 |                     26 |                1 |                    0 |                           0 |
| cand_con_090       |             42 |              489 |                               80 |                     19 |                2 |                    0 |                           0 |

## Independent units per event (included records)

| candidate_column   |   E001 |   E002 |   E003 |   E005 |   E006 |   E007 |   E008 |   E009 |   E010 |
|:-------------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| exact_body_only    |     50 |    138 |      6 |     24 |     59 |     11 |    128 |     87 |     14 |
| cand_jac_050       |     42 |    131 |      6 |     24 |     47 |     11 |    119 |     83 |     14 |
| cand_jac_060       |     44 |    132 |      6 |     24 |     50 |     11 |    120 |     83 |     14 |
| cand_jac_070       |     44 |    135 |      6 |     24 |     51 |     11 |    120 |     84 |     14 |
| cand_jac_080       |     45 |    136 |      6 |     24 |     55 |     11 |    121 |     85 |     14 |
| cand_jac_090       |     46 |    136 |      6 |     24 |     58 |     11 |    122 |     86 |     14 |
| cand_con_050       |     40 |    127 |      6 |     24 |     42 |     11 |    118 |     81 |     14 |
| cand_con_060       |     40 |    130 |      6 |     24 |     45 |     11 |    119 |     82 |     14 |
| cand_con_070       |     41 |    130 |      6 |     24 |     45 |     11 |    119 |     82 |     14 |
| cand_con_080       |     41 |    132 |      6 |     24 |     48 |     11 |    119 |     82 |     14 |
| cand_con_090       |     44 |    134 |      6 |     24 |     53 |     11 |    120 |     83 |     14 |

## Suspicious or large candidate groups

A group is listed if it is chained (some member pair is below the threshold),
spans more than one event, contains a boilerplate-flagged link, or has at least
20 records.

| candidate_column   | candidate_group_id   |   n_exact_clusters |   n_records_included | events   | chained   |   pair_coverage |   min_internal_similarity |   boilerplate_links |
|:-------------------|:---------------------|-------------------:|---------------------:|:---------|:----------|----------------:|--------------------------:|--------------------:|
| cand_con_050       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.882133 |                   0 |
| cand_con_050       | N_9eab135b62a2       |                  6 |                    6 | E006     | True      |        0.733333 |                  0        |                   0 |
| cand_con_050       | N_fbb065c4e38a       |                  3 |                    4 | E002     | True      |        0.666667 |                  0.372093 |                   0 |
| cand_con_060       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.882133 |                   0 |
| cand_con_060       | N_c29ca53bfa33       |                  5 |                   12 | E001     | True      |        0.9      |                  0.582479 |                   0 |
| cand_con_060       | N_a9efd1a01f54       |                  5 |                    5 | E006     | True      |        0.9      |                  0.596958 |                   0 |
| cand_con_070       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.882133 |                   0 |
| cand_con_070       | N_07b026307c26       |                  5 |                    5 | E002     | True      |        0.9      |                  0.634715 |                   0 |
| cand_con_070       | N_a9efd1a01f54       |                  5 |                    5 | E006     | True      |        0.5      |                  0.596958 |                   0 |
| cand_con_080       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.882133 |                   0 |
| cand_con_080       | N_07b026307c26       |                  5 |                    5 | E002     | True      |        0.7      |                  0.634715 |                   0 |
| cand_con_090       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | True      |        0.866667 |                  0.882133 |                   0 |
| cand_con_090       | N_6af5bb88d84b       |                  3 |                    3 | E006     | True      |        0.666667 |                  0.880223 |                   0 |
| cand_jac_050       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.700074 |                   0 |
| cand_jac_050       | N_c29ca53bfa33       |                  5 |                   12 | E001     | True      |        0.6      |                  0.391604 |                   0 |
| cand_jac_050       | N_b280a3bc5484       |                  3 |                    8 | E006     | True      |        0.666667 |                  0.436658 |                   0 |
| cand_jac_060       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.700074 |                   0 |
| cand_jac_060       | N_25f52d67060a       |                  3 |                    8 | E002     | True      |        0.666667 |                  0.592803 |                   0 |
| cand_jac_060       | N_e22a29620bfe       |                  3 |                    7 | E009     | True      |        0.666667 |                  0.570571 |                   0 |
| cand_jac_070       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | False     |        1        |                  0.700074 |                   0 |
| cand_jac_080       | N_c1f3ec8fdb60       |                  6 |                   20 | E008     | True      |        0.8      |                  0.700074 |                   0 |
| cand_jac_080       | N_6af5bb88d84b       |                  3 |                    3 | E006     | True      |        0.666667 |                  0.778325 |                   0 |
| cand_jac_090       | N_7a301828e53f       |                  5 |                   19 | E008     | True      |        0.6      |                  0.825243 |                   0 |

## Pair-review sample

`pair_review_sheet_BLIND.xlsx` holds 59 pairs: up to
8 per containment band plus up to 8 cross-event
pairs, drawn with seed 20261121, shuffled, and with left/right placement
randomized. Only headlines and bodies are shown.

| stratum             |   sampled |   pool |
|:--------------------|----------:|-------:|
| containment_0.3_0.4 |         8 |     72 |
| containment_0.4_0.5 |         8 |     26 |
| containment_0.5_0.6 |         8 |     11 |
| containment_0.6_0.7 |         8 |     10 |
| containment_0.7_0.8 |         8 |      9 |
| containment_0.8_0.9 |         8 |     21 |
| containment_0.9_1.0 |         8 |     42 |
| cross_event_any     |         3 |      3 |

## How these numbers should be used

1. First complete the blind pair review (judgement column only).
2. Then compare judgements with the key: the threshold should sit where
   `SAME_EVENT_INDEPENDENT` and `DIFFERENT` judgements stop appearing above it.
3. Check the chosen threshold against the chaining and cross-event diagnostics.
4. Record the decision, with its reason, before any sampling for annotation.
