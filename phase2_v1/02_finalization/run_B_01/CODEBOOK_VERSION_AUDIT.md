# Codebook Version Audit — Run B

**Audit only. No codebook is rewritten here; proposed revisions belong to Run C.**

## 1. Versions that exist

| Version | Files (verified) | Status stated in file | Where it is recorded as used |
|---|---|---|---|
| `draft-0.1` | **No codebook text exists anywhere in the repository.** Referenced only in metadata and revision tables. | — | `data/processed/phase2_annotation_batch.csv` (2,277 rows = 759 × 3 placeholder annotators; every label blank) |
| `draft-0.2` | `PHASE2_ANNOTATION_CODEBOOK_DRAFT.md`, and identical copies (SHA-256 `7a1c0f2c…`) in `data/processed/phase2_human_annotation/reference/` and `phase2_all_batches_consolidated_package/` | "DRAFT / REQUIRES RESEARCHER REVIEW" | AI draft `phase2_ai_annotation_draft_759.csv` (759), calibration AI draft (27), human-annotation master working file (759) |
| `draft-0.3` | Four files in `reports/Phase2/` (a git-ignored folder): `…_FOR_APPROVAL.md` (`f7bd5eb0…`, "NOT YET APPROVED"); `…_APPROVED_WORKING_COPY.md` and `… (1).md` (identical, `305abd75…`); `…_APPROVED_STATUS_CORRECTED.md` (`3078fb4e…`, adds the approval record) | "APPROVED AS WORKING PROTOCOL BY RESEARCHER IN CHAT ON 2026-10-25" | Final dataset `working_codebook_version` = `draft-0.3` for all 759 records |

## 2. Version conflicts

1. **All 759 records carry three different version tags** across files: draft-0.3 in the final dataset,
   draft-0.2 in the AI draft and master working file, and draft-0.1 in the annotation batch
   (`ANNOTATION_PROVENANCE_AUDIT.csv`).
2. **Labels produced under 0.2 are tagged 0.3.** For included records the final label equals the
   draft-0.2 AI provisional label for 692 S / 702 F / 715 D of 733. The 389 carried-forward records
   were never re-scored under 0.3.
3. **The approved 0.3 text is not version-controlled.** It lives only in `reports/Phase2/`, which
   `.gitignore` excludes, in four variants with three different hashes.
4. **Approval authority conflicts.** 0.2 says "Professor approval is not required"; 0.3 says it applies
   "subject to any required institutional or supervisor approval". No supervisor approval is recorded.
5. **The unit of analysis has drifted.** 0.2 and 0.3 use the article record/URL; Run A proposes the
   canonical unit. The codebook has not been updated (deliberately, pending Run C).

## 3. Definitions: what changed between 0.2 and 0.3

The S, F and D definitions and 0–4 anchors are **substantively identical** in 0.2 and 0.3. The changes in
0.3 are procedural: an AI-proposal workflow (§3), provenance labels, an eligibility and event-relevance
rule (§5), explicit duplicate handling (§10), an approval log (§12) and an export checklist (§13).

## 4. Problems in the written definitions

| Area | Problem | Location |
|---|---|---|
| **S — truth dependence** | S is defined as making the event appear more extraordinary "than the available evidence supports". Judging *warrant* requires a judgement close to veracity. §4.2 ("treat claims in the article as article content") softens this but does not remove it. | 0.2 & 0.3 §6 |
| S — headline vs body | How to weight a sensational headline against a restrained body is explicitly unresolved. | 0.3 §6 |
| S — quoted speech | No rule on whether emotive language in quotations counts, or only the outlet's own voice. | absent |
| F — recurrence | The recurrence threshold and the treatment of balanced competing explanations are unresolved; anchors 3–4 mix body and headline. | 0.3 §7 |
| F — construct basis | "Intensity" without frame content is weakly grounded; anchors rely on "organizes the article", which is hard to apply consistently. | 0.3 §7 |
| D — thresholds | The contradiction threshold, the 2/3 boundary and stale live-blog headlines are unresolved. | 0.3 §8 |
| Units and duplicates | §2 sets the record as the unit and §10 forbids copying scores, but nothing requires identical inputs to receive identical scores. §10 lets duplicates differ because of "context", which conflicts with §4.1 (no inference from publisher, URL or event label). | 0.3 §2, §4.1, §10 |
| Edge cases not covered | Satire and opinion pieces; speculation and hedging; attribution; question headlines; photo galleries and captions; multi-story pages beyond live blogs; translated text. | absent |
| Reason Score | Undefined in every version; left blank. | 0.2, 0.3 §11 |

## 5. Contradictions between the codebook and actual practice

| Codebook says | Practice (verified) | Evidence |
|---|---|---|
| §3: approval must be explicit per record; §12: the log needs reviewer and date | Batch-level `ACCEPT_ALL_BATCHES`; no reviewer or date fields | `ANNOTATION_PROVENANCE_AUDIT.csv`; register A06 |
| §13: "no draft proposal is mislabeled as final" | 389 records `PENDING_SUBSTANTIVE_VALIDATION; NOT APPROVED` and 18 `PENDING_USER_REVIEW; NOT APPROVED` carry final labels; all records `FINALIZED` | register A02, A03 |
| §6: S reflects "the whole supplied presentation" | 352 accepted rationales describe cue-point counts in the "headline/opening" only (S: 276 retained, 59 new, 17 raised) | register A04 |
| §8: D compares the headline's central claim with the body | D rationales for new scores use "lexical presence"/"overlap" of headline terms in the body | `ANNOTATION_PROVENANCE_AUDIT.csv` (`rationale_type_D`) |
| §3.5: provenance labels `AI_PROPOSED`, `AI_ASSISTED_RESEARCHER_APPROVED`, … | The dataset uses different, longer provenance strings; the defined labels are not used | final dataset columns |
| §3.7: "Article 19 remains unscored because its text is corrupted"; §9.3: S/F/D blank when the body is unreadable | The 2026-11-01 calibration workbook gives record 19 (dataset record 559) S = 2, F = 2, D = 0, after checking the live web page. §4.1 forbids outside knowledge. | `CALIBRATION_PROVENANCE_AUDIT.md` |
| §4.1: no inference from publisher, URL or event label | Identical body + identical headline (after removing station branding) received different labels in 6 clusters | `DUPLICATE_LABEL_CONFLICTS.csv`; register A09 |

## 6. Conclusion

The repository holds one approved *working* codebook (0.3) and one draft (0.2). Their construct
definitions are the same, and both carry a truth-dependent S definition and several unresolved anchors.
No version has been validated. The labels in the dataset were not produced according to the written
procedure. These findings are inputs to Run C; nothing has been changed.
