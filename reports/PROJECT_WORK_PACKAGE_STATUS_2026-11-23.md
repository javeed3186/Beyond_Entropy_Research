# Beyond Entropy Research — Work-Package Status (2026-11-23)

Evidence-based status by work package (WP). Labels: **COMPLETED / PARTIALLY COMPLETED / BLOCKED / NOT STARTED /
NEEDS VERIFICATION**.

**Counting rule.** Percentage = COMPLETED WPs ÷ defined WPs in that track. PARTIALLY COMPLETED, BLOCKED, NOT STARTED
and NEEDS VERIFICATION count as 0. Implementation and scientific validation are separate tracks and are never averaged.
A scientific result that is weak or negative is a **finding**, not an incomplete WP.

WP definitions come from `reports/PROJECT_ROADMAP_AUDIT_AND_RECONCILED_PLAN_2026-11-23.md` §3 (Phases 4–6) and the
phase records (Phases 1–3).

## Summary (current as of 2026-11-24; Phase 2 rows updated at submission-scope closure)

The update sections below give the detail. Earlier versions of this summary are kept:
- the 21:00 summary: `reports/doc_backups_20261123_p3p4/reports_PROJECT_WORK_PACKAGE_STATUS_2026-11-23.md`;
- the summary before this closure: `…__pre_20261124_P2CLOSE.md` in the same folder.

| Phase | Implementation | Scientific evaluation | Human validation | Supervisor review | Headline finding / blocker |
|---|---|---|---|---|---|
| 1 Data (pilot scope) | 4 / 4 = 100 % | collection windows verified | — | — | 10 events, 9 with records, 759 records (E004: 0) |
| 2a v0 label release | 1 / 1 = 100 % | — | 0 / 1 (labels are AI-assisted) | — | not human-validated |
| 2 Submission scope | **100 % — submission-scope closure; independent calibration/codebook validation deferred** (11 / 11 deliverables) | A1/A2 pilot agreement verified (draft-0.4); A3/A4 provisional calibration recorded | none | not requested | P2-CLOSE-01; this is **not** protocol completion |
| 2b Human reliability (protocol) | 8 / 14 (unchanged by the closure) | Calibration Round 1 α computed (PROVISIONAL) | 0 / 1: rule A2 fails for S_head, S_body, D | — | review packet prepared, meeting not held; no change requests; Round 2 not started; tracker v6 |
| 3 Statistics | 8 / 8 = 100 % | complete (95 / 95 checks; robustness R1–R3) | not applicable (AI-assisted labels; not claimed) | 0 / 1: **ready for review, not yet supervisor-approved** | S event effect not robust to deduplication; "epsilon_squared" = η²_H |
| 4 ABS | 8 / 8 = 100 % | 4 / 4 audits | 0 / 1 BLOCKED (readiness 3 / 3) | not requested | event-shortcut learning; C3b cannot model headline–body relations; fails leave-one-event-out |
| 5 RS | 5 / 5 = 100 % (feature prototype) | — | construct development and validation 0 / 3 BLOCKED | not requested | no RS definition, codebook or labels |
| 6 Analysis | 7 / 7 = 100 % of defensible analyses | exploratory only | — | — | 4 of 8 roadmap analyses fully run, 1 partly run, 3 blocked |

## Phase 1 — Data (pilot scope)

| WP | Requirement | Status | Evidence |
|---|---|---|---|
| 1.1 Event register | events defined with anchor dates | COMPLETED | `event_list.csv`; `reports/final_evidence/task5_report_facts/EVENT_SOURCES_AND_WINDOWS.csv` |
| 1.2 Collection | records collected in the anchor +7-day windows | COMPLETED | GDELT raw files; windows verified by rerun |
| 1.3 Text extraction and QA | review-ready text for every record | COMPLETED | `data/processed/pilot_text_dataset_review_ready.csv` |
| 1.4 Freeze | dataset frozen and hashed | COMPLETED | SHA-256 `3f9c81f0…` |

The 50–100-event plan and the Media Cloud migration were never executed. They are outside the pilot scope.

## Phase 2 — Annotation and codebook

