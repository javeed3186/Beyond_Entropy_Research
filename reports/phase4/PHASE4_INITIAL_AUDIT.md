# Phase 4 (ABS) — Initial Audit

Date: 2026-11-22. Read-only inspection of the repository; no existing file was modified. Frozen dataset
`Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` SHA-256 `3f9c81f001a6…` (unchanged).

Classification key: **VERIFIED** (from files) · **REPORTED** (stated in a document, not independently verified) ·
**INFERRED** · **MISSING** · **BLOCKED**.

## 1. What "ABS" is

| Finding | Class | Evidence |
|---|---|---|
| No repository document defines ABS. The term appears only as "ABS/RS scoring" in the text-quality protocol backups and once in `PHASE4_S_BASELINE_EVALUATION_PROTOCOL.md` ("final ABS approval"). | VERIFIED | full-text search of `*.md`, `*.txt` |
| The researcher's 13 Nov roadmap (supplied in chat, not in the repository) defines ABS as **"Attention-Bias Score"** with four components (Sensationalism, Framing intensity, Structural distortion, Engagement-oriented formatting) and a weighted composite. | REPORTED | chat text only |
| The Phase 4 master prompt (2026-11-22) expands ABS as **"Automated Beyond-Entropy Scoring System"**. This differs from the roadmap. | REPORTED | chat text only |
| The Recovery Research Design recommends: "**The same reasoning applies to ABS as a composite** … Keep the separate constructs and postpone any composite" and "Drop RS … [U] Dropping RS and ABS changes the original plan, so it needs supervisor approval." | VERIFIED | `Beyond Entropy — Recovery Research Design (Stage 1 Stage 2).md` §I |
| Earlier in this session the researcher set "RS, ABS composite … are out of scope. Do not run or build them. Do not train new models." | REPORTED (researcher instruction, 2026-11-22) | conversation |
| **ABS construct definition, and whether a composite is in scope** | **BLOCKED — REQUIRES RESEARCHER DECISION** at the time of this audit; **resolved**: components only (P4-SCOPE-01, 2026-11-22), name Attention-Bias Score (P4-NAME-01, 2026-11-23) | conflicting sources above |

## 2. Existing Phase 4 work (status of WP1–WP6)

| Item | Class | Evidence |
|---|---|---|
| WP1 conceptual framework document | MISSING | none in `reports/`, `docs/`, `models/` |
| WP2 architecture document | MISSING | — |
| WP3 inputs: development dataset for **E001 + E006** (196 records; expected counts E001 131, E006 65), label reconciliation (`content_cluster_id` = sha256 of normalised body) | VERIFIED | `scripts/build_phase4_development_dataset.py` lines 30–33, 196–198; `scripts/reconcile_phase4_labels.py` |
| S candidate (13 Nov): 48 input groups, events E001 27 / E006 21 | VERIFIED | `data/processed/phase4_reconciliation/phase4_abs_S_baseline_candidate.csv` |
| S modelling pool (19 Nov): **137 input groups whose representatives span 9 events** (E009 34, E002 28, E001 27, E006 21, E008 21, …) — the two-event scope was widened without a recorded decision | VERIFIED (scope change undocumented) | `phase4_S_input_eligibility_register.csv` |
| F: candidate files (`phase4_abs_F_baseline_candidate*.csv`), cluster-exclusion decision, F text-quality audit and calibration review sample; **no F model** | VERIFIED | `data/processed/phase4_reconciliation/`, `docs/phase4/PHASE4_F_TEXT_QUALITY_AUDIT_DECISION_REGISTER.md` |
| D: no Phase 4 work | VERIFIED | — |
| Formatting / engagement component: no Phase 4 work | VERIFIED | — |
| WP5 S models — metrics (three-fold, content-cluster-grouped; not event-held-out): | VERIFIED from result files | `models/phase4/*/…results.json` |
| · dummy baseline | | accuracy 0.321, macro-F1 0.135 |
| · TF-IDF LR, 137 groups | | accuracy 0.540, macro-F1 0.321 (cluster-level 0.514 / 0.275) |
| · TF-IDF LR, 131 "eligible" groups | | accuracy 0.534, macro-F1 0.323, QWK 0.467 (reported in decision report) |
| · ordinal cumulative LR | | accuracy 0.359, macro-F1 0.158, QWK 0.194 |
| · sentence embeddings | | accuracy 0.351, macro-F1 0.252, QWK 0.273 |
| Project decision: "No automated S model approved for final research scoring." | VERIFIED | `models/phase4/S_sentence_embeddings/S_MODEL_COMPARISON_AND_DECISION_REPORT.md` line 5 |
| **The scripts that trained these S models are not in the repository** (no file contains the training code; only outputs and `.joblib` models exist) | VERIFIED (MISSING code) | code search for LogisticRegression / joblib.dump / SentenceTransformer |
| WP6 tests for Phase 4 | MISSING | — |
| S eligibility rules defined after the error review; 4 of 6 removed groups were model errors | VERIFIED | `reports/final_evidence/task5_report_facts/PHASE4_S_ELIGIBILITY_TIMELINE.md` |

