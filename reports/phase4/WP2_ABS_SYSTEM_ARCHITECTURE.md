# WP2 — ABS System Architecture (Phase 4 v1)

Code: `scripts/phase4_abs/`. Outputs: `models/phase4_abs_v1/`. Tests: `scripts/phase4_abs/tests/`.

```
 frozen dataset (3f9c81f0…) ─┐                                   ┌─ C1 TextClassifier (S)  ─┐
 pilot_text_dataset (text) ──┼─ abs_common.load_records ─ build_units(construct) ─┼─ C2 TextClassifier (F)  ─┼─ metrics, CI, LOEO ─ outputs
 reconcile_phase4_labels.py ─┘  (hash check, eligibility,  (one row per input group;   ├─ C3 LexicalAlignment / SBERT (label-free) + TextClassifier (D)
   (cluster / group ids)         url-matched text)          conflicts excluded)        └─ C4 formatting_features (label-free)
                                                                                        composite()  → always raises ABSError
```

| Layer | Module / function | Behaviour |
|---|---|---|
| Ingestion | `abs_common.load_records` | verifies dataset SHA-256; eligibility = frozen Phase 2 decision; refuses duplicate urls, missing text or headline |
| Preprocessing / units | `abs_common.build_units` | input-group units; conflicting or missing labels excluded and written to `excluded_units_<c>.csv` |
| Splitting | `abs_common.cluster_folds`, `check_no_leakage` | whole content clusters per fold, seeded; raises on leakage |
| Components | `abs_components.TextClassifier`, `LexicalAlignment`, `formatting_features`; `comp_d_sbert.py` (separate env) | independently callable; validate inputs (`ABSError` on empty/non-string) |
| Evaluation | `evaluate_supervised`, `metrics`, `cluster_bootstrap_ci` | out-of-fold predictions, majority baseline, leave-one-event-out (refuses cluster overlap) |
| API | `score_article(headline, body, fitted)` | returns each component or `UNAVAILABLE`; never imputes; never returns a total |
| Composite | `composite()` | **always raises** (researcher decision: components only) |
| Reporting / provenance | `run_phase4_abs.py` | new output folder only; `RUN_MANIFEST.json` with input/code hashes, versions, seed, decisions |

Schemas: unit tables `units_<c>.csv` (`input_group_id, content_cluster_id, event_id, representative_record_id,
record_ids, n_records, label`); predictions `oof_predictions.csv` (+ `fold, oof_prediction, majority_baseline`);
C3 `alignment_scores.csv`; C4 `formatting_features.csv`.

Error handling: documented refusals raise `ABSError`; output folders and files use exclusive creation.
Versioning: output folder per run; code hashes in the manifest; configuration is fixed in code (no tuning).
Reproducibility controls: seed 20261122 for folds and bootstraps; logistic regression `random_state` fixed; the
SBERT step runs offline from a local model cache; a second full run is byte-identical (WP6).