**2a v0 release**

| WP | Status | Evidence |
|---|---|---|
| 2.1 v0 S/F/D labels for 759 records | COMPLETED — **AI-assisted, researcher-approved** (not human annotation) | Phase 2 v0 reports; RB-04 |

**2b Human reliability** — *Superseded the same evening (21:40) by the 14-WP breakdown in
`reports/Phase2/PHASE2_MASTER_COMPLETION_TRACKER_v5_2026-11-23.md`.*
- WP 2.3b is now COMPLETED: the tools are installed, with 60 / 60 tests and the end-to-end run passing.
- Calibration was split into packets issued, returns received, integrity, independence, comparison, reliability and
  self-declarations.
- The table below is kept as written at 21:00.

| WP | Requirement | Status | Evidence / blocker |
|---|---|---|---|
| 2.2 Codebook and protocol draft-0.5 | written and versioned | COMPLETED (draft; freeze is 2.8) | `PHASE2_ANNOTATION_CODEBOOK_DRAFT.md`, `phase2_v1/` |
| 2.3 Annotation tools | installed and tested | COMPLETED | `scripts/phase2_draft05/tools/` |
| 2.3b Tool changes (provisional declaration route, C09, C11, unit subsets) | staged, tested and installed | PARTIALLY COMPLETED | 60 / 60 tests pass in the scratchpad build; **not installed** (awaiting approval) |
| 2.4 Training Part 2 | A3 and A4 complete training | COMPLETED (researcher-reported) | returns preserved in `08_training_part2/returned_ORIGINAL/`; provenance pending |
| 2.5 Calibration Round 1: issue and return | packets issued; returns received and preserved | COMPLETED | `09_calibration_round1/returned_ORIGINAL/` (hashes verified) |
| 2.6 Calibration Round 1 analysis | independent A3/A4 agreement under rule A2 | **BLOCKED** | the A4 return contains A3 content (accidental paste, researcher-reported); ledger CAL1-A4-01. Needs a genuine, independent A4 return |
| 2.7 Annotator self-declarations | independence and conflict declarations on file | NEEDS VERIFICATION | accepted as unverified |
| 2.8 Codebook freeze | freeze after calibration passes | NOT STARTED | depends on 2.6 |
| 2.9 Reliability round | α ≥ 0.800 and CI lower bound ≥ 0.667 | NOT STARTED | depends on 2.8 |
| 2.10 Adjudication | adjudicator (A5) resolves disagreements | NOT STARTED | no adjudicator; depends on 2.9 |

The only reliability numbers in the repository are:
- the Stage 1 pilot (A1/A2). It is preliminary, and it has a metadata discrepancy.
- the provisional Calibration Round 1 analysis, which is invalid and must not be cited (see `READ_FIRST_INDEPENDENCE_FINDING.md`).

## Phase 3 — Statistics

**Verification.** Phase 3 did **not** perform independent S/F/D validation or inter-annotator reliability:
- Its report states that no independent human annotation, inter-annotator reliability assessment or gold-standard validation is established.
- The only "alpha" in its scripts is the gridline transparency `ax.grid(alpha=0.25)`.

What Phase 3 did was describe and test the AI-assisted v0 labels.

| WP | Status | Evidence |
|---|---|---|
| 3.1 Descriptive S/F/D distributions | COMPLETED | `Phase3_Analysis/tables/final_*_frequency.csv` |
| 3.2 Event tests (Kruskal–Wallis, Holm pairwise; 6 events) | COMPLETED | recomputation matches the existing tables exactly |
| 3.3 Domain analyses | COMPLETED | `Phase3_Analysis/PHASE3_METHODS_AND_OUTPUTS.md` |
| 3.4 Deduplication sensitivity | COMPLETED | `reports/final_evidence/task3_phase3_dedup_sensitivity/`; the S event effect shrinks (ε² 0.23 → 0.04) |
| 3.5 Report figures | COMPLETED | `reports/final_evidence/task4_figures_v2/` (byte-identical rerun) |
| 3.6 Supervisor review | NOT STARTED | external; not yet requested |

## Phase 4 — Attention-Bias Score (ABS)

