# Pair-Review Traceability Repair (V2 Phase 1, Command 10B, 2026-11-25)

**Scope:** article IDs were added to the existing 80-pair review sheet so that every labelled pair can be traced to
its two source records.

**Not done:**
- no labelling;
- no thresholds or groups;
- no SP-v1 or dataset freeze;
- no sample, no screening;
- no MinHash/LSH re-run;
- no redraw of the sample.

## Files modified
Both files are in `data/processed/v2_phase1_dedup_review_20261125/` (git-ignored). Backups of the originals are in
`data/processed/_backups/pair_review_traceability_20261125/`, with `BACKUP_SHA256.txt`.

| File | Before (SHA-256) | After (SHA-256) | Change |
|---|---|---|---|
| `PAIR_REVIEW_SHEET.csv` | 2a4e1650ea50eeba102fe9fdc0f6327adaee21c59cad78d9538dec4f0de2b201 | 0b039516c12d4cb07b6c3bb2342fb8d22e2c27bab1d7a34a4aaa867416393f38 | 2 columns inserted after `review_id` |
| `PAIR_REVIEW_SHEET.xlsx` | 2104d48b7475b780e7cd805d304a80343ed05b1e20cc30496dea657a4a51b14c | 40086a10b59fc6968d8cb8444accd407d13dddfa0903475196637555d5ef32e7 | the same 2 columns (B, C) in the `Pairs` sheet; the label drop-down moved with its column (now L2:L81); the `Instructions` sheet is unchanged |

- **New script:** `scripts/v2_phase1/pair_review_traceability_repair_20261125.py` (.venv).
- **Not modified:**
  - the decision key, the candidate file and the run summary;
  - any collection table or snapshot (`qc_states.csv` still `18c65a32…`);
  - any V1 file.

## Fields added
- `article_id_a`
- `article_id_b`

These are the registry `article_id` values (hash-derived IDs of the form `A` + 16 hex characters). They carry no
outlet, URL or date information.

## How the mapping was obtained (authoritative, key not opened)
**Basis.** The sample was generated deterministically from `NEAR_DUP_CANDIDATES_ALL.csv`:
- the seed is int(SHA-256(file)[:16], 16), recorded in `NEAR_DUP_RUN_SUMMARY.json`;
- the generation code is unchanged.

**What the repair script did:**
1. Replayed the selection **in memory** (no MinHash/LSH, nothing written).
2. Rebuilt the review sheet and the key content from that replay.
3. Accepted the mapping only because both rebuilt files were **byte-identical** to the recorded SHA-256 values:
   - the rebuilt sheet equals the existing sheet: ✓;
   - the rebuilt key content equals the recorded key hash `7ec90920…`: ✓.

   This proves the replayed article IDs are exactly the ones the original run assigned to each review ID.
4. Used the rebuilt key content only for the two article IDs. The similarity values were discarded without being
   displayed or written.

## Verification (independent check against the backups and the source tables)

| # | Check | Result |
|---|---|---|
| 1 | Exactly 80 pairs | ✓ |
| 2 | All 80 review IDs unchanged (PR-001 … PR-080, unique) | ✓ |
| 3 | Pair ordering and every original field unchanged (each new row minus the 2 added columns equals the original row) | ✓ |
| 4 | Article IDs map to source records: each ID exists in `articles.csv`; its latest snapshot headline and text equal the sheet's headline and text; event IDs consistent; a ≠ b | ✓ (80/80) |
| 5 | No article ID missing | ✓ |
| 6 | `label`, `notes`, `reviewer` and `reviewed_utc` blank in both the CSV and the workbook | ✓ |
| 7 | Decision key not opened | ✓ (see note) |
| 8 | No forbidden metadata: the only added columns are `article_id_a` and `article_id_b`; no outlet, domain, URL, date, similarity, cluster or retrieval field | ✓ |
| 9 | Workbook opens (sheets `Instructions`, `Pairs`) | ✓ |
| 10 | CSV and workbook agree (same header, same 80 rows, cell for cell) | ✓ |
| 11 | Sample not regenerated: candidate file hash unchanged (`7a21c311…`); the backed-up sheet equals the originally recorded hash | ✓ |
| 12 | Blinding intact: same visible fields as before plus the opaque article IDs; similarity remains hidden | ✓ |

**Note on check 7.**
- The key file's contents were never parsed, printed or displayed.
- The repair script does not access the file at all; it compares its replay with the hash recorded in the run
  summary.
- The validation step did compute the SHA-256 of the key file's bytes once, only to confirm the file is unchanged.
  Its hash still matches `7ec90920…`.

## Confirmations
- **Unchanged 80-pair sample:** same pairs, same order, same text. The replay is byte-identical to the original.
- **Decision key:** not opened or inspected (hash comparison only; see the note on check 7).
- **V1 untouched:** `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` SHA-256 is still
  `3f9c81f0…22513b7`; no V1 file was touched.
- **Git:** 0 staged files; no commit (HEAD is still `6cbdadd`). The modified data files are git-ignored. The new
  script and this report are untracked.

## Minor note
openpyxl printed a deprecation warning for the font-copy call used to make the two new header cells bold. The file
saved correctly, and the warning has no effect on content.
