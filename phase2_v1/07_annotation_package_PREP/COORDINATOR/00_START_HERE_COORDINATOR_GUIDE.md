# Phase 2 Human Annotation — Coordinator Guide (START HERE)

Prepared 2026-11-22 from the current project files. **For the researcher/coordinator only. Do not send this
folder to annotators.** Everything below follows `phase2_v1/04_codebook/CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md`
(the protocol) and `PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` (the codebook). Where this guide and those files
differ, the protocol and codebook govern.

## 1. Status of the rules you are working with

| Item | Status | Source |
|---|---|---|
| Codebook content: DP-F1, DP-S1, DP-S2, DP-D1, DP-E1, DP-U1/DP-U1a, DP-C1, DP-A1 | **APPROVED** (research-team decisions, 2026-11-21) | Decision ledger; codebook header |
| Codebook draft-0.5 as a whole | **PROVISIONAL** — "not yet calibrated and not frozen"; calibration may change it | Codebook header |
| Calibration and annotation protocol draft-0.5 | **PROVISIONAL** — "procedure defined; not yet executed" | Protocol header |
| Reliability rule A2 (α ≥ 0.800 and CI lower bound ≥ 0.667), F drop rule, quotation fallback | **APPROVED** (DP-A1); applied after calibration / in the main round | Codebook Part B §5 |
| D collapse N = 20 | **PROVISIONAL, not empirically justified** until the power simulation is run | Protocol §6 |
| AI-assisted labels may only suggest enrichment candidates; never anchors, keys or training targets | **APPROVED** (RB-04) | Protocol §5a |
| Sampling frame, allocation (TRAINING / CALIBRATION / RELIABILITY / FINAL_VALIDATION) and representative copies | **FINALISED v1** (2026-11-22, AMD-013): TRAINING and CALIBRATION fixed; RELIABILITY and FINAL_VALIDATION sizes provisional until protocol §6 | `phase2_v1/06_run_A_amendments/sampling_frame_FINALISED_v1_2026-11-22.csv` |
| AMR-RULE-01 (representative choice), ER-RULE-01/02, rest of AMR-TQ-01 | **DECIDED** (ledger; `06_run_A_amendments/FINALISATION_v1_RULES_AND_DECISIONS.md`); CB-V1 still open (INFERRED, not confirmed) | Ledger |
| Codebook Part A §9 lists unit and record IDs as fields, while protocol §2 hides those IDs from annotators | **DECIDED** (D-07, CB-SPEC-01, 2026-11-22): Part A §9 describes the long format produced by script; annotators see item IDs only | Codebook §9; protocol §2–3; change history |

## 2. What you can start today (no decision needed)

1. **Recruit** at least 2 external annotators (3 preferred; protocol §8). Give each an ID (A3, A4, …; A1/A2 are the
   pilot annotators). Record them in `07_ANNOTATOR_ROSTER_TEMPLATE.csv`.
2. **Check eligibility** (protocol §11): an annotator must not have seen the v0 AI-assisted labels. The researcher
   is not a reliability annotator for units already seen with labels.
3. **Send the onboarding set** (folder `ANNOTATOR/`): `01_ANNOTATOR_INSTRUCTIONS.md`,
   `02_CODEBOOK_PART_A_draft-0.5.md` (verbatim Part A), `03_ANNOTATOR_SELF_DECLARATION_draft-0.5.md` (verbatim).
   **Never send** Part B, the protocol's researcher sections, the sampling frame, ledgers, AI labels, this folder,
   or the CONFIDENTIAL folder.
4. **Annotators read Part A** (protocol §4.1).
5. **Training session, part 1** (protocol §4.2): walk through each construct using the **HYPOTHETICAL** examples
   that are already in Part A. Open discussion is allowed in training (§1, §4.3). See `01_TRAINING_SESSION_PLAN.md`.

## 3. What must wait, and why

| Step | Waits for | Why |
|---|---|---|
| Training part 2 (score training units together, then alone) | AMR-RULE-01 decision + confirmation of the TRAINING set | Training units must be designated units with a fixed representative copy (protocol §4.2–4.4); one training unit's copy depends on AMR-RULE-01 |
| Calibration round 1 | Frame finalisation (pilot exclusion, allocation) and a draft-0.5 packet build | Calibration units are "fresh units from the finalised sampling frame" (protocol §5.1) |
| Sample size and D-collapse N | Calibration data | Protocol §6 |
| Main annotation / reliability | Codebook freeze after calibration (protocol §7) | Reliability is computed only on a frozen version |
| Adjudication | All main-round scores submitted | Protocol §9 |

## 4. Your sequence (fastest legitimate path)

1. Today: recruit, onboard, annotators read Part A, training part 1 (hypothetical examples).
2. Answer the consolidated decision package (one reply).
3. Claude runs one combined dry run → you approve → frame finalised, packets built.
4. Training part 2 (10 units together, the rest alone, group review).
5. Calibration round 1 (independent; ≤ 3 rounds). After each round: analysis, discussion of disagreements,
   change requests, F drop rule and quotation fallback in the final round (`02_CALIBRATION_ROUND_PROCEDURE.md`).
6. Sample size + D-collapse N (protocol §6); codebook freeze (§7).
7. Main round (fully crossed, independent) → intake → reliability (rule A2) → adjudication
   (`03_MAIN_ROUND_RELIABILITY_ADJUDICATION.md`).

## 5. Independence rules you enforce (protocol §1, §2, §10)

- Annotators work alone; no contact about items until a round closes. Training is the only stage with discussion
  before scoring.
- Item order is randomised per annotator with a recorded seed; annotators never see unit IDs, record IDs, event
  IDs, URLs, publishers (where removable without changing the text), AI labels, other annotators' scores, or which
  stratum an item belongs to.
- No AI tools, search engines, URLs or publisher information (codebook Part A §1.3). `ai_tools_used = NONE`.
- Questions about the codebook go to you only; answer them in writing and log them (`notes` / change requests).
  Do not answer a question about a specific item's score during an open round.
- Each return: workbook unchanged in structure + signed self-declaration; you run the recorded intake check
  (`06_INTAKE_CHECKLIST.md`) before using it.

## 6. What does not exist yet (and must not be improvised)

- **No calibration answer key exists.** Anchors are added only from designated calibration units after they are
  scored by the researcher against the codebook (Part B §4); AI-assisted labels may never serve as a key (RB-04).
  The CONFIDENTIAL folder holds the empty templates for when they are created.
- **No reliability estimate exists.** The Stage 1 pilot is preliminary and excluded from reliability (protocol §1).
- **No draft-0.5 packet builder has been run** for training/calibration items yet (see the Phase 2 audit).
