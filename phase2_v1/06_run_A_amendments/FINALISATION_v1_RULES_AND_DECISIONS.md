# Frame Finalisation v1 — Rules and Decisions (2026-11-22)

Researcher decisions D-01 to D-10 and points 1–5 approved on 2026-11-22. Frame file: `sampling_frame_FINALISED_v1_2026-11-22.csv` (derived from `sampling_frame_PROVISIONAL_AMENDED_after_TQ4.csv`; computed by `scripts/phase2_frame_finalisation_v1.py`). Membership and eligibility are unchanged; representatives, rank keys, allocation, anchor flags, allocation status and one note changed.

## R2 — written universal clutter list (D-01; operationalisation of DP-U1, codebook Part B §2)

Representative = usable copy with the most words after (1) the existing boilerplate-line removal of strategy F
(`boilerplate_lines_removed_PROVISIONAL.csv`), (2) removal of whole lines matching the list below, and (3) cutting
appended different-format material (DP-U1a). Lowest record_id on ties. Texts are never edited; the list only affects
the word count used to choose the representative.

| ID | Line type removed | Pattern (case-insensitive, whole line) |
|---|---|---|
| P1 | Advertisement marker | `advertisement`, `advertisements`, `sponsored content` |
| P2 | Copyright / rights line | starts with `copyright` or `©`, or contains `all rights reserved` |
| P3 | Credit-only line | `the associated press`, `associated press`, `--ians`, `(with … inputs)`, `… contributed to this report.` |
| P4 | Inline link / teaser line | starts with `related story`, `in case you missed it`, `also read`, `read more`, `check out`, `learn more`, `see also`, `in pictures` followed by `:` or `|` |
| P5 | Listen / video widget | `click here to listen to this article`, `recommended video(s)` |
| P6 | Headline repeated as the first body line | first non-empty line identical (case/space-insensitive) to the record's title |

Not in the list (left as text, no discretionary removal): summary bullets, navigation words (e.g. "Local"),
promotional sentences, author biographies, editor initials.

## Allocation (D-06 option B, D-02b)

- The 40 pilot units (DP-C1) are removed from CALIBRATION, RELIABILITY and FINAL_VALIDATION (30 units); the 3 pilot units in TRAINING are kept with `anchor_example_eligible = False`.
- Unit U_ccf3633baf0d (record 487, aggregator page) remains ELIGIBLE but is excluded from allocation (D-02b, point 1).
- Gaps are filled per event to the Run A quotas with the next-ranked eligible, non-pilot, unallocated unit; rank key SHA-256("20261121|unit_id"), recomputed for the 10 rebuilt units. 31 removals, 35 additions; every other allocated unit keeps its set.
- Sizes: TRAINING 20 and CALIBRATION 40 are fixed for annotation. **RELIABILITY 150 and FINAL_VALIDATION 100 are provisional until the sample-size decision under protocol §6.**
- Final counts: {'(none)': 183, 'RELIABILITY': 150, 'FINAL_VALIDATION': 100, 'CALIBRATION': 40, 'TRAINING': 20}.
- Added units with v0 text-quality notes are accepted (point 3): 15 of 35 added representatives carry a v0 note (mostly units that were pending review at Run A time and were reviewed and accepted since); overall about 19% of allocated representatives carry a note, against 20% of the eligible pool. Notes are preserved; the same eligibility and representative rules apply to every unit.

## Other decisions recorded

- D-02: remaining AMR-TQ-01 observations accepted as documented limitations; texts are not edited.
- D-03: no general follow-up-coverage rule for now; affects only U_3b63268268f6 (record 0), which stays excluded; all eligible representatives are dated 0–7 days after their event (dataset date field).
- D-04: UNC stays excluded.
- D-05: the pilot guide 'Annotator Guide (Codebook v0.4-pilot, S and D)' (SHA-256 d266aa93aa80ec0b2dd055aded72de54dc6dd9928ad297f98bb914bf133de8a0, outside the repository) is INFERRED, not confirmed, to be the text the pilot annotators received; the PDF is not copied.
- D-07: codebook Part A §9 describes the long format produced by script; annotators use the protocol §3 workbook.
- D-08: `insufficient_evidence_codes` entered as `construct=CODE; …`; per-construct evidence fields retained.
- D-09: annotation infrastructure built and tested in the scratchpad only; installation needs separate approval.
- D-10: Phase 2 is committed only after frame freeze, with the exact commit scope presented for approval.

## Known limitation for later tooling

`scripts/phase2_runA_apply_decisions.py` selects its input frame as the latest `sampling_frame_PROVISIONAL_AMENDED*` file; it does not see this finalised frame. Any later review decision must not use it unchanged against the finalised frame.
