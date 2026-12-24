# Intake Log — Returned Packet A2 (Vasanth)

Intake performed: 2026-11-21T13:52:04Z by `scripts/stage1_intake_returned_packet_A2.py`.

## Files

| Role | Path | SHA-256 |
|---|---|---|
| Returned file as received | `C:\Users\abdul\Downloads\annotation_packet_A2  by Vasanth.xlsx` | `0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96` |
| Intake copy (this folder) | `stage1_pilot_reliability/returned/A2_vasanth_2026-11-21.xlsx` | `0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96` |
| Packet as sent | `stage1_pilot_reliability/annotation_packet_A2.xlsx` | `3697d200012e8b8149bd87790d5971c1d3f326e01e8f126cde735ed068c781ab` |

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

Score distributions: {'S_head': {'0': 19, '1': 16, '2': 5}, 'S_body': {'0': 14, '1': 17, '2': 6, '3': 3}, 'D': {'0': 33, '1': 7}}.

## Annotator-reported process (relayed by the researcher, 2026-11-21)

| Item | Reported |
|---|---|
| Independence | Worked separately from the other annotator |
| Return channel | WhatsApp |
| Program / device used | Not asked |
| Minutes | Not asked whether timed or estimated |
| AI tools | Not asked |

These are the annotator's statements as relayed by the researcher; they were not independently verified.

## File-metadata observations (unresolved, recorded for transparency)

- `dcterms:created` 2026-11-21T11:24:33Z; `dcterms:modified` 2026-11-21T13:29:38Z: at most 125 minutes between packet generation and the last save. Reported minutes total 196. Consistent with the minutes being estimates; the `minutes` column should not be used as timing data.
- Application tag `Microsoft Excel Compatible / Openpyxl 3.1.5`; `lastModifiedBy` empty; internal ZIP timestamps 13:29:38 with a Unix-type OS field (A1 shows the same traits). The package was re-saved by software on a Unix-type system in an openpyxl-compatible style. This describes how the file was written, not how the ratings were made; it is not evidence of AI use or of non-independent work (see the reassessment of 2026-11-21 in the project conversation).

## Codebook-compliance notes (for calibration feedback, not exclusion)

- Evidence span required (draft-0.4 §8: S_head ≥ 1, S_body ≥ 2 or D ≥ 1) for 23 items; missing for 14: I01, I05, I07, I13, I14, I15, I19, I20, I21, I22, I32, I37, I38, I40. Several give the reason in `notes` instead.
- All evidence spans appear verbatim in the headline or body.

## Intake status

**ACCEPTED AS INDEPENDENT HUMAN ANNOTATION (A2), CONDITIONAL ON THE ANNOTATOR'S REPORT.** Scores S_head, S_body and D are usable for the pilot reliability analysis. Items marked "Not asked" above are open routine documentation questions, not concerns. `minutes` is not confirmed as timed or estimated and should not be used as timing data. No agreement statistic and no comparison with AI-assisted scores has been computed. The private key was not read.

Note: `FINAL_VALIDATION_REPORT.md` check "folder contains only the requested files" described the packet folder at generation time; this `returned/` subfolder was added afterwards by researcher decision.

---

## Provenance clarification — 2026-11-21 (appended; supersedes the intake status above)

The text above is retained unchanged as the audit trail. Its status line ("ACCEPTED AS INDEPENDENT HUMAN
ANNOTATION (A2), CONDITIONAL ON THE ANNOTATOR'S REPORT") and the "Not asked" entries in its process table are superseded by this
section.

### Researcher-reported clarification

Following researcher-reported telephone clarification on 21 November 2026, both annotators stated that they
personally read the articles and completed the annotations in Excel independently, without discussing
scoring decisions with one another. Annotation durations were reported as mostly actual time (~90%), with
minor adjustments to some entries (generally around one or two minutes). These statements are
researcher-reported and were not independently verified. The telephone conversations were not witnessed
or recorded.


### Metadata discrepancy (preserved, unresolved)

- The returned file contains Openpyxl 3.1.5 writer metadata (`Application` = "Microsoft Excel Compatible /
  Openpyxl 3.1.5"), an empty `lastModifiedBy`, and Unix-type creation metadata in its ZIP entries
  (`create_system=3`). The A1 file shows the same traits.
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
- The returned file, the intake copy (SHA-256 `0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96`) and all scores are unchanged.
