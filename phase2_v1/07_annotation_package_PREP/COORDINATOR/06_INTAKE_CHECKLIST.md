# Intake Checklist — one per returned workbook (protocol §10)

Complete before any returned data are used. Keep the original return unchanged; work on copies.

| # | Check | Result |
|---|---|---|
| 1 | Original file saved unchanged in the returns folder; SHA-256 recorded; file is `.xlsx` (D2: any other format is refused) | |
| 2 | Annotator ID and round match the workbook issued to this annotator | |
| 3 | Structure unchanged: same sheets, columns, column order and number of rows as issued | |
| 4 | Item IDs and item order match the issued workbook (per-annotator seed) | |
| 5 | Every value is within its scale (S_head 0–2, S_body 0–4, D 0–2, F1–F4 0/1, F5 0–2) or blank | |
| 6 | Every blank value has an insufficient-evidence code; no code is used with a value | |
| 7 | Required evidence spans present (Part A §8: D ≥ 1; S_body ≥ 2; S_head = 2; F2–F4 present) — missing spans counted as calibration errors, not corrected | |
| 8 | Evidence spans are exact text from the item (spot check) | |
| 9 | `quote_affected` answered for every scored S_head and S_body; empty when that construct is blank (C04) | |
| 10 | `minutes` filled for each item | |
| 11 | Self-declaration returned, signed, all statements answered; `ai_tools_used = NONE` | |
| 12 | Anything unusual recorded (late return, questions asked, program used) | |
| 13 | Saving program and file timestamps recorded by the intake tool (D3): descriptive only, never by themselves a reason to accept or reject; person-name fields not recorded | |

Intake result: ACCEPTED / ACCEPTED WITH NOTES / RETURNED FOR CORRECTION (structure only) / NOT ACCEPTED (invalid
values or self-declaration not confirmed). A NOT ACCEPTED return is corrected by the annotator in the flagged cells
only, before any results are shared; the original is kept unchanged and hashed; the correction is a new, logged
version checked with `intake_draft05.py --supersedes-intake` (C03). Never ask an annotator to change a valid score,
or to change a score after seeing others' scores. Intake by: ______  Date: ______