| WP | Status | Evidence |
|---|---|---|
| WP1 Conceptual framework | COMPLETED | `reports/phase4/WP1_ABS_CONCEPTUAL_FRAMEWORK.md` |
| WP3 Inputs and dependencies | COMPLETED | `WP3_INPUTS_AND_DEPENDENCIES.md` |
| WP3b Target-label decision | COMPLETED | ledger P4-01 (exploratory use of AI labels), P4-DATA-01 |
| WP2 Architecture | COMPLETED | `WP2_ABS_SYSTEM_ARCHITECTURE.md` |
| WP4 Scoring (no composite) | COMPLETED | `WP4_SCORING_NORMALISATION_COMPOSITE.md`; P4-SCOPE-01; `composite()` always raises |
| WP5 Implementation | COMPLETED | `scripts/phase4_abs/`; run `models/phase4_abs_v1/run_20261122b/` |
| WP6a Software tests and reproducibility | COMPLETED | 21 / 21 tests; rerun 25 / 25 files identical |
| WP7 Closure (ledger, naming, reports) | COMPLETED | P4-NAME-01; `PHASE4_COMPLETION_REPORT.md` |
| **WP6b Human validation** | **BLOCKED** | no independent human labels (depends on 2b) |

**Scientific findings** (results, not missing work), all measured against AI-assisted labels:
- C1 S: macro-F1 0.33, QWK 0.42.
- C2 F: macro-F1 0.43, QWK 0.54.
- C3b D: accuracy below the baseline.
- C3a similarity: AUC ≈ 0.5.
- C4 headline devices: unrelated to S.
- All components fail leave-one-event-out.

## Phase 5 — Reason Score (RS)

**Feature prototype**

| WP | Status | Evidence |
|---|---|---|
| 5.1 Construct and scope | COMPLETED | `reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md` (no reasoning-quality claim) |
| 5.2 Feature specification, frozen before computation | COMPLETED | SHA-256 `03c2df70…` (`RS_SPEC_v1.sha256`) |
| 5.3 Implementation and tests | COMPLETED | `scripts/phase5_rs/`; 14 / 14 tests |
| 5.4 Outputs and internal checks | COMPLETED | `models/phase5_rs_v1/run_20261123/` (548 units; rerun 5 / 5 identical) |
| 5.5 Documentation | COMPLETED | `PHASE5_RS_PROTOTYPE_REPORT.md` |

**Construct development and validation**

| WP | Status | Blocker |
|---|---|---|
| 5.6 RS definition and codebook | BLOCKED | needs a researcher-defined construct |
| 5.7 RS human labels | BLOCKED | depends on 5.6 and on human annotators |
| 5.8 RS scoring model and validation | BLOCKED | depends on 5.7; `aggregate()` always raises |

## Phase 6 — Analysis

**Defensible analyses under the frozen plan** (`PHASE6_ANALYSIS_PLAN_v1.md`, SHA-256 `3ddd03e0…`)

| WP | Status | Output |
|---|---|---|
| 6.0 Plan and prerequisites, hashed before analysis | COMPLETED | ledger P6-PLAN-01; 12 / 12 prerequisites passed |
| 6.1 ABS–RS associations (66 pairs) | COMPLETED | 17 / 66 stable; max \|ρ\| = 0.30 |
| 6.2 Input ablation | COMPLETED | the body carries all the signal, including for the D classifier (a construct-validity finding) |
| 6.3 Error analysis (v0 labels; A3 on 40 units; label sources) | COMPLETED | predictions regress to the middle; S ρ ≈ 0.31 against A3; D not estimable |
| 6.4 Robustness of 6.1 | COMPLETED | cluster-level, short-body and event-stability variants |
| 6.5 Untestable-questions matrix | COMPLETED | `PHASE6_EXPLORATORY_RESULTS.md` §6.5 |
| 6.6 Report | COMPLETED | `reports/phase6/PHASE6_EXPLORATORY_RESULTS.md`; rerun 11 / 11 identical |

**Roadmap analyses and their blockers**

