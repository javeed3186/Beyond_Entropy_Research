# Phase 4 v1 — Reproducibility

Run from the repository root. Outputs go to new folders (existing folders are refused).

```
# optional C3 SBERT similarity (separate environment, offline model cache)
set HF_HUB_OFFLINE=1
.venv-1\Scripts\python.exe -B scripts/phase4_abs/comp_d_sbert.py models/phase4_abs_v1/<new>_sbert.csv
# all components, evaluations, audits
python -I -B scripts/phase4_abs/run_phase4_abs.py models/phase4_abs_v1/<new_run> --sbert models/phase4_abs_v1/C3_sbert_similarity_input.csv
# tests
python -I -B -m unittest discover -s scripts/phase4_abs/tests -v
```

| Item | Value |
|---|---|
| Seed | 20261122 (folds, bootstraps, logistic regression `random_state`) |
| Folds | 5, grouped by content cluster |
| Bootstrap | 1,000 resamples of content clusters |
| LOEO threshold | events with ≥ 20 single-event units |
| Classifier | TF-IDF word 1–2 grams, min_df 2, sublinear tf, max 20,000 features; LogisticRegression C = 1.0, class_weight balanced, max_iter 5,000 |
| Alignment | TF-IDF 1–2 grams, English stop words; lead = first 3 sentences; SBERT all-MiniLM-L6-v2 (max 256 tokens) |
| Environment | Python 3.14.7, numpy 2.5.3, pandas 3.0.6, scikit-learn 1.9.1, scipy 1.18.1 (SBERT step: `.venv-1`) |
| Input hashes | dataset 3f9c81f001a6…, texts 6cebb5b054e8…, reconcile script 2c70a537ecdb…, SBERT CSV (in manifest) |
| Code hashes | recorded in `run_20261122b/RUN_MANIFEST.json` |

Verification performed: a second full run reproduced all 25 output files byte-for-byte (timestamps excluded).
The SBERT CSV was produced once and is an input to the main run (not re-generated in the check).
