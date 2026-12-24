---
name: ber-status-report
description: Use for every substantial Beyond Entropy Research response, progress report, task completion or audit. Gives the mandatory "BEYOND ENTROPY RESEARCH STATUS" header (six phases, Version 1 and Version 2 reported separately) and the standard completion-report sections ending with an explicit STOP.
---

# Beyond Entropy status and completion report

## 1. Status header (start every substantial response with it)

```
BEYOND ENTROPY RESEARCH STATUS
Overall project:      Beyond Entropy Research (V1 pilot + V2 six-phase programme)
Current version:      V1 | V2
Current phase:        PHASE n — <name>
Current task:         <command / task name>
Phases completed:     V1: … | V2: …
Phase in progress:    …
Phases not started:   …
Phases blocked:       …
Current milestone:    …
What we are doing now: …
Why we are doing it:  …
Expected output:      …
Next step:            …
```

**Phase names (all six are mandatory; none may be dropped):**
- PHASE 1 — Data Collection and Dataset Preparation
- PHASE 2 — Annotation and Reliability
- PHASE 3 — Statistical Analysis
- PHASE 4 — ABS
- PHASE 5 — RS
- PHASE 6 — Hypothesis Testing and Experiments

**Allowed status labels:** COMPLETE, COMPLETE WITH LIMITATIONS, IN PROGRESS, NOT STARTED, BLOCKED, PLANNED, NEEDS
VALIDATION.

**Rules:**
- Report **V1** (the completed pilot) and **V2** separately.
- A V1 result never makes a V2 phase complete.
- Give percentages only from a defined task inventory, and keep implementation and validation separate.

## 2. Before a task, check and state
- its phase and version;
- whether it is approved (quote the approving command);
- its prerequisites;
- which other phases it affects;
- its output and how that output will be validated.

## 3. Completion report sections (in this order; omit a section only if it is truly empty)
1. **What was implemented:** a decision/change table with files and tests.
2. **Records changed:** record ID, previous state, new state, evidence, reason.
3. **Validation:** the checks run and their results (exact counts and hashes, not adjectives).
4. **Tests:** the command for each suite, passed/failed counts, and the baseline before the change (skill
   `ber-run-tests`).
5. **V1 integrity:** confirm V1 untouched. Frozen dataset
   `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` SHA-256 =
   `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7`.
6. **Git status:** modified, new and deleted files; "0 staged, no commit, HEAD <hash>".
7. **Deviations:** every departure from the command and every extra change, with the reason. Include your own
   mistakes and how they were fixed.
8. **Researcher decisions still required:** a short list.
9. **Next step:** its scope only.
10. **STOP line:** what was deliberately not done, per the command's stop conditions.

## 4. Writing rules
- Facts come only from files or command output produced in the session. Never invent counts, approvals, labels or
  reliability.
- Label provisional items ([PROV]) and assumptions ([ASSUME]) as such. AI-generated labels are never described as
  human labels.
- Never overwrite an existing report. Write to a new dated directory under `reports/` (for example
  `reports/v2_execution/<task>_<YYYYMMDD>/`).
- In the chat reply, keep the summary short and link to the report file.
