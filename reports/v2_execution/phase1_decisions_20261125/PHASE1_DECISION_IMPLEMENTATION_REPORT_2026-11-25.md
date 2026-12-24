# Phase 1 Approved Decisions: Implementation Report (V2, Command 9, 2026-11-25)

**Status:** implementation and preparation complete; stopped at the researcher-review points.

**Not done (stop conditions):**
- no near-duplicate thresholds or groups finalised;
- no dataset or sampling-frame freeze;
- no SP-v1 freeze;
- no sample, screening, annotation, re-screen or statistics;
- V1 untouched;
- nothing staged or committed.

**Backups** (git-ignored): `data/processed/_backups/phase1_decisions_20261125/`, with `BACKUP_SHA256.txt`.
- **Code and documentation:** `v2_schema.py`, `screening_workflow.py`, `index.html`, `SCREENING_INSTRUCTIONS.md`,
  `README.md`, `RELEVANCE_DECISION_GUIDE.md`.
- **Data:** `qc_states.csv` (pre-correction SHA-256 `04a99088…`), `articles.csv`.

---

## A. Decision implementation

| Decision | Implemented | Files changed | Tests |
|---|---|---|---|
| D-A event relevance | REL-1 rewritten: the target event, or a substantive consequence/response/development/impact explicitly connected to it, within the window. No headline or opening-paragraph condition; incidental or unclear relationships excluded | `SP-v1/01_RELEVANCE_CRITERIA.md` §2; `screening_workflow.py` `RELEVANCE_GUIDE`; `04_SCREENING_GUIDE.md` §2–3 | `test_consequence_is_relevant_without_code`; worked examples WX-05, WX-06 |
| D-B REL-2 | screening aid only; REL-1 decides; never overrides; the old paragraph-count wording removed from the tool | `01_…` §3; `RELEVANCE_GUIDE`; `04_…` §9 | `test_guide_served_to_screener_mentions_no_hidden_field` (no paragraph rule served); WX-12 |
| D-C short items / article status | no length rule; step 1 article-status test; `NOT_AN_ARTICLE` enabled at screening as a separate article-status code (`ARTICLE_STATUS_CODES`), distinct from the relevance codes | `screening_workflow.py` (`ARTICLE_STATUS_CODES`, `REASON_CODES`); `index.html` (codes served by the API, not hard-coded); `01_…` §1, §4 | `test_short_article_has_no_length_rule`; `test_non_article_code_is_separate_from_relevance_codes`; WX-01 to WX-04 |
| D-D pre-event | new code `REL_PRE_EVENT` (additive) in the schema and the tool; post-event implications not excluded | `v2_schema.py` `REASON_CODES`; `screening_workflow.py`; `01_…` §5 | `test_pre_event_code`; `test_rel_pre_event_is_a_valid_reason_code`; WX-07, WX-08 |
| D-E roundups | `REL_MULTI_STORY` = separate-story collections; `REL_PASSING_MENTION` = incidental; no thresholds | `01_…` §6; `RELEVANCE_GUIDE`; `04_…` §5–6 | `test_incidental_and_multi_story_codes`; WX-09, WX-10 |
| D-F scope cards | 10 neutral cards **drafted from `event_list.csv` only**; [VERIFY] markers on unverified development types | `SP-v1/02_EVENT_SCOPE_CARDS.md` | bundle integrity tests |
| D-G SP-v1 preparation | bundle with 7 components, manifest with hashes, decision log, amendment policy, freeze script; **status DRAFT_NOT_FROZEN** | `scripts/v2_screening/protocol/` (new); `PROTOCOL_VERSION = "SP-v1-DRAFT"`, carried in exports | `test_manifest_matches_bundle`; `test_tampering_is_detected`; `test_tool_reports_draft_version` |
| Exact-duplicate propagation | `exact_duplicate_propagation()`: proposals only (writes nothing). Requires same event, same body hash and same headline; blocks near-duplicates, cross-event copies, differing headlines and conflicts | `screening_workflow.py` | 4 `PropagationTests` |
| Queue, blinding, history | unchanged logic, now tested against the new states | — | `test_excluded_and_unreadable_records_never_queued`; `test_queue_remains_blinded`; `test_decision_history_preserved` |
| Instructions | tool instructions updated to SP-v1 and the blinded interface; old relevance guide marked SUPERSEDED (content kept); README criteria status updated | `SCREENING_INSTRUCTIONS.md`, `RELEVANCE_DECISION_GUIDE.md`, `README.md` | — |

