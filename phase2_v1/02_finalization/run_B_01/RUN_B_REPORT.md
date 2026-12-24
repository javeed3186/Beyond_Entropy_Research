# Run B Report — Phase 2 Annotation Audit

**Status: RUN B — ANNOTATION AUDIT COMPLETE. Labels unchanged. Independent inter-annotator reliability is not established.**

Date: 2026-11-21 · Outputs: `phase2_v1/02_finalization/run_B_01/` ·
Generator: `scripts/phase2_v1_runB_annotation_audit.py` (SHA-256 `5c209318bd6b631f…`) · Nothing committed.

---

## 1. Executive summary

The 759 Phase 2 v0 labels are **complete and well-formed, but they are not human annotations and were not
produced the way the codebook prescribes.**
- Every S/F/D value is an integer from 0 to 4, and every blank is accounted for.
- Every label is AI-assisted: 389 are unvalidated carried-forward AI drafts, 352 were batch-accepted on the
  strength of keyword-scan rationales, and 18 are still pending.
- Identical texts received different labels in 8 of 31 exact-duplicate clusters, 171 records in all. In every
  case the conflict already existed in the original AI draft.
- No independent judgement exists anywhere. Reliability cannot be calculated.

## 2. Inputs (read-only)

Phase 2 final dataset (`3f9c81f0…`), AI draft, annotation batch, human-annotation master and 26 batch files,
calibration sample, AI draft, review worksheets, confirmed file, 2026-11-01 workbook and blind packet, and
Run A run 02 membership and sampling frame. All hashes are in `run_B_audit_summary.json`.

## 3. Label completeness (all 759 records)

| | S | F | D |
|---|---:|---:|---:|
| Valid integer 0–4 | 733 | 733 | 732 |
| Blank | 26 | 26 | 27 |
| Malformed / non-integer / out of range | 0 | 0 | 0 |

- Blanks are the **26 excluded records** (all three labels) plus **record 707** (included; D left blank
  because the body is truncated, as the codebook requires).
- The recorded `final_score_triplet_status` matches the observed labels for all 759 records.
- No label sits on an excluded record, and no included record has an unexplained blank.
- `reason_score` and `confidence` are absent from the final dataset and blank in every working file.

Included-record distributions:

| | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| S | 200 | 361 | 161 | 10 | 1 |
| F | 36 | 193 | 329 | 166 | 9 |
| D | 641 | 54 | 33 | 3 | 1 |

## 4. Provenance

| Provenance class | Records |
|---|---:|
| AI draft carried forward, `NOT APPROVED` | 389 |
| AI proposal batch-accepted (`ACCEPT_ALL_BATCHES`) | 352 |
| AI proposal pending review, `NOT APPROVED` | 18 |
| Independent human annotation | **0** |

- **Final labels equal the original AI draft** (codebook 0.2) for 692 S, 702 F and 715 D of the 733 included
  records.
- **Rationale types (S):** 389 carried forward unvalidated; 276 keyword-scan retained the prior score; 59
  keyword-scan assigned a new score; 17 keyword-scan raised the score; 18 existing provisional. F and D are
  similar (`ANNOTATION_PROVENANCE_AUDIT.csv`).
- **Consistency check passed:** where a rationale states a score (S 335, F 352, D 348 rationales), it equals
  the final label (0 mismatches).
- **Batches:** 26 batch files exist, and every record lies inside its batch's record range.
- **Semantic review** is `NOT_COMPLETED_IN_THIS_PASS` for all 759, yet every record is `FINALIZED`.

## 5. Duplicate-body label conflicts (`DUPLICATE_LABEL_CONFLICTS.csv`)

**Exact-duplicate bodies:** 8 of 31 multi-record clusters (171 records) have conflicting labels: S in 4, F in 6,
D in 2. In 6 of the 8, the headline is also the same once station or site branding is removed. Those inputs
were identical, and the codebook gives no basis for different scores (§4.1 forbids using publisher, URL or
event label).