| Roadmap analysis | Status | Precise blocker |
|---|---|---|
| ABS–RS relationship | COMPLETED (exploratory) | neither measure is validated |
| Input ablation | COMPLETED (exploratory) | — |
| Error analysis | COMPLETED (exploratory) | — |
| Robustness | COMPLETED (exploratory) | — |
| Held-out generalisation | PARTIALLY COMPLETED | ABS was tested in Phase 4 and fails; RS has no target labels (5.7) |
| Engagement regression | BLOCKED | the corpus has no shares, likes, comments or views |
| Cross-medium analysis | BLOCKED | the corpus contains online news only |
| Component ablation and weight sensitivity | BLOCKED | no composite ABS exists (P4-SCOPE-01) and no outcome variable |

The research design's P1–P5 (Stage 2) are BLOCKED. They need a veracity benchmark, labels and a classifier.

## Figures, tables and cleanup (2026-11-23)

Retained:
- **Figure 1** (S/F/D distributions) and **Figure 2** (by event), in `task4_figures_v2/`;
- the Phase 3 charts;
- the Phase 6 CSV tables.

No Phase 6 figures were added. The tables in `PHASE6_EXPLORATORY_RESULTS.md` already give every effect with its CI, and a figure would add nothing.

Removed as redundant or misleading:
- `reports/final_evidence/task4_figures/`: superseded first render, with the same data as v2 and a label-overlap defect;
- `models/phase6_v1/run_20261123/` and `run_20261123b/`: empty folders left by stopped runs.

`REPRODUCE.md`, the Phases 4–6 completion report and the Phase 6 results were updated to match. `REPRODUCE.md` no longer says that no calibration returns exist.

## Update 2026-11-24 (Version 2 planning framework; PLAN-V11-01)
- **All six phases are retained** as research objectives.
- **Approved by the researcher:** the integrated planning framework v1.1 (with v1.0), as a planning framework.
- **Execution is NOT approved.**
- **Where the plans are:** in `reports/research_planning/`, as immutable copies. Supervisor decisions S-1–S-10 are in
  `SUPERVISOR_DECISION_BRIEFING_v1.1_2026-11-24.md`.
- **Unchanged:** the phase statuses above. They describe Version 1 work; no Version 2 work has been executed.
- **Newly recorded limitation (Version 1):** 7 of 9 events are truncated at the GDELT retrieval limit (20 or 200
  records). The submission report has not yet been corrected; this is pending decision S-8.

## Update 2026-11-24 (final submission report; REPORT-SCOPE-01)
- **Report written.** Consolidated Stage 1 report:
  `reports/final_submission_20261124/BEYOND_ENTROPY_FINAL_REPORT_2026-11-24.md`, with
  `SUBMISSION_SCOPE_AND_READINESS_2026-11-24.md`.
- **No new analyses.** All values were checked against the source files.
- **Correction.** The Phase 3 review package rounding was corrected (F cluster-mean η²_H 0.175).
- **Pending.** Supervisor approval of the scope and title. Phase statuses are unchanged.

## Update 2026-11-24 (Phase 2 submission-scope closure; P2-CLOSE-01, P2-A1A2-VERIFY-01, P2-CR-REG-01)
- **Researcher decision.** Phase 2 is closed for the submission using existing annotation records.
  - Package: `reports/Phase2/PHASE2_SUBMISSION_CLOSURE_20261124/`
  - Tracker: `reports/Phase2/PHASE2_MASTER_COMPLETION_TRACKER_v6_2026-11-24.md`
- **Status, always reported as two figures:**
  - **"100 % — submission-scope closure; independent calibration/codebook validation deferred"**;
  - **protocol work packages 8 / 14 (unchanged)**.
- **A1/A2 (pilot, draft-0.4, pooled 40 items) verified independently:**

  | Construct | α | Exact agreement |
  |---|---|---|
  | S_head | 1.00 | 40 / 40 |
  | S_body | 0.88 [0.75, 0.97] | 34 / 40 |
  | D | 0.92 [0.69, 1.00] | 39 / 40 |

  All caveats are retained. The random-sample (n = 30) estimate was not reproduced, because the strata sit in the
  private key, which was not opened.