## B. Record corrections
- **Script:** `scripts/v2_phase1/phase1_record_corrections_20261125.py`. It re-checks the evidence, validates on a
  temporary copy (all-or-nothing), then appends.
- **Rows:** 8 superseding QC rows, rule `PHASE1-CORRECTION-v1`, decided_by HUMAN, reviewer role
  `R1-researcher-decision`. Each note records the previous state, the superseded row, the evidence snapshot and the
  reason.
- **Checks:** append-only verified byte-for-byte against the backup; live tables valid (0 errors).
- **No retrieval of any kind.** Snapshots, attempts and articles were not modified.

| Record ID | Event | Previous state | New state | Evidence | Reason |
|---|---|---|---|---|---|
| A2b69362115b932e8 | E005 | RELEVANCE_PENDING (QC-…-06) | TEXT_PARTIAL / TEXT_PARTIAL_TEASER | publisher snapshot (79 words): "Please email to digitalsales@… for full details about this news" + agency boilerplate; usable headline | contact-for-full teaser (QC §7; same treatment as the 29 existing teasers) |
| A7299fa9c45d49971 | E002 | RELEVANCE_PENDING | TEXT_PARTIAL / TEXT_PARTIAL_TEASER | as above (identical body) | as above |
| Ae2f1ddb0dd4840b1 | E002 | RELEVANCE_PENDING | TEXT_PARTIAL / TEXT_PARTIAL_TEASER | as above (identical body) | as above |
| A403440f649d4353e | E003 | RELEVANCE_PENDING | TEXT_FAILED / BODY_MISMATCH | page headline "NZ Top NZ News Stories from NZCity"; body is a dated site listing of unrelated items captured on the retrieval day. The discovery title was an Ebola emergency story | wrong page served (TX-5) |
| A41a8ec23c9eee471 | E003 | RELEVANCE_PENDING | TEXT_FAILED / BODY_MISMATCH | same listing body | as above |
| Aaab023b842783108 | E003 | RELEVANCE_PENDING | TEXT_FAILED / BODY_MISMATCH | same listing body | as above |
| A439cf66ddd357eb6 | E002 | RELEVANCE_PENDING | TEXT_FAILED / BODY_MISMATCH | same listing body; the discovery title was the Red Fort explosion | as above |
| Ae83a4393b3c45237 | E003 | RELEVANCE_PENDING (QC-…-10) | TEXT_FAILED / UNREADABLE | publisher snapshot and Wayback capture 20260519105222 are both "JavaScript is disabled …" (46 words, page title "Client Challenge") | no usable article text recovered; removed from screening |

**Checkpoint:** **B33_phase1_record_corrections**: valid, 0 problems, append-only versus B32; manifest
`data/processed/v2_phase1_collection_20261124/manifests/L1-L3_B33_phase1_record_corrections.manifest.json`.

**Registry QC after B33:** valid (`reports/post_fallback_qc_20261124/FULL_REGISTRY_QC_after_corrections_B33.json`,
SHA-256 `43d568dc…`; new labelled file, nothing overwritten).

| State | Before (B32) | After (B33) |
|---|---:|---:|
| RELEVANCE_PENDING | 4,079 | **4,071** |
| INELIGIBLE | 566 | 566 |
| TEXT_FAILED | 979 | 984 |
| TEXT_PARTIAL | 29 | 32 |
| **Total** | 5,653 | 5,653 |

**RELEVANCE_PENDING by event:** E001 198, E002 1,743, E003 1,171, E004 14, E005 154, E006 71, E007 183, E008 253,
E009 178, E010 106.

**Expected warnings:** 6 TEXT_FAILED records keep their historical snapshots (the 5 corrected here plus
`A54eba0abf46b223c`).

## C. Duplicate review package
**No thresholds set. No groups built. No merge decisions recorded.**

**Files:** in `data/processed/v2_phase1_dedup_review_20261125/` (git-ignored; they contain publisher text).

| File | Content | SHA-256 |
|---|---|---|
| `PAIR_REVIEW_SHEET.xlsx` | **the researcher's sheet:** 80 pairs, a label drop-down with the 4 classes, notes column, instructions sheet | 2104d48b… |
| `PAIR_REVIEW_SHEET.csv` | the same content as CSV | 2a4e1650… |
| `PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv` | pair IDs, similarity, containment, band (hidden from the sheet) | 7ec90920… |
| `NEAR_DUP_CANDIDATES_ALL.csv` | all 23,699 candidate pairs with similarity evidence (no text) | 7a21c311… |
| `NEAR_DUP_RUN_SUMMARY.json` | run parameters, counts, seed | 8452ad2d… |

