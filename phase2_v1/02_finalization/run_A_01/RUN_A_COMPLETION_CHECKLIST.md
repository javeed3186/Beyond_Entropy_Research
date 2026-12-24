# Run A — Completion Checklist

Statuses: **COMPLETE** · **COMPLETE — PROVISIONAL** · **HUMAN ACTION REQUIRED** · **NOT COMPLETED** · **BLOCKED**.
An item is never marked complete merely because a file exists.

| # | Item | Status | Evidence / note |
|---|---|---|---|
| 1 | Audit of existing state (git, dataset, manifest, backups, Steps 1–4) | COMPLETE | `RUN_A_REPORT.md` §2; v0 manifest verifies; both backups match `1045fdf7…` |
| 2 | Run 01 verified against its script | COMPLETE | Rerun byte-identical in all 10 files |
| 3 | Length-ratio treatment in run 01 confirmed | COMPLETE | Sole blocker for 5 pairs (4 NPR/WGLT + 1 SNAP, all E001) |
| 4 | Researcher decision (length ratio diagnostic only) implemented as run 02 | COMPLETE — PROVISIONAL | `strategy_f_reproducible_run_02/`; run 01 preserved |
| 5 | Run 02 validation (complete link, same event, no chaining, flags, ratio not a veto) | COMPLETE | 13 built-in + 49 independent checks pass |
| 6 | Determinism of run 02 and the review package | COMPLETE | Two reruns identical (workbooks by cell content) |
| 7 | Canonical units approved | HUMAN ACTION REQUIRED | Units are algorithm proposals; 97 units review-pending |
| 8 | Pair review (48 items) | HUMAN ACTION REQUIRED | `review_packets/01_PAIR_REVIEW_BLIND.xlsx` — decisions blank |
| 9 | Text-quality review (49 items) | HUMAN ACTION REQUIRED | `review_packets/02_TEXT_QUALITY_REVIEW.xlsx` — decisions blank |
| 10 | Event-relevance review (28 items) | HUMAN ACTION REQUIRED | `review_packets/03_EVENT_RELEVANCE_REVIEW.xlsx` — decisions blank |
| 11 | laist 459–461 investigation | COMPLETE — PROVISIONAL | Evidence file in the key folder; decisions in packets (HUMAN ACTION REQUIRED) |
| 12 | Round-2 label mapping | COMPLETE — PROVISIONAL | 52 clean, 7 ambiguous re-queued; mapping is a computational proposal |
| 13 | Merge-review-recommended units (2) confirmed | HUMAN ACTION REQUIRED | Covered by pair items selected as `LENGTH_ASYMMETRY_POSSIBLE_QUOTATION` |
| 14 | Canonical-unit methodology documented | COMPLETE — PROVISIONAL | `CANONICAL_UNIT_METHODS_PROVISIONAL.md`; thresholds not validated |
| 15 | Annotation unit defined | COMPLETE — PROVISIONAL | Recommendation: canonical unit via representative pair; researcher confirmation required |
| 16 | Review-pending canonical-unit dataset | COMPLETE — PROVISIONAL | `dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv`; no researcher decisions |
| 17 | Researcher-approved canonical-unit dataset | NOT COMPLETED | Requires items 8–10 and 13 |
| 18 | Sampling frame | COMPLETE — PROVISIONAL | 498 units; 380 eligible; disjointness checks pass |
| 19 | Final research sample sizes | BLOCKED | Needs the Run C sample-size plan and α target; current sizes are placeholders |
| 20 | Independent annotators recruited | BLOCKED | Outside the repository; supervisor/researcher action |
| 21 | Supervisor approval of revised scope | HUMAN ACTION REQUIRED | No evidence of approval in the repository |
| 22 | v0 eligibility decisions re-reviewed | NOT COMPLETED | Preserved unchanged; only the 28-item relevance packet re-examines them |
| 23 | Preservation of Phase 2 v0, Steps 1–4, Phase 3, Phase 4 | COMPLETE | 141 protected files unchanged |
| 24 | No commit / push | COMPLETE | HEAD `6cbdadd`; tracked changes unchanged |
