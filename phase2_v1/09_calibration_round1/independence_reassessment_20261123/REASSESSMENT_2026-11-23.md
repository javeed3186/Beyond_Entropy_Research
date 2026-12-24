# Calibration Round 1 — A3/A4 independence reassessment (2026-11-23, 21:10–21:30 local)

This record **adds to** and does not replace:
- `../analysis_PROVISIONAL_20261123/READ_FIRST_INDEPENDENCE_FINDING.md`, the original concern (unchanged);
- `../returned_ORIGINAL/A4/CLARIFICATION_2026-11-23.md` and ledger `CAL1-A4-01`, the researcher-reported paste error (unchanged).

Comparison: `scripts/phase2_cal1_independence_reassessment_20261123.py`. Outputs are in this folder:
`COMPARISON.json` and `ITEM_LEVEL_A3_vs_A4_current.csv`. Items are matched by `item_id`. All workbooks were read
only, and their hashes were checked before and after reading.

## 1. Why the original concern was raised
The preserved A4 return (SHA-256 `bbf6b156…`) was identical to A3 in all 320 scores, all quote flags and all free
text. `minutes` differed on 21 of 40 items. The researcher then reported that they had accidentally pasted A3 content
into the A4 workbook (`CAL1-A4-01`).

## 2. New request (2026-11-23 evening)
The request states that A3 and A4 were completed independently. It describes the A4 file as having:
- 40/40 matching scores;
- matching evidence;
- mostly different rationales;
- different notes;
- different minutes on 21/40 items.

## 3. What the files show

### File state
| File | SHA-256 | State |
|---|---|---|
| A3 return | `1bf9b780…` | matches its manifest |
| Original A4 return | `bbf6b156…` | **no longer present**. At 21:02 local, `returned_ORIGINAL/A4/…-completed.xlsx` was replaced by a different file. No copy with this hash exists in the repository or the session scratchpad. Its content survives only in the provisional intake outputs (scores, quote flags, rationale, notes, minutes, evidence) |
| Current A4 file at `returned_ORIGINAL/A4/` | `d312bc26…` | workbook core-modified 2026-11-23 15:32:59 UTC; a verified copy is in `../returned_ORIGINAL/A4_LATER_FILES_PRESERVED_20261123/` |
| A4 packet-path file | `01a43a3f…` | saved 07:58 local; a verified copy is in the same folder |

### Comparison, by item_id (40 items in every file; same headers; headline and body identical)
| Field | A3 vs A4 current (`d312`) | A4 current vs original A4 (`bbf6`) | A3 vs A4 packet path (`01a4`) |
|---|---|---|---|
| Items with all 8 scores equal | **37 / 40** | **37 / 40** | 31 / 40 |
| Score differences | 3 cells, each 0 → 1: IT224555 F2, IT48D39D S_body, IT845BE7 D | the same 3 cells | 9 items |
| Quote-affected flags (80) | 80 equal | 80 equal | 80 equal |
| Evidence spans (non-blank cells) | **31 / 31 identical** | — (not compared) | 21 of 33 identical |
| `rationale` | 1 equal, 39 differ | 1 equal, 39 differ | 28 equal, 12 differ |
| `notes` | 0 equal, 40 differ (11 blank in A4) | 0 equal, 40 differ | 28 equal, 12 differ |
| `minutes` | 19 equal, 21 differ | **40 / 40 equal** | 12 equal, 28 differ |

In the current file, the rationales and notes that differ are close rewordings of A3's text, item by item. For
example:
- A3: "Technical geological report; 'devastating' and 'culprit fault' describe physical impacts…"
- A4: "Technical geology piece. 'Devastating' and 'culprit fault' describe real impacts…"

## 4. Interpretation
Taken one at a time, none of these observations would establish copying:
- perfect or near-perfect agreement;
- different rationales;
- different notes;
- different minutes.

Taken together, the evidence is **contradictory** to independent completion of the current A4 file:
1. Its `minutes` column equals the original A4 file's `minutes` on all 40 items.
2. Its scores equal the original A4 file's scores on 37 of 40 items. The original A4 file was a researcher-reported
   paste of A3.
3. Its evidence spans equal A3's in every non-blank cell.
4. Its free text consists of item-by-item rewordings of A3's free text.

This pattern is consistent with the current file having been **derived from the earlier pasted file by editing its
free text and three scores**. It is not consistent with a separately completed annotation.

The files cannot show who edited them, when the editing was done, or why. **No finding is made about either
annotator or about anyone's intent.**

The packet-path file (`01a43a3f…`) is also not independent of A3: 28 of 40 rationales and notes are identical,
word for word.

## 5. Determination
- **Independence of A3/A4 is NOT recorded as confirmed.** The request's statement of independent completion
  conflicts with the earlier researcher-reported paste (`CAL1-A4-01`) and with the workbook evidence above. Under the
  task's own rule ("if actual contradictory evidence is found, report it and stop before making a definitive
  determination"), the determination is left to the researcher.
- **Calibration Round 1 A3/A4 reliability is not computed.** Protocol draft-0.5 requires independent, blind human
  annotation (`INDEPENDENT_HUMAN_BLIND` provenance). That prerequisite is not met by any available A4 file.
- **A3 is unchanged in status:** a provisional single-annotator reference, not ground truth, with its self-declaration
  unverified.

## 6. What would resolve it
1. A researcher statement explaining the `d312bc26…` file, in particular:
   - how its `minutes` came to equal the pasted file's minutes;
   - whether it was produced by editing that file.
2. The annotator's own original A4 workbook as sent (for example, from the original message or channel), with its
   receipt details. It would be checked as a new return:
   - intake;
   - provenance;
   - a fresh independence check against A3.
3. Alternatively, a new, blind A4 annotation of the 40 items. A different annotator would be needed if A4 has seen
   A3's work.