- **A3/A4 kept separate.** Their provisional failures stand.
- **Change requests.** No change-request register exists, and none was created.
- **Not done:** meeting, codebook revision, Round 2 and human validation; these are deferred. Phases 4–6 are unchanged
  (exploratory; no human validation).

## Update 2026-11-24 (Calibration Round 1 disagreement-review packet prepared; CAL1-REV-01)
- **What was generated.** The v2 review packet was generated on 2026-11-24, in
  `reports/Phase2/CAL1_DISAGREEMENT_REVIEW_20261124_v2/`.
  - It contains the 78 protocol-required disagreement cells (protocol §5.3).
  - The other 18 disagreements are preserved in the full inventory (96 cells).
  - Matching is by item_id.
- **Unchanged.** A3 and A4 scores are unchanged.
- **Status.** The packet is prepared for human review. Not yet done:
  - no disagreement meeting or review has occurred;
  - no adjudication or score reconciliation;
  - no codebook revision or approval;
  - Calibration Round 2 has not started, and no new units have been selected.
- **Documentation.** Generation and validation checks are recorded in `BUILD_RECORD.json` (11 / 11 pass).
- Phase 2b work-package count unchanged (8 / 14).

## Update 2026-11-24 09:25 (A4 provenance statement; provisional Calibration Round 1 results; CAL1-A4-04, CAL1-RES-01)

**Provenance.** The researcher's statement for `3dbb6e20…` is recorded verbatim. In it:
- the file was received via WhatsApp and renamed for upload;
- no content was intentionally modified;
- A4 had no access to A3's files;
- A4 annotated independently, to the researcher's knowledge.

The file was last saved by Excel on the researcher's computer, so byte identity with the attachment cannot be
established. The annotator self-declaration is still not verified.

**Calibration Round 1 (PROVISIONAL; calibration, not reliability).** Krippendorff's α was computed on the 40 units
and checked independently; the run was reproduced, 31 / 31 files identical.

| Construct | α | 95 % CI | Result |
|---|---|---|---|
| S_head | 0.25 | −0.10 – 0.55 | fails rule A2 |
| S_body | 0.28 | −0.04 – 0.55 | fails rule A2 |
| D | 0.10 | −0.16 – 0.48 | fails rule A2 |
| F1 | 0.84 | 0.64 – 1.00 | meets the 0.667 floor only |
| F2 | 0.34 | — | below the floor |
| F3 | 0.11 | — | below the floor |
| F4 | 0.10 | — | below the floor |
| F5 | 0.30 | — | below the floor |

The D and F4 values rest on an A3 distribution of 39 zeros out of 40.

**Phase 2b status:** 8 / 14 work packages (11f calibration analysis now COMPLETED, PROVISIONAL).
- 11c integrity and 11d independence remain PARTIAL / NEEDS VERIFICATION (researcher-reported; no self-declaration).
- Next under the protocol (§4.3–4.5):
  1. a round review of the disagreement log;
  2. codebook change requests;
  3. Calibration Round 2 on fresh units (at most 3 rounds).
- Codebook freeze and the reliability round cannot start.
- The decision on whether round 1 is final is the researcher's (stopping rule = researcher review). If round 1 were
  declared final, F would be dropped entirely.

**Phases 4 and 5 human validation remain BLOCKED.** No validation and no ground truth exist.

## Update 2026-11-24 08:50 (Phase 2 continuation; ledger CAL1-A4-03)
| Item | Status |
|---|---|
| Researcher authorisation | Researcher authorised **continuation of the workflow** (2026-11-24). This is not a provenance confirmation, an acceptance decision or a reliability result |
| A3–A4 workbook comparison | new A4 file `3dbb6e20…` (5th version; verified copy kept): 40 / 40 items match by item_id; scores differ substantially (all 8 equal on 4 / 40 items); no copy pattern found |
| Annotation acceptance | intake **ACCEPTED_PENDING_DECLARATION** (0 structure/value/required-span/required-rationale errors); retained as the **candidate** A4 return |
| Provenance / independence | **NEEDS VERIFICATION**: no receipt record for this file; self-declaration not verified |
| Reliability eligibility | **not eligible**; no α computed. Minimum next action: the researcher records the provenance statement (`ADDENDUM_2_2026-11-24.md`) |
| Scientific validation | none (Phase 2, 4 and 5 human validation remain blocked) |

