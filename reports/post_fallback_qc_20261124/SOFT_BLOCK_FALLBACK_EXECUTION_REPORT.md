# Soft-Block Fallback: Execution Report (2026-11-24, updated after execution)

**Authority:** researcher decisions, Command 7:
- (1) validator aligned with QC protocol §16;
- (2) a bounded fallback mode for exactly the 65 approved records;
- (3) the 5 IndieWire records eligible as technical extraction failures, subject to access-restriction checks.

**Status: EXECUTED.** Stages A–D are complete, with one checkpoint (**B32**).

**History of this report:** the first version recorded that execution had stopped pending approval. It is superseded
by this report. Its list of 65 records and eligibility analysis are carried forward into the sections below.

---

## Stage A: backups, code changes, tests
**Backups:** `data/processed/_backups/softblock_fallback_20261124/` (git-ignored), with `BACKUP_SHA256.txt`; all 9 files
verified.
- **Code:** `v2_schema.py`, `test_v2_data.py`, `archive_fallback_20261124.py`, `collect_v2_phase1_20261124.py`.
- **Data:** `qc_states.csv`, `retrieval_attempts.csv`, `lang_qc.csv`, `text_snapshots.jsonl`,
  `relevance_prescreen.csv`.

**Code files changed:**

| File | Change | Authority |
|---|---|---|
| `scripts/v2_data/v2_schema.py` | supersession rule aligned with QC protocol §16: a superseding row (mandatory note; current row only; append-only; valid enum; reason-code rules unchanged) may set any state. Forward transitions after a correction are still validated | Decision 1 |
| `scripts/v2_data/tests/test_v2_data.py` | one assertion updated to the §16 behaviour; 6 new tests (`TestProtocolSupersession`) | Decision 1 |
| `scripts/v2_phase1/archive_fallback_20261124.py` | the existing per-record archive logic moved unchanged into shared functions (`_make_ia_get`, `_attempt_one`). New `correct-softblock` (batch validated on a temp copy; all-or-nothing) and `run-softblock`. **The list is locked by SHA-256 (`791a6e36…`) and count (65); no IDs are accepted from the command line**; access-restriction checks run before any request | Decision 2 |
| `scripts/v2_phase1/tests/test_softblock_fallback.py` (new) | 6 synthetic tests with no network | Decision 2 |
| `scripts/v2_phase1/collect_v2_phase1_20261124.py` | **one-line ID fix**, needed to run the existing QC on corrected records: `lang_qc_id` is now numbered per QC run (`LQ-<id>-1` for first-time QC, unchanged; `-2` after a correction) to avoid a duplicate primary key. No QC logic changed | necessary for Stage D; disclosed |
| `scripts/v2_phase1/phase1_verification_20261124.py` (read-only audit script) | registry invariant corrected to one `lang_qc` row per AUTO_QC run; outputs now written to label-specific files (see Anomaly 3) | audit tooling |

**Tests before and after:**

| Suite | Before | After |
|---|---|---|
| Phase 1A data layer | 50 / 50 OK | **56 / 56 OK** (1 assertion updated, 6 added) |
| Screening workflow | 17 / 17 OK | **17 / 17 OK** |
| Soft-block fallback (new) | — | **6 / 6 OK** |
| Live tables under the new validator | — | valid, 0 errors |

**Targeted tests required by Command 7 (all passing):**
- a valid superseding correction with a reason;
- a correction without a reason rejected;
- history preserved;
- an invalid state rejected;
- only the current row may be superseded;
- forward transitions validated after a correction;
- a state that needs a reason code still needs one;
- the approved list is checked by hash and count;
- a correction batch is rejected atomically when any record is invalid;
- records outside the approved list are not processed;
- restricted records (robots, explicit access denial) are not requested;
- a reCAPTCHA footer alone is not treated as a restriction;
- publisher rows are preserved byte-identical;
- archive attempts are recorded separately;
- duplicate archive attempts are rejected;
- nothing is requested without the correction.

## Stage B: state corrections
- **Rows:** 65 superseding rows (rule `SOFTBLOCK-CORRECTION-v1`, `decided_by=HUMAN`,
  `reviewer_role=R1-researcher-decision`), RELEVANCE_PENDING → RECOVERY_PENDING.
- **Content of each note:** the previous state, the superseded row ID, the soft-block category, and the decision
  reference.
- **Validation:** a dry run validated the whole batch on a temporary copy of all tables, then it was appended. The
  tables validated afterwards; the original rows are kept as history.

## Stage C: bounded fallback (one attempt maximum)
| | Count |
|---|---:|
| Approved records | 65 |
| Eligible after access-restriction checks | **65** (none was robots-disallowed, paywall-marked or explicitly access-denied) |
| Attempted | **65** (one each; 65 WAYBACK rows; max 1 per article) |
| Not attempted / restricted | **0** |
| Recovered (archive text extracted) | **64** |
| Failed: no 200 capture on or before pubdate + 2 d | **1** (`A54eba0abf46b223c`, E003) → TEXT_FAILED_NO_ARCHIVE |
| Archive-side blocked / paywall / HTTP error | 0 |

- **Capture lag** (capture date minus pubdate): 0 days 3; 1 day 48; 2 days 13.
- **Publisher attempt rows:** unchanged (65 rows, outcome OK/200).
- **Run log:** `reports/v2_execution/phase1_collection_20261124/SOFTBLOCK_FALLBACK_LOG.json` (SHA-256 prefix
  `09bdd4f57d642b71`).

