# Phase 5 — Reason Score (RS): Feature-Only Prototype Report (v1, 2026-11-23)

**Closure status: FEATURE-ONLY PROTOTYPE — implemented and tested, but not empirically validated. No RS score exists.**

| Item | Location |
|---|---|
| Construct scope and feature dictionary (frozen before computation) | `reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md`, SHA-256 `03c2df70…` (`RS_SPEC_v1.sha256`) |
| Code | `scripts/phase5_rs/rs_features.py` (one function per feature group), `run_phase5_rs.py` |
| Tests | `scripts/phase5_rs/tests/test_rs_features.py` — **14 / 14 pass** (`models/phase5_rs_v1/test_evidence/TEST_RUN_OUTPUT_20261123.txt`) |
| Outputs | `models/phase5_rs_v1/run_20261123/`: `rs_features.csv` (548 input groups × 13 features), distributions, feature correlations, medians by event, `RUN_MANIFEST.json` (spec, input and code hashes) |
| Reproducibility | second run byte-identical (5 / 5 files, timestamps excluded) |

**Command:** `python -I -B scripts/phase5_rs/run_phase5_rs.py <new_dir>` (refuses if the frozen spec hash changes).

## Descriptive results (548 input groups; body text only)
| Feature | Median | Zero share |
|---|---|---|
| attribution verbs per 1,000 words | 11.5 | 0.09 |
| "according to" per 1,000 words | 0.0 | 0.62 |
| quoted spans per 1,000 words | 5.7 | 0.19 |
| attributed sentence share | 0.24 | 0.09 |
| named-attribution sentence share (proxy) | 0.21 | 0.10 |
| numeric sentence share | 0.29 | 0.02 |
| hedged sentence share | 0.05 | 0.39 |
| causal connectives per 1,000 words | 0.0 | 0.64 |
| contrastive connectives per 1,000 words | 1.7 | 0.43 |
| inferential connectives per 1,000 words | 0.0 | **0.97** |
| mean words per sentence | 22.8 | 0 |

## Limitations
1. RS has no theoretical definition, codebook or labels in the project; features follow the 13 Nov roadmap only.
2. Surface indicators are not reasoning quality (the roadmap's own caution).
3. "Claims per sentence" proper is not implemented (no parser, no claim annotation); only numeric/hedge proxies exist.
4. Inferential connectives are almost always absent (97 % zeros) and carry little information in this corpus.
5. The named-attribution proxy counts any non-initial capitalised word (places, acronyms) and is over-inclusive.
6. The sentence splitter is regex-based; abbreviations ("U.S.") can split sentences.
7. Supervisor approval of RS scope is outstanding.

## Blocked
RS codebook (5.6), RS target labels (5.7), scoring model and validation against held-out human labels (5.8).
