# WP3 — Inputs and Dependencies (Phase 4 v1)

All counts VERIFIED from `models/phase4_abs_v1/run_20261122b/RUN_MANIFEST.json` unless stated.

## Shared inputs
| Input | Hash (12) | Use |
|---|---|---|
| `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` | 3f9c81f001a6 | labels, eligibility, headline (`title`), event |
| `data/processed/pilot_text_dataset_review_ready.csv` | 6cebb5b054e8 | article body (`text`, matched by url, as `reconcile_phase4_labels.py`) |
| `scripts/reconcile_phase4_labels.py` | 2c70a537ecdb | content-cluster and input-group definitions (functions reused, not modified) |

Population: 733 eligible records (frozen Phase 2 eligibility) → **548 input groups, 517 content clusters, 9 events,
0 input groups spanning events**. Provenance: all S/F/D labels are **AI-assisted, researcher-approved** (RB-04);
used under P4-01 = exploratory (researcher decision 2026-11-22).

## Per component
| Component | Units | Excluded (conflicting labels within identical texts) | Label distribution 0/1/2/3/4 | Notes |
|---|---|---|---|---|
| C1 S | 544 | 4 | 111 / 300 / 122 / 10 / 1 | classes 3–4 too rare to learn |
| C2 F | 542 | 6 | 30 / 146 / 235 / 122 / 9 | construct withdrawn in draft-0.5 |
| C3 D | 545 | 3 | 462 / 46 / 33 / 3 / 1 | 84.8 % zero; classes 3–4 negligible |
| C4 formatting | 544 (S units) | — | — | label-free; headline + body always present |

## Dependencies
Python 3.14.7, numpy 2.5.3, pandas 3.0.6, scikit-learn 1.9.1, scipy 1.18.1, joblib. Optional C3 SBERT step:
`.venv-1` with sentence-transformers, model `sentence-transformers/all-MiniLM-L6-v2` from the local cache (offline).

## Engagement and formatting data
No engagement variable exists (shares, likes, comments, views, clicks), no platform or medium field; corpus is online
news text only → engagement prediction is **NOT IMPLEMENTABLE WITH CURRENT DATA**. Visual layout/typography is not
captured by text extraction; only text-level surface features are available.

## Leakage and selection risks assessed
- Syndicated copies: handled by content-cluster-grouped folds (0 clusters in two folds, all constructs).
- Event leakage: assessed by leave-one-event-out; no cluster spans events.
- **Post-hoc selection:** the 19 Nov S eligibility register (rules set after the error review, 4 of 6 removals were
  model errors) is **not used**; the earlier S models' reported metrics (0.540 / 0.534 accuracy) are not comparable
  to these and should not be cited as unbiased.
- Label leakage: labels never enter features; the C3/C4 label-free components are fitted without labels.
- The earlier 13 Nov two-event development dataset (E001+E006) and the 19 Nov 137-group pool are superseded for v1 by
  the 9-event pool (researcher decision); they are preserved unchanged.