## Stage D: extraction, QC, checkpoint
- **Extraction:** the 64 recovered texts have a median of 1,028 words (minimum 46).
- **QC:** the existing collector QC (`qc <event>`) ran on all 64:

  | Outcome | Count |
  |---|---:|
  | Relevance-pending | 62 |
  | Automatically ineligible (`LANG_NON_ENGLISH`, by the existing rule) | 2 (`A676204759765805d`, `A984554f62bfc5f6d`) |

- **Checkpoint:** **`B32_softblock_fallback_qc`**, valid, 0 problems, append-only versus the previous checkpoint;
  manifest `data/processed/v2_phase1_collection_20261124/manifests/L1-L3_B32_softblock_fallback_qc.manifest.json`.

## Exact 65-record reconciliation
| Final state | n |
|---|---:|
| RELEVANCE_PENDING (archive text, passed automated QC) | 62 |
| INELIGIBLE / LANG_NON_ENGLISH | 2 |
| TEXT_FAILED / TEXT_FAILED_NO_ARCHIVE | 1 |
| **Total** | **65** |

**By event (approved → recovered):** E001 4→4; E002 2→2; E003 46→45; E006 4→4; E008 3→3; E009 5→5; E010 1→1.

## Cumulative dataset reconciliation (after B32)
**Totals:**
- discovery hits 5,690; unique articles 5,653;
- articles with text 4,675 (latest source: publisher 4,192, archive 483);
- **RELEVANCE_PENDING 4,079**; INELIGIBLE 566; TEXT_FAILED 979; TEXT_PARTIAL 29 (sum 5,653 ✓).

**Change from before this task:** RELEVANCE_PENDING −3; INELIGIBLE +2; TEXT_FAILED +1. The archive share of text rises
by 64.

| Event | Hits | Unique | Text | Publisher / archive | Relevance-pending | Ineligible | Text failed | Teaser |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| E001 | 267 | 267 | 211 | 190 / 21 | 198 | 12 | 56 | 1 |
| E002 | 2,353 | 2,353 | 1,927 | 1,907 / 20 | 1,746 | 179 | 426 | 2 |
| E003 | 1,795 | 1,762 | 1,416 | 1,156 / 260 | 1,175 | 222 | 347 | 18 |
| E004 | 17 | 17 | 15 | 13 / 2 | 14 | 1 | 2 | 0 |
| E005 | 159 | 159 | 157 | 154 / 3 | 155 | 1 | 2 | 1 |
| E006 | 91 | 91 | 74 | 63 / 11 | 71 | 3 | 17 | 0 |
| E007 | 241 | 241 | 219 | 177 / 42 | 183 | 36 | 22 | 0 |
| E008 | 349 | 349 | 324 | 304 / 20 | 253 | 71 | 25 | 0 |
| E009 | 260 | 258 | 205 | 122 / 83 | 178 | 22 | 53 | 5 |
| E010 | 158 | 156 | 127 | 106 / 21 | 106 | 19 | 29 | 2 |

**Full-registry QC after B32:** valid (`FULL_REGISTRY_QC_after_softblock_B32.json`, SHA-256 prefix `cf90735de1141ce1`).
One expected warning: the failed record keeps its original publisher (wall) snapshot as history.
- Exact-duplicate clusters: 108 (339 articles), of which 3 cross events.

## Anomalies and remaining decisions
1. **One archive copy is still a script wall.** `Ae83a4393b3c45237` (46 words, "JavaScript is disabled…", capture
   `20260519105222`) was recovered but the archived page is itself a wall. It is now RELEVANCE_PENDING with non-article
   text. **[Researcher decision]** Close it via a superseding row (for example `TEXT_FAILED`, reason
   `TEXT_FAILED_NO_ARCHIVE` or `UNREADABLE`), or leave it to screening. It was not acted on.
2. **IndieWire (5).** The archived texts (410–1,281 words) *begin* with the same newsletter-form wording, but their
   length indicates article text follows. Treated as recovered; no action proposed beyond normal screening.
3. **Audit-file overwrite (disclosed).** Re-running the read-only registry check during reconciliation **overwrote**
   two earlier audit files in this folder: `FULL_REGISTRY_QC.json` (previous SHA-256 prefix `e63ad7d43a89fe08`) and
   `TEXT_DIAGNOSTICS_RELEVANCE_PENDING.csv` (previous `71db84c78d2a0bd1`). The earlier contents are not recoverable.
   Their key figures are preserved in `POST_FALLBACK_VERIFICATION_AND_QC_2026-11-24.md` (§C, §E). The script now
   writes label-specific files with exclusive creation, so this cannot recur.
4. **Still open** (unchanged by this task):
   - 3 contact-for-full teasers and 4 body-mismatch records (closure plan items 2–3);
   - the optional pass over short texts;
   - near-duplicate and syndication thresholds;
   - screening decisions D-A to D-G;
   - workload decisions W-1 to W-7;
   - `SCREENING_INSTRUCTIONS.md` is out of date with the blinded screening tool.

**Not done (hard stop):** no screening, sampling, frame freeze, package rebuild, codebook or criteria change, commit or
push.