**Scripts:**
- `scripts/v2_phase1/neardup_review_sheet_20261125.py` (.venv-v2);
- `scripts/v2_phase1/neardup_review_workbook_20261125.py` (.venv; reads the sheet only, never the key).

**Method:**
- **Module:** the existing `v2_dedup.find_near_duplicates`, unchanged: character 5-gram shingles, MinHash with 128
  permutations (seed 1), LSH with 32 bands × 4 rows, exact Jaccard per pair.
- **Unit:** one item per exact content cluster. Exact copies are grouped separately and are not part of the review.
- **Parameters:** no-threshold sentinels `tau_low = 0`, `tau_high = 1` and `min_chars = 0`, so all LSH candidates
  are kept and none is proposed as a merge.
- **Runtime:** 681 s.
- **First attempt:** failed at the final write step (a missing output column; no data written except a 164-byte
  header file). The file was deleted, the column was added, and the run was repeated with identical inputs.

**Pool:**
- 4,071 RELEVANCE_PENDING articles after B33, forming 3,868 exact content clusters;
- 86 of those clusters have more than one member (289 articles);
- **0 cross-event exact clusters remain in the pool.**

**Candidate pairs and similarity distribution** (Jaccard; candidates only, not a random sample of all pairs):

| Band | 0.0–0.1 | 0.1–0.2 | 0.2–0.3 | 0.3–0.4 | 0.4–0.5 | 0.5–0.6 | 0.6–0.7 | 0.7–0.8 | 0.8–0.9 | 0.9–1.0 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate pairs | 4,976 | 9,983 | 1,796 | 2,027 | 1,320 | 917 | 578 | 415 | 702 | 985 | **23,699** |
| Review sample | 0 | 0 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | **80** |

- **Same-event vs cross-event:** 17,468 candidate pairs are within one event and 6,231 cross events. 4 of the 80
  sampled pairs are cross-event.
- **Low-band candidates:** the many pairs below 0.2 are LSH collisions with little shared text. They were not
  sampled, because enough higher-band pairs exist.

**Selection:**
- 10 pairs per 0.1-wide band from 0.2 to 1.0, drawn by seeded random sampling within each band;
- **seed** derived from the candidate file: int(SHA-256[:16]) = 8800529626906640937;
- the sheet order is shuffled, and similarity is **not shown**, so the score cannot dictate the label;
- outlet, URL and dates are hidden; bylines inside the text stay visible as evidence.

**Equal allocation per band is deliberate.** It calibrates the boundary between "same story" and "distinct" across
the full range. It is not an estimate of how common duplicates are.

**Labels:**
1. `1_EXACT_DUPLICATE`;
2. `2_SAME_SYNDICATED_OR_SUBSTANTIALLY_SAME_STORY`;
3. `3_RELATED_BUT_DISTINCT_ARTICLE`;
4. `4_UNCERTAIN`.

**Next, after the researcher labels the pairs** (not done here):
1. join the labels to the key;
2. derive the review bands per the approved procedure (master protocol §1.4);
3. record `dedup_decisions`;
4. build the groups.

No threshold is chosen from the score distribution alone.

## D. Cross-event duplicate decision sheet
The registry QC reports 3 exact-body clusters spanning events. Inspection of their stored snapshots, attempts and
discovery titles:

| Cluster | Members (event) | What the shared body is | Classification | Recommended action | Status |
|---|---|---|---|---|---|
| C_610c9a908a91de | A2b69362115b932e8 (E005), A7299fa9c45d49971 (E002), Ae2f1ddb0dd4840b1 (E002) | the agency's "email for full details" teaser boilerplate. The three headlines are different stories (a Cebu aftershock; two Red Fort blast stories) | **separate articles; identical body is retrieval boilerplate**, not a shared article and not a multi-event article | **do not group**; event assignments correct as discovered; members already corrected to TEXT_PARTIAL_TEASER (B) | resolved: out of the screening pool |
| C_562d2436f8efea | A403440f649d4353e, A41a8ec23c9eee471, Aaab023b842783108 (E003), A439cf66ddd357eb6 (E002) | a site "top stories" listing captured on the retrieval day; discovery titles were distinct Ebola and Red Fort articles | **separate articles; wrong page served** | **do not group**; event assignments correct; members corrected to BODY_MISMATCH (B) | resolved: out of the screening pool |
| C_4bb727d0899a92 | A105db4d92290760e, Aba89ea7c51077523, Ae3630d0b726e39c6 (E001), A7e47e7d5d6094d42 (E009) | a video-site programme menu (navigation text); headlines are distinct video items | **separate items; non-article boilerplate** | **do not group**; already INELIGIBLE / NOT_AN_ARTICLE (existing automated rule); no change | resolved: never in the pool |