Phase 2b WP count is unchanged at 7 / 14: 11c and 11d are still not COMPLETE. **Phase 4 is unchanged:** calibration
units are not validation units (validation gate G2), and decisions M1–M3 and S1–S2 are not yet recorded.

## Update 2026-11-23 22:10 (Phase 3 finalisation and Phase 4 validation-readiness audit)
The earlier Phase 3 and Phase 4 tables above are kept as written.

The work-package definitions are extended:
- **Phase 3:** 3.7 verification audit, 3.8 robustness checks, 3.9 supervisor-review package.
- **Phase 4:** separate tracks for scientific evaluation (4 audits) and validation readiness (protocol, checklist,
  harness).

| Phase / track | Work packages | Status |
|---|---|---|
| 3 Implementation and verified outputs | 3.1–3.5, 3.7 (95 / 95 checks), 3.8 (R1 η²_H label, R2 cluster CIs, R3 leave-one-domain-out), 3.9 review package | **8 / 8 COMPLETED** |
| 3 Supervisor review | 3.6 | **0 / 1: ready for supervisor review, not yet supervisor-approved** (P3-REVIEW-01) |
| 3 Human validation | — | not applicable; the labels are AI-assisted (not claimed) |
| 4 Implementation | WP1–WP7 including 6a | **8 / 8 COMPLETED** (rerun 21 / 21 identical; 31 / 31 tests) |
| 4 Scientific evaluation | construct, feature, model, error-analysis audits | **4 / 4 COMPLETED** (documented assessment; P4-AUDIT-01) |
| 4 Validation readiness | protocol v1, readiness checklist, harness + tests | **3 / 3 COMPLETED** (protocol not frozen: decisions M1–M3, S1–S2 pending; P4-VALPROT-01) |
| 4 Human validation (WP6b) | — | **0 / 1 BLOCKED**: no independent human labels (Phase 2b) |

Corrections recorded:
- Phase 3 "epsilon-squared" should read η²_H.
- The Phase 3 S event effect is not robust to deduplication.
- Phase 6 §6.3a: S class 3 was predicted once, not never.

## Update 2026-11-23 21:40 (Phase 2 resolution task)
1. **Calibration filenames:**
   - A3: the name was restored, and the manifest passes.
   - A4: the original return `bbf6b156…` was replaced at 21:02 by `d312bc26…`, so the manifest fails. The file was
     not renamed, and verified copies were made.
2. **Staged tools:** installed (items 3 and 6 below are resolved).
3. **Independence:** not confirmed. The workbook evidence is contradictory; see
   `phase2_v1/09_calibration_round1/independence_reassessment_20261123/` and ledger CAL1-A4-02.
4. **Calibration Round 1 reliability:** not computed.

Items 1 and 2 below are superseded by CAL1-A4-02.

## Open items for the researcher (as written at 21:00)
1. **Renamed calibration returns.** The preserved returns were renamed to `…_draft-0.5-completed.xlsx`. Their hashes are unchanged, but the `MANIFEST.sha256` files still list the old names. Either update the manifests or restore the names.
2. **New A4 workbook.** A filled workbook is at the A4 packet path (SHA-256 `01a43a3f…`, saved 07:58 on 2026-11-23). Its rationales are identical to A3's in 28 of 40 items. It has not been used. Confirm whether it is the genuine return before any independence check.
3. **Staged tools.** Install the staged Phase 2 tool changes (WP 2.3b), or decline.
4. **Self-declarations** (WP 2.7).
5. **Supervisor approval** of the scope (RS prototype, no composite ABS, untestable questions), plus the Phase 3 review.
6. **Phase 2 tracker.** `PHASE2_MASTER_COMPLETION_TRACKER_v4_2026-11-22.md` row 11 still says the calibration packets are "NOT YET RELEASED". It was not edited, because it is a dated record. A v5 tracker would correct it.