## 3. Label and data availability per component

| Component | Labels available | Class | Notes |
|---|---|---|---|
| S | `final_S` 0–4, 733 eligible (200/361/161/10/1) | VERIFIED | **AI-assisted, researcher-approved** labels (Phase 3 methods; RB-04). Class 3–4 nearly empty. |
| F | `final_F` 0–4 "Framing Intensity" (v0.3 codebook §7), 733 | VERIFIED | The construct is **withdrawn** in codebook draft-0.5 (DP-F1 replaces it with F1–F4 functions + F5 one-sidedness). **No F1–F5 labels exist** for the corpus. |
| D | `final_D` 0–4, 732 (641/54/33/3/1) | VERIFIED | 87.6 % zeros; draft-0.5 uses a 3-level D and states the old D labels are never converted. |
| Engagement | **no engagement variables** (shares, likes, comments, views, clicks) and no platform/medium field; online news text only | VERIFIED | 86 dataset columns inspected |
| Formatting features | headline and body text present for all 733 eligible records (median body 2,921 characters) — capitalisation, punctuation, urgency terms are computable | VERIFIED | — |
| Human reliability of any label | none for the corpus; Calibration Round 1 returns not yet received | VERIFIED | Phase 2 v1 status |

## 4. Governing decisions that block supervised modelling

| Decision | Class | Evidence |
|---|---|---|
| **P4-01 "May Phase 4 use v0 AI-assisted labels as exploratory model training targets?" — UNRESOLVED.** RB-04: "This Phase 2 decision does **not** authorise the use of AI-assisted labels as Phase 4 model training targets … a separate Phase 4 design decision (ledger item P4-01)." | VERIFIED | ledger P4-01; `phase2_v1/05_run_B_decisions/RB-04_AI_ASSISTED_LABEL_USE_POLICY.md` lines 30–34 |
| Every supervised S, F or D component, and any evaluation of a component **against** final_S/F/D, depends on P4-01 | **BLOCKED — REQUIRES RESEARCHER DECISION** | — |
| Construct version: train against v0 constructs (S, F-intensity, D 0–4) or draft-0.5 constructs (S_head/S_body, F1–F5, D 0–2, no corpus labels yet) | **BLOCKED — REQUIRES RESEARCHER DECISION** | codebook draft-0.5 Part B §1, §6 |
| Modelling scope: two-event (E001, E006) as in the roadmap and development dataset, or the 9-event pool used on 19 Nov | **BLOCKED — REQUIRES RESEARCHER DECISION** | §2 above |
| Engagement prediction | **NOT IMPLEMENTABLE WITH CURRENT DATA** | no engagement variables |
| Composite weights learned by regression | **NOT IMPLEMENTABLE WITH CURRENT DATA** without a defensible target (the roadmap itself says so) | roadmap §3 "critical research safeguard" |

## 5. What can proceed without these decisions
- WP1 drafting of construct options (documenting the conflict, not resolving it).
- WP2 architecture (component interfaces, refusal of a composite when components are missing).
- WP3 written audit (this document plus per-component detail).
- An **unsupervised, label-free presentation/formatting feature extractor** (capitalisation, repeated punctuation, urgency markers) — EXPERIMENTAL, NOT VALIDATED; it can be computed but not validated without labels.
- A label-free headline–body semantic-similarity measure — EXPERIMENTAL; it measures similarity, not distortion or truth, and cannot be evaluated against D without P4-01.

## 6. Deadline note
The researcher's working deadline is 2026-11-24. Even with all decisions made, Phase 4 as specified (four validated
components and a justified composite) cannot be validated by then: there is no human ground truth for any component.
