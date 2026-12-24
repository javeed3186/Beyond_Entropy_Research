---
name: ber-safe-data-change
description: Use before changing any Beyond Entropy V2 data file — collection tables (qc_states, articles, retrieval_attempts, lang_qc), text_snapshots.jsonl, screening packages, dedup review files, or any record correction. Enforces backup with hashes, dry run on a temporary copy, append-only verification, checkpoint, labelled registry QC and V1 integrity check.
---

# Safe V2 data change

**Applies to:**
- `data/processed/v2_phase1_collection_20261124/` (`tables/*.csv`, `text_snapshots.jsonl`, `manifests/`);
- `data/processed/v2_phase1_screening/`;
- `data/processed/v2_phase1_dedup_review_*/`;
- any file a later command names as V2 data.

**Never applies to V1.** V1 data is never changed (see `ber-project-guardrails`).

## Procedure (do every step; report each one)
1. **Authority:** confirm that the current command explicitly approves this change and its scope (which records,
   which states). If the scope is ambiguous, stop and ask.
2. **Inspect first:**
   - read the current state, retrieval history and stored evidence of every target record;
   - correct only what the evidence supports;
   - never infer content and never re-retrieve unless the command authorises it.
3. **Back up:**
   - copy every file you will modify to `data/processed/_backups/<task>_<YYYYMMDD>/`, which is git-ignored (never back
     up publisher text into a tracked folder);
   - write `BACKUP_SHA256.txt` in that folder;
   - create the backup directory with `exist_ok=False`, so an earlier backup is never overwritten.
4. **Write the change as a script:** a new, dated file under `scripts/v2_phase1/`, with a dry-run default and an
   `--apply` flag.
   - **The script checks:** each record's current state and the evidence (for example a body prefix or hash), and
     aborts with "nothing written" on any mismatch.
   - **Corrections are superseding rows:** a superseding `qc_states` row (QC protocol §16) with:
     - `supersedes_qc_row_id` = the current row;
     - a mandatory `note` (previous state, evidence, reason, the approving command);
     - `decided_by=HUMAN` and `reviewer_role=R1-researcher-decision` when the researcher decided;
     - a dated `rule_id` (for example `PHASE1-CORRECTION-v1`).
   - **Validate before writing:** build all rows, then validate them on a **temporary copy** of the tables with
     `v2_schema.append_rows` and `v2_schema.validate_dir`. All-or-nothing.
5. **Dry run:** run without `--apply` and show the counts. Then apply.
6. **Verify append-only:** the live file must start byte-for-byte with the backup (`cmp` on the backup length) and
   must validate (`validate_dir` valid, 0 errors).
7. **Checkpoint:**
   `.venv-v2/Scripts/python.exe -I -B scripts/v2_phase1/collect_v2_phase1_20261124.py verify <Bnn_label>`.
   It must report valid, 0 problems, `append_only_vs_previous: true`. Use the next B-number after the last entry in
   `reports/v2_execution/phase1_collection_20261124/CHECKPOINTS.jsonl`.
8. **Registry QC with a new label:**
   `.venv-v2/Scripts/python.exe -I -B scripts/v2_phase1/phase1_verification_20261124.py registry <label>`.
   It writes label-specific files and refuses to overwrite. Report the state counts before and after; they must sum
   to the unique-article total.
9. **Tests:** run skill `ber-run-tests`.
10. **V1 integrity:** recompute the SHA-256 of
    `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`. It must equal
    `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7`.
11. **Git:** stage and commit nothing. Report `git diff --cached --name-only` (expected empty) and HEAD.

## Hard rules
- Append-only. Never edit or delete existing rows, snapshots, attempts, checkpoints or manifests.
- Never overwrite an existing report or audit file; use labelled, exclusive-create outputs (`open(..., "x")`).
- Never open a file that the researcher has marked as a key not to be opened, for example
  `PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv` or `stage1_pilot_reliability/PRIVATE_key_do_not_share.csv`.
  Verify such files by hash comparison only.
- If you discover an unexpected file change, a dependency conflict or a security issue: stop and report it. Do not
  improvise.
- Disclose any mistake, for example an overwritten audit file or a failed run, in the report's Deviations section.