| Cluster | Event | Records | Headlines (after branding removed) | S | F | D | Codebook permits difference? |
|---|---|---:|---:|---|---|---|---|
| `C_de865dc6a9bbe409` (iHeart) | E001 | 80 | 1 | 0:80 | **1:26; 2:54** | **0:77; 1:3** | No (identical input) |
| `C_21493376f8e246a4` | E006 | 18 | 2 | **1:4; 2:14** | **1:4; 3:14** | 0:18 | S possibly; F limited |
| `C_59c676b508eb11b2` | E006 | 18 | 1 | 2:18 | **2:11; 3:7** | 0:18 | No |
| `C_72029bd4e46cb1e9` | E008 | 15 | 1 | 1:15 | **2:8; 3:7** | 0:15 | No |
| `C_ebc275fc79a2fa07` | E009 | 15 | 3 | **0:6; 1:3; 2:6** | **1:14; 2:1** | 0:15 | S possibly; F limited |
| `C_1615bcc562ce7020` | E001 | 11 | 1 | 1:11 | **2:3; 3:8** | 0:11 | No |
| `C_a2972770f6d23977` | E001 | 10 | 1 | **0:6; 1:4** | 2:10 | **0:6; 1:4** | No |
| `C_739a7b7aec8c1ee1` | E006 | 4 | 1 | **1:1; 2:3** | 2:4 | 0:4 | No |

**The 80-record iHeart cluster:** identical 1,679-character body on 80 station sites, with 17 headline variants
that differ only by station branding.
- F = 1 for records 92–94 and 190–212; F = 2 for 95–109 and 151–189. D = 1 for 92–94 only.
- All 80 final F labels equal the original AI draft.
- All 80 records were "accepted", with rationales recording the same cue evidence ("1 distinct cue type")
  whether F = 1 or 2 was retained.
- The split doesn't follow the 30-record batch boundaries: batches 090–119 and 180–209 each contain both values.

**Patterns, with the cause not determinable:**
- Every conflict was already present in the AI draft (S 4/4, F 6/6, D 2/2), and the acceptance pass kept it.
- Labels are constant within contiguous ranges of record IDs and change between ranges.
- These patterns fit identical texts being scored separately at different times. The AI process is
  undocumented (model, prompt and order are unknown), so **the cause cannot be determined**.
- Whether contextual information could explain a difference was assessed against the codebook only (column
  `*_codebook_permits_difference`). No contextual field explains the identical-input conflicts.

**Near-identical (edited-copy) units:** 13 of Run A's 26 provisional multi-body units contain label
differences (S 6, F 9, D 2). Some difference is expected because the bodies differ; these units are not yet
human-confirmed.

**Eligibility conflict:** exact cluster 746/748 (identical body) has one record eligible and one excluded in v0.

## 6. Codebook findings (`CODEBOOK_VERSION_AUDIT.md`)

- No text of draft-0.1 exists. Draft-0.2 exists in 3 identical copies. Draft-0.3 exists in 4 variants (3
  hashes) in a git-ignored folder.
- Every record carries three different version tags across files (0.3 / 0.2 / 0.1). Labels made under 0.2 are
  tagged 0.3.
- The S, F and D definitions are identical in 0.2 and 0.3.
- **S is truth-dependent** ("than the available evidence supports").
- Unresolved anchors: S headline weighting; F recurrence and competing explanations; D contradiction
  threshold, the 2/3 boundary and live-blog headlines.
- Missing rules: quoted speech, satire and opinion, hedging, attribution, question headlines.
- Practice contradicts the codebook: batch rather than record-level approval; 407 unapproved labels presented
  as final; keyword scans of the headline and opening instead of whole-article judgement; scores for corrupted
  record 559 made with outside information.

## 7. Calibration and reliability (`CALIBRATION_PROVENANCE_AUDIT.md`)

- **Calibration sources:** an AI draft; AI proposals the researcher confirmed (2026-10-25); later researcher
  scores (2026-11-01), which weren't blind, with record 16 reconstructed. The blind packet, rating worksheet
  and batch-review worksheet are all empty.
- **The confirmed calibration labels were not carried into the final dataset.** Identical values: S 14/25,
  F 12/25, D 19/25. These are descriptive counts, not reliability.
- **Independent inter-annotator reliability is not established.** No α or κ was calculated. Intra-rater
  consistency can't be estimated either.

## 8. Sampling-frame implications (Run A not modified)

