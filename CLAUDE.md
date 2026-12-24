# Beyond Entropy Research — guide for Claude Code

The researcher works alone: they are the single screener and annotator. Work arrives as numbered commands
("Command N"), each with its own scope and STOP conditions. Do exactly that scope, then stop.

## Project skills
| Skill | Use it for |
|---|---|
| `ber-status-report` | every substantial reply (status header; V1 and V2 reported separately) |
| `ber-project-guardrails` | the standing rules: V1 protection, privacy, access controls, AI-label integrity, git |
| `ber-safe-data-change` | any change to V2 data |
| `ber-run-tests` | after any code change |

A PreToolUse hook (`.claude/hooks/ber_guard.py`) blocks edits to V1 material and any reading of the two never-open
key files.

## Versions and phases
- **V1:** the completed pilot. Protected; never modify.
  - frozen dataset: `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` (SHA-256 `3f9c81f0…22513b7`);
  - annotation and codebook: `phase2_v1/`, `stage1_pilot_reliability/`;
  - Phase 3: `Phase3_Analysis/`;
  - V1 model runs: `models/phase4*`, `models/phase5_rs_v1`, `models/phase6_v1`;
  - reproduction: `REPRODUCE.md`.
- **V2:** six phases: 1 Data → 2 Annotation → 3 Statistics → 4 ABS → 5 RS → 6 Experiments. **Phase 1 is in
  progress.** Check the latest report in `reports/v2_execution/` for the current state.

## V2 code and data map
| What | Where |
|---|---|
| Data layer (IDs, schema/validator, dedup, manifests, language) | `scripts/v2_data/` (tests: `scripts/v2_data/tests/`) |
| Phase 1 collection, archive fallback, verification, corrections, dedup review | `scripts/v2_phase1/` |
| Blinded screening tool + SP-v1 protocol bundle | `scripts/v2_screening/`, `scripts/v2_screening/protocol/SP-v1/` |
| Collection tables (append-only) | `data/processed/v2_phase1_collection_20261124/tables/` + `text_snapshots.jsonl` |
| Checkpoints | `reports/v2_execution/phase1_collection_20261124/CHECKPOINTS.jsonl` (+ `manifests/`) |
| Backups (git-ignored) | `data/processed/_backups/<task>_<date>/` |
| Reports (never overwrite; new dated folder each time) | `reports/v2_execution/`, `reports/post_fallback_qc_20261124/`, `reports/phase1_decision_session/` |
| Planning framework | `reports/research_planning/` |

## Python environments (never modify; never `pip install` into them)
| Environment | Contents | Used for |
|---|---|---|
| `.venv-v2` | CPython 3.14.7, trafilatura 2.2.0, langdetect 1.0.9, requests | V2 collector, QC, verification; `v2_data` and `v2_phase1` tests |
| `.venv` | mediacloud client, openpyxl, matplotlib | screening tool and its tests; Excel files; figures |
| `venv/`, `.venv-1/`, `.venv-2/` | older environments | leave untouched |
| `C:\Users\abdul\.local\share\skillspector\venv` | SkillSpector 2.13.7 | scan third-party skills (`--no-llm`) |

- **How to run Python:** always run from the repository root with `-I -B`.
- **Shell:** the Bash tool is Git Bash; use forward slashes.

## Hard rules (details in `ber-project-guardrails`)
- **Git:** no staging, commits or pushes unless the current command asks.
- **Never overwrite** existing reports.
- **Collection:** no GDELT requests; no new retrieval or archive requests unless authorised.
- **AI labels** are never ground truth.
- **Blinded screening:** outlet, URL, dates and duplicate metadata stay hidden from the screener.
- **Stop and report** on unexpected file changes, dependency conflicts or security issues.