- **No genuine multi-event article and no erroneous event assignment was found.**
- **Original event assignments and histories are unchanged.**
- **After the corrections, no cross-event exact cluster remains in the RELEVANCE_PENDING pool** (see C).
- **Unresolved:** none. The researcher may confirm the "do not group" actions as part of the dedup approval.

## E. SP-v1 draft bundle
- **Location:** `scripts/v2_screening/protocol/SP-v1/`.
- **Manifest:** `MANIFEST.json`, status **DRAFT_NOT_FROZEN** (SHA-256 `688a8522…`).
- **Builder and verifier:** `scripts/v2_screening/protocol/build_sp_manifest.py` (`--verify` passes; `--freeze` not
  run).

| Component | Content | SHA-256 |
|---|---|---|
| 01_RELEVANCE_CRITERIA.md | criteria, decision hierarchy, article-status, pre-event, roundup, ambiguity and propagation rules | 6af9fc8ad73e47f6733488e82902cc0de1673cffa7ad01382f70aefc4f1578c0 |
| 02_EVENT_SCOPE_CARDS.md | 10 scope-card drafts | 514e3cbd3fd49d733f3ed697ffc8fda8e73b3cbaca6e0fb04f2ae2d30fc51007 |
| 03_REASON_CODES.csv | reason-code table (5 screening codes) | a87fd8dc41eac21a11846346c7d85c155323a287f7a55f27a0fefdb05055d917 |
| 04_SCREENING_GUIDE.md | researcher-facing screening guide (Part 6, items 1–10) | b936bf598a54ca7b950aba82289d7c939d9bf9107246c05dd3fc399dd54e30d3 |
| 05_AMENDMENT_POLICY.md | freeze, decision-change and amendment policy | b06cc806e568e366063eed4d68d71d4a3d5b6af4c6fb0896e9290198add9d30d |
| 06_DECISION_LOG.md | decision log (8 entries; pending items) | 0ea6b833608a09f9da26ebd5ea4c97801b68ec8ffe20418e45b072a5e75f6831 |
| 07_WORKED_EXAMPLES.json | 12 synthetic examples of the code mapping (machine-checked) | a9787f33287cb9d06fec9ba57b8df33f2e08997f8a0193d47e267a2d1371e486 |

**Reason codes and decision hierarchy:**
- step 1: `NOT_AN_ARTICLE`;
- step 2: `REL_MULTI_STORY`, `REL_PRE_EVENT` (new), `REL_PASSING_MENTION`, `REL_OFF_EVENT`.

All are used with the decision NOT_RELEVANT. RELEVANT and UNCERTAIN carry no code.

**Scope cards:** drafted only from the register; nothing was externally verified. The [VERIFY] items, especially
E004's register note "pending relevance and coverage validation", need researcher review before the freeze.

## F. Tests
| Suite | Command | Passed | Failed |
|---|---|---:|---:|
| Screening (17 existing + 18 new in `test_sp_v1_decisions.py`) | `.venv/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_screening/tests` | **35** | 0 |
| Data layer (56 existing + 5 new in `test_phase1_decisions_20261125.py`) | `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_data/tests` | **61** | 0 |
| Soft-block fallback (existing) | `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_phase1/tests` | **6** | 0 |
| **Total** | | **102** | **0** |

- **Baseline before changes:** all three suites OK (17 / 56 / 6).
- **One intermediate failure:** an existing screening test matched the old error wording. It was fixed by restoring
  that wording in the message, not by editing the test.
- **Coverage:** not available (the `coverage` package is not installed; none was installed).
- **Command 9 test requirements:** all 13 covered:
  1. short articles;
  2. pre-event;
  3. consequences;
  4. incidental mentions;
  5. multi-story;
  6. exact propagation;
  7. near-duplicate non-propagation;
  8. cross-event safeguard;
  9. bundle integrity and tamper detection;
  10. blinding;
  11. exclusion of excluded or unreadable records from the queue;
  12. history preservation;
  13. the schema correction pattern.