| Finding | Effect |
|---|---|
| 7 of Run A's 380 eligible units contain an exact-duplicate label conflict | AI labels for these units cannot serve as anchors or targets |
| AI-labelled S ≥ 3 in only 7 eligible units; D ≥ 2 in 32 | Rare-category enrichment cannot rely on AI labels; human screening is needed |
| Researcher non-blind to all 759 records | The researcher cannot rate pilot reliability items; external annotators required |
| Units with calibration records fall in RELIABILITY (7), FINAL_VALIDATION (6), CALIBRATION (1), unallocated (12) | Fine for external blind annotators; not for the researcher |
| Heuristic-scan and carried-forward rationales (≈ 741 records) | Must not be used as anchor examples or training explanations |
| Labels are AI-assisted | No current label can serve as a gold standard for training, calibration or validation |

The sampling design is not finalized here.

## 9. Human decisions required

1. Which calibration label set, if any, is authoritative (register A14b).
2. How to treat record 559's scores, which were made with outside information.
3. Eligibility of exact cluster 746/748.
4. Whether any AI-assisted label may be used for anything beyond description (recommended: description and
   sampling stratification only).
5. Recruiting independent annotators (outside the repository).

## 10. Validation and reproducibility

| Check | Result |
|---|---|
| 759 records, unique IDs, equal to source (completeness and provenance tables) | PASS |
| Labels reported exactly as stored | PASS |
| Source dataset unchanged during the run | PASS |
| Every exact-cluster record counted once | PASS |
| Two reruns into new folders byte-identical to each other and to the real output (all 6 data files) | PASS |
| Script refuses an existing output folder | PASS |
| No reliability statistic calculated; no human judgement created | PASS (by inspection of the script and outputs) |
| All 570 protected files unchanged (source dataset, Phase 2 v0 files, Steps 1–4, Run A, Phase 3, Phase 4, scripts, root files) | PASS |
| Run A hash manifest verifies; Phase 2 v0 manifest verifies | PASS |
| Git HEAD unchanged (`6cbdadd`); tracked changes identical to start; only new untracked entry is the Run B script | PASS |
| No new or modified file outside `run_B_01/` and the Run B script | PASS |
| No reliability statistic present in any Run B output | PASS |

Output hashes: `RUN_B_OUTPUT_HASHES.sha256`.

## 11. Outputs

| File | Content |
|---|---|
| `RUN_B_REPORT.md` | This report |
| `ANNOTATION_COMPLETENESS_AUDIT.csv` | 759 rows: labels as stored, states, prior-stage labels, rationale checks |
| `ANNOTATION_PROVENANCE_AUDIT.csv` | 759 rows: batch, codebook versions, provenance, rationale types, calibration types |
| `DUPLICATE_LABEL_CONFLICTS.csv` | 31 exact clusters + 26 edited-copy units, with conflicts, IDs, runs, codebook assessment |
| `ANNOTATION_ISSUES_REGISTER.csv` | 22 entries with severity, evidence, affected records and phase implications |
| `CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv` | 27 calibration records × 4 score sources (descriptive) |
| `CODEBOOK_VERSION_AUDIT.md`, `CALIBRATION_PROVENANCE_AUDIT.md` | Codebook and calibration audits |
| `RUN_B_COMPLETION_CHECKLIST.md` | Checklist |
| `run_B_audit_summary.json` | Machine-readable summary with input hashes |
| `RUN_B_OUTPUT_HASHES.sha256` | Hash manifest |

## 12. Limitations

- Conflict causes can't be determined: the AI generation process is undocumented.
- Branding removal for headline comparison is a simple rule (text after " | " or a final " – ").
- Edited-copy comparisons rely on Run A's provisional units.
- The audit checks internal consistency and provenance; it cannot judge whether any label is correct.

## 13. Recommendation for Run C

1. Rewrite S as a text-internal construct, and decide on F (revise or drop).
2. Resolve the anchors this audit lists as unresolved, using examples taken only from training and calibration
   items.
3. Add explicit consistency rules (one annotation per canonical unit) and record-level provenance fields
   (annotator, date, codebook version).
4. Design the independent annotation and reliability study with external blind annotators, keeping
   AI-assisted labels out of every gold-standard role.
