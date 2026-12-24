# Intake Log — Returned Packet A1 (Sumanth)

Intake performed: 2026-11-21T13:07:54Z by `scripts/stage1_intake_returned_packet.py`.

## Files

| Role | Path | SHA-256 |
|---|---|---|
| Returned file as received | `C:\Users\abdul\Downloads\annotation_packet_A1 by sumanth.xlsx` | `5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef` |
| Intake copy (this folder) | `stage1_pilot_reliability/returned/A1_sumanth_2026-11-21.xlsx` | `5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef` |
| Packet as sent | `stage1_pilot_reliability/annotation_packet_A1.xlsx` | `3697d200012e8b8149bd87790d5971c1d3f326e01e8f126cde735ed068c781ab` |

The copy is byte-identical to the file as received. The original in Downloads was not modified.

## Structural and format checks

| Check | Result |
|---|---|
| Only the Items sheet | PASS |
| Columns identical to sent packet | PASS |
| 40 items, I01-I40 in sent order | PASS |
| Headlines unchanged | PASS |
| Bodies unchanged | PASS |
| S_head complete and within ['0', '1', '2'] | PASS |
| S_body complete and within ['0', '1', '2', '3', '4'] | PASS |
| D complete and within ['0', '1', '2'] | PASS |
| Minutes filled for all items | PASS |

Score distributions: {'S_head': {'0': 19, '1': 16, '2': 5}, 'S_body': {'0': 13, '1': 17, '2': 7, '3': 3}, 'D': {'0': 32, '1': 8}}.

## Annotator-reported process (relayed by the researcher, 2026-11-21)

| Item | Reported |
|---|---|
| Rating location | On the annotator's own laptop; file sent to the researcher afterwards |
| Program used | Microsoft Excel |
| Minutes | Estimated, not timed per item |
| AI tools | None used |

These are the annotator's statements as relayed by the researcher; they were not independently verified.

## File-metadata observations (unresolved, recorded for transparency)

- `dcterms:created` 2026-11-21T11:24:33Z; `dcterms:modified` 2026-11-21T12:51:19Z: at most 87 minutes between packet generation and the last save. Reported minutes total 206. Consistent with the report that minutes were **estimated**; the `minutes` column must not be used as timing data.
- Application tag `Microsoft Excel Compatible / Openpyxl 3.1.5`; `lastModifiedBy` empty; internal ZIP timestamps in UTC. These do not match a typical Microsoft Excel save signature. The annotator reports using Excel. The discrepancy is **unexplained**; it does not by itself indicate AI use.

## Codebook-compliance notes (for calibration feedback, not exclusion)

- Evidence span required (draft-0.4 §8: S_head ≥ 1, S_body ≥ 2 or D ≥ 1) for 23 items; missing for 13: I01, I05, I07, I13, I14, I19, I20, I21, I22, I27, I32, I38, I40. Several give the reason in `notes` instead.
- I26 evidence span typed "can't"; the headline reads "cant" (trivial transcription).

## Intake status

**ACCEPTED AS INDEPENDENT HUMAN ANNOTATION (A1), CONDITIONAL ON THE ANNOTATOR'S REPORT.** Scores S_head, S_body and D are usable for the pilot reliability analysis once A2 is returned. `minutes` is marked ESTIMATED. No agreement statistic and no comparison with AI-assisted scores has been computed. The private key was not read.

Note: `FINAL_VALIDATION_REPORT.md` check "folder contains only the requested files" described the packet folder at generation time; this `returned/` subfolder was added afterwards by researcher decision.

---

## Provenance clarification — 2026-11-21 (appended; supersedes the intake status above)

The text above is retained unchanged as the audit trail. Its status line ("ACCEPTED AS INDEPENDENT HUMAN
ANNOTATION (A1), CONDITIONAL ON THE ANNOTATOR'S REPORT") and its process table are superseded by this
section.

### Researcher-reported clarification

Following researcher-reported telephone clarification on 21 November 2026, both annotators stated that they
personally read the articles and completed the annotations in Excel independently, without discussing
scoring decisions with one another. Annotation durations were reported as mostly actual time (~90%), with
minor adjustments to some entries (generally around one or two minutes). These statements are
researcher-reported and were not independently verified. The telephone conversations were not witnessed
or recorded.

This replaces the earlier relayed report that the A1 minutes were "estimated, not timed per item".


### Metadata discrepancy (preserved, unresolved)

- The returned file contains Openpyxl 3.1.5 writer metadata (`Application` = "Microsoft Excel Compatible /
  Openpyxl 3.1.5"), an empty `lastModifiedBy`, and Unix-type creation metadata in its ZIP entries
  (`create_system=3`). The A2 file shows the same traits.
- This is inconsistent with the reported use of Microsoft Excel. Metadata alone does not establish who
  entered the scores, whether AI was used, or the complete editing workflow.
- No specific, confirmed explanation is available. The discrepancy remains unexplained.
- Timing discrepancy (unresolved): The reported annotation durations were 206 minutes for A1 and 196 minutes for A2. The recorded packet-generation-to-last-save intervals were approximately 87 and 125 minutes, respectively. These timestamps do not establish the total time spent reading and annotating, but the discrepancy remains undocumented.

### Provenance status

**PROVENANCE — RESEARCHER-REPORTED HUMAN ANNOTATION; METADATA DISCREPANCY UNRESOLVED**

- Human annotation and independence are supported by the annotators' verbal statements as relayed by the
  researcher.
- These statements were not independently verified.
- The metadata anomaly remains unresolved.
- There is no conclusive evidence in the available metadata alone that AI generated the scores.
- The scores may be used in the preliminary pilot reliability analysis
  (`reliability_pilot_01/PILOT_RELIABILITY_REPORT.md`), with this provenance caveat kept explicit.
- The returned file, the intake copy (SHA-256 `5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef`) and all scores are unchanged.