- **What the tests cannot do:** they check the tool's encoding of the rules. They cannot test human relevance
  judgement.
- **V1 untouched:**
  - `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` SHA-256 = `3f9c81f0…22513b7` (unchanged);
  - no V1, `phase2_v1/`, `Phase2_Final/`, `Phase3_Analysis/` or `stage1_pilot_reliability/` file was modified;
  - the codebook was not modified.

## G. Git status
- **Staged files:** 0. **New commit:** none; HEAD is still `6cbdadd`. **Deleted tracked files:** none.
- **Why git status can't separate edits from new files here:** the V2 script folders were never committed, so git
  reports every file in them as untracked (`??`). The list below therefore comes from this task's own record.
- **`collect_gdelt.py` (`M`):** modified before this session; not touched.

**Existing files modified (all backed up first):**
- `scripts/v2_data/v2_schema.py` (REASON_CODES + `REL_PRE_EVENT`);
- `scripts/v2_screening/screening_workflow.py`, `index.html`, `SCREENING_INSTRUCTIONS.md`, `README.md`,
  `RELEVANCE_DECISION_GUIDE.md`.

**Data, append-only:**
- `qc_states.csv` (+8 rows; SHA-256 now `18c65a32…`);
- `reports/v2_execution/phase1_collection_20261124/CHECKPOINTS.jsonl` (+1 checkpoint, B33).

**New files:**
- `scripts/v2_phase1/phase1_record_corrections_20261125.py`, `neardup_review_sheet_20261125.py`,
  `neardup_review_workbook_20261125.py`;
- `scripts/v2_screening/protocol/build_sp_manifest.py` and `protocol/SP-v1/` (7 components + `MANIFEST.json`);
- `scripts/v2_screening/tests/test_sp_v1_decisions.py`;
- `scripts/v2_data/tests/test_phase1_decisions_20261125.py`;
- `reports/v2_execution/phase1_decisions_20261125/PHASE1_DECISION_IMPLEMENTATION_REPORT_2026-11-25.md`;
- `reports/post_fallback_qc_20261124/FULL_REGISTRY_QC_after_corrections_B33.json` and
  `TEXT_DIAGNOSTICS_RELEVANCE_PENDING_after_corrections_B33.csv`;
- the B33 manifest;
- git-ignored: the dedup review folder and the backup folder.

## H. Deviations
1. **Codebook not modified.** Command 9 Part 1 lists "codebook" among the places to implement the decisions. The
   annotation codebook (`phase2_v1/…/draft-0.5`) governs Phase 2, not screening, and it is a protected file under the
   standing constraints. SP-v1 records it by reference only.
2. **QC protocol document not edited.** `REL_PRE_EVENT` is added to `v2_schema.REASON_CODES` and to the SP-v1 code
   table, not to the planning report `PHASE1_V2_ARTICLE_QC_PROTOCOL_20261124.md` ("do not overwrite existing
   reports"). SP-v1 supersedes its §1 for screening.
3. **`NOT_AN_ARTICLE` is recorded with the decision NOT_RELEVANT**, distinguished by its code (`ARTICLE_STATUS_CODES`)
   rather than by a fourth decision value. This avoids changing the decision vocabulary, exports and progress logic.
   The code, not the decision label, separates article status from relevance.
4. **Near-duplicate candidate generation** uses the no-threshold sentinels `tau_low=0, tau_high=1, min_chars=0`,
   because the existing module requires values. These are not thresholds. See C.
5. **Review sheet hides outlet, URL and dates.** It shows text only, so that screening blindness is not compromised
   by the dedup review; bylines in the text remain visible as evidence. The similarity scores are in a separate key
   file.
6. **Registry-QC output** went to the existing `reports/post_fallback_qc_20261124/` folder, as new labelled files
   (`…_after_corrections_B33.*`) written by the existing read-only verification script. Nothing was overwritten.
7. **Additional changes not explicitly listed in Command 9:**
   - `README.md` and `RELEVANCE_DECISION_GUIDE.md` were updated (a status line, and a SUPERSEDED banner with the old
     content kept);
   - `index.html` now takes its code list from the API.
8. **The near-duplicate run was executed twice.** The first run failed at its final write because of my
   missing-column bug, leaving only a header-only output file. I deleted that file, fixed the script and re-ran it on
   unchanged inputs (see C).
