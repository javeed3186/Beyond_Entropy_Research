> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Supporting audit: inventory of human-dependent tasks, single-annotator feasibility, sampling frame facts. Its single-researcher options are superseded by the three-annotator design of v1.0/v1.1.
> Preserved copy made 2026-11-24 from the planning workspace file `HUMAN_DEPENDENCY_AUDIT_AND_DESIGN_2026-11-24.md` (source SHA-256 `c8636ab849dfe5fbfa9017d75db0010d49adb6199d4e6b1112670dc7b0015a23`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Beyond Entropy Research — Human-Dependency Audit and Single-Researcher Design (read-only, 2026-11-24)

**Status of this document.**
- It is a **proposal for the researcher's review**. Nothing in the repository was modified to produce it.
- No protocol has been amended, no annotation generated, and no status changed.
- Repository facts are marked **[R]**, inferences **[I]**, recommendations **[Rec]**.

---

## 1. Executive recommendation

**A single-annotator approach is only partly viable here.** The main obstacle is not workload but **blindness**.

The blindness problem:
- **[R]** The researcher reviewed and authorised the AI-assisted S/F/D labels for **all 759 records**. The evidence is
  26 batch-review files in `phase2_review_batch/`, plus `final_decision_provenance` in the frozen dataset.
- **[R]** The researcher has also seen the A1/A2 scores (40 pilot units) and the A3/A4 scores (40 calibration units).
- **[R]** The project's own design documents therefore exclude the researcher as a blind or reliability annotator on
  this corpus:
  - Recovery Research Design §E1: "The researcher cannot serve as a blind annotator on the existing 759 records."
  - Protocol draft-0.5 §11: "The researcher is not a reliability annotator for units they have already seen with
    labels."
  - Recovery Research Design §E1, on new material: "On new, unseen material … the researcher may annotate as one of the
    raters, provided blindness is documented."

The consequences, ruthlessly stated:
1. **The researcher alone cannot produce inter-annotator reliability** for any construct. Intra-annotator test–retest
   measures *stability* (the same person agreeing with themselves), not *reproducibility* across coders. It is not a
   substitute (Krippendorff's α is defined on independent coders). The 1 Nov 2026 report already says so ([R]
   `Phase2_Final/…Calibration_and_Completion_Report_2026-11-01.txt` line 23).
2. **The researcher alone cannot produce blind human reference labels on the existing corpus.** Researcher labels on
   these records would be *AI-label-exposed reference labels*. They are usable only as a clearly declared, weaker form
   of evidence.
3. **The researcher can do a great deal of the human work that does not require blind independence:**
   - construct definition;
   - manual data audits;
   - adjudication *design*;
   - error analysis;
   - written disagreement synthesis;
   - and, on **new, never-seen articles**, blind annotation as one rater.

**[Rec] The simplest defensible path is not "one annotator". It is "one external annotator working asynchronously,
plus the researcher".**
- What the project lacks is **coordination**, not a second person: A3 and A4 both exist and both returned work.
- An asynchronous design removes the need to schedule anyone together:
  - fixed packets;
  - a written (form-based) disagreement review;
  - email intake;
  - no meetings.
- Where no external annotator at all is available, the only defensible single-researcher route is to annotate **new
  articles from new events**. That requires new data collection, and it still needs a small **independent audit
  subset** by one other person to support any reliability claim.

**[Rec] Reduce the human workload first by scope decisions (supervisor), not by weaker designs:**
- RS has no construct, codebook or labels, and the project's own Recovery Research Design (§I) recommends dropping it.
  Formally **deferring RS** removes the single largest human-annotation burden (a new construct needs its own codebook
  and reliability study).
- **F** may be dropped by its own pre-specified rule after the final calibration round.

---

## 2. Repository audit

### 2.1 Files actually opened and inspected (this audit and this working session)
| Path | Establishes | Human relevance | Evidence state |
|---|---|---|---|
| `Beyond Entropy — Recovery Research Design (Stage 1 Stage 2).md` | RQs, predictions P1–P5, gates G1–G7, annotation design (≥ 2 external blind annotators; researcher non-blind on the corpus), RS/ABS-composite drop recommendation | defines most human requirements | complete (design); approval [U] outstanding |
| `phase2_v1/04_codebook/CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md` | stages, blinding, calibration ≤ 3 rounds, rule A2, ≥ 2 external annotators, adjudication, qualification §11 | the governing Phase 2 protocol | complete (procedure); execution partial |
| `phase2_v1/09_calibration_round1/A4/02_CODEBOOK_PART_A_draft-0.5.md` | construct definitions S_head/S_body/D/F1–F5; evidence rules §8 | annotation rubric | draft, not calibrated or frozen |
| `phase2_v1/07_annotation_package_PREP/COORDINATOR/02_CALIBRATION_ROUND_PROCEDURE.md` | round procedure, qualification | — | complete |
| `phase2_v1/09_calibration_round1/**` (returns, intake, analyses, reassessments, provenance statement) | A3/A4 data, provisional α, A4 provenance history | calibration evidence | provisional |
| `stage1_pilot_reliability/reliability_pilot_01/PILOT_RELIABILITY_REPORT.md`, `returned/INTAKE_LOG_A1/A2_*.md`, `FINAL_VALIDATION_REPORT.md`, `packet_build_log.md` | A1/A2 pilot (draft-0.4), α, provenance caveats, blinding | pilot evidence | complete as a pilot; provenance caveated |
| `stage1_pilot_reliability/returned/*.xlsx` | A1/A2 scores | data | verified (hashes) |
| `Phase2_Final/Beyond_Entropy_Phase2_Calibration_and_Completion_Report_2026-11-01.txt` (grep) | 27-record single-researcher annotation (draft 0.3); no inter-annotator reliability; repeat scoring = intra-annotator | earlier single-researcher work | complete; no repeat round |
| `phase2_v1/06_run_A_amendments/sampling_frame_FINALISED_v1_2026-11-22.csv` | 493 units, 445 eligible; TRAINING 20, CALIBRATION 40, RELIABILITY 150, FINAL_VALIDATION 100, unallocated 135 (eligible) | sample design | provisional ("NOT HUMAN APPROVED" status column) |
| `reports/Phase2/PHASE2_DECISION_LEDGER.csv` (237 rows), trackers v4–v6, `PHASE2_SUBMISSION_CLOSURE_20261124/*` | decisions and status | — | current |
| `Phase3_Analysis/PHASE3_FINAL_ANALYSIS_REPORT.md`, `PHASE3_AUDIT_ADDENDUM_2026-11-23.md`, `reports/phase3/PHASE3_SUPERVISOR_REVIEW_PACKAGE_2026-11-23.md` | Phase 3 uses AI-assisted labels; supervisor questions | supervisor review | ready; not reviewed |
| `reports/phase4/*` (WP1–WP6, technical report, construct/feature audit, validation protocol v1, readiness checklist) | ABS = 4 components, no composite; failures; validation design | ABS validation | prototype; validation blocked |
| `scripts/phase4_abs/*` (incl. `validate_against_human.py`) | implementation; refusal gates | — | tested (synthetic) |
| `models/phase4/S_baseline/S_TARGETED_ERROR_REVIEW_FINDINGS_v2.md` (grep), `S_53_independent_cluster_review.txt` (head) | earlier qualitative error review by the researcher; "not independent multi-annotator validation" | manual audit | complete (qualitative) |
| `reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md`, `PHASE5_RS_PROTOTYPE_REPORT.md` | RS = 13 features, no score, no construct, no labels | RS | prototype; construct missing |
| `reports/phase6/PHASE6_ANALYSIS_PLAN_v1.md`, `PHASE6_EXPLORATORY_RESULTS.md` | exploratory analyses; untestable matrix | downstream dependencies | exploratory |
| `research_progress.md`, `README.md` §18 (lines 615–640) | original plan: "annotate a representative subset using multiple annotators"; "develop and validate ABS/RS" | original requirement | plan only |
| `PHASE 2 PROCESS DONE.md` (head + grep) | 20 Oct audit: human calibration and reliability not complete | history | historical |
| `PHASE5_PROGRESS_CHECKPOINT_20261020.md` (head) | old numbering: concerns GDELT collection, not RS | none | n/a |

### 2.2 Located but not opened (or only searched)
- `phase2_review_batch/*.txt` (26 files) and `data/processed/phase2_human_annotation/reference/*.txt` (26). These are
  batch reviews of AI proposals. **Their existence establishes researcher exposure**; the contents were not read.
- `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_QA_AND_METHODS_REPORT_2026-10-25.md`, `Phase2_Final/README.md`.
- `phase2_v1/05_run_B_decisions/RB-04_AI_ASSISTED_LABEL_USE_POLICY.md` (cited through the protocol §5a; not reopened).
- `phase2_v1/02_finalization/run_C_01/RELIABILITY_STUDY_DESIGN.md` and `CALIBRATION_PROTOCOL.md` (superseded in part;
  the sampling and sample-size procedure "still applies"). **Should be read before implementation.**
- Codebook **Part B** (`PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` beyond Part A): not reopened in this audit.
- Most of the other 287 files that match human-related terms: older Phase 2 batch material, venv files, backups, the
  E004 validation notes (data-collection validation, not human annotation).
- `stage1_pilot_reliability/PRIVATE_key_do_not_share.csv`: **deliberately not opened**.

**The audit is therefore not exhaustive at file level.** It is complete for the governing design, protocol, status
and phase documents.

---

## 3. Complete human-dependency inventory

Category key: **M-orig** = mandatory under the original plan or protocol; **M-cur** = mandatory under the current
methodology; **SV** = required for scientific validation; **RS+** = recommended strengthening; **Opt** = optional.

| ID | Phase | Construct / task / claim | Type | Why human involvement is needed | Existing evidence [R] | Status | Minimum remaining work | One annotator? | Independent reviewer? | Supervisor? | Category |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H01 | 1 | Event relevance and text-quality decisions for 759 records | J manual audit | eligibility decided by AI-assisted review + researcher | Run A decisions; TQ4; AMD-011–013 | done (researcher) | none for the pilot; optionally a spot audit | yes | no | no | RS+ |
| H02 | 1 | Near-duplicate / syndication rule | J | content-cluster rule affects independence | exact-hash clusters; near-duplicate rule not fixed (Design §D) | open | fix and document the rule before sampling | yes | no | no | M-cur (Design G5) |
| H03 | 2 | Codebook draft-0.5 construct definitions | G expert/author | the instrument | drafted, decisions DP-* | draft | revise after the calibration review | yes (author) | expert review optional | yes (freeze) | M-orig |
| H04 | 2 | Annotator training | A/G | protocol §4 | Training Part 2 (A3, A4) researcher-reported | done (provenance pending) | — | n/a | — | no | M-orig |
| H05 | 2 | Calibration Round 1 disagreement review (78 cells) | C | protocol §5.3 | packet prepared (CAL1-REV-01) | NOT done | written review by A3 and A4 + researcher log | **no** (needs both annotators' input) | — | no | M-orig |
| H06 | 2 | Change requests and codebook revision | G/H | protocol §5.5 | none exist | NOT done | numbered CRs → new version | researcher drafts | the annotators' input is the evidence | yes for the version | M-orig |
| H07 | 2 | Calibration Rounds 2–3 (20 fresh units each) | A, D | find ambiguities before freeze | round 1 α low | NOT started | 20 units × 2 annotators per round | **no** | — | no | M-orig |
| H08 | 2 | Self-declarations (A3, A4) | J | independence/AI-tool declaration | not received | open | collect 2 forms | n/a | — | no | M-orig |
| H09 | 2 | Sample size and D-collapse N | stat (no annotation) | protocol §6 | not run | NOT started | calculation from the final calibration round | yes | no | approve α_min | M-orig |
| H10 | 2 | Codebook freeze | H | protocol §7 | — | NOT started | record version + date | yes | — | yes | M-orig |
| H11 | 2 | Reliability round (rule A2) S_head, S_body, D (+ retained F) | A, D | the measurement claim | none | NOT started | 150 frame units × ≥ 2 external blind annotators | **RED** | yes (≥ 2) | yes | M-orig, SV |
| H12 | 2 | Adjudication → analysis labels | C | protocol §9 | none | NOT started | disagreements only; third annotator or blind researcher | researcher **not blind** on corpus units → **no** | yes (third person) or documented non-blind adjudication | approve method | M-orig |
| H13 | 2 | Category coverage, distinctness, event generalisation (Design G2, G3, G6) | stat on H11 data | gates | none | blocked by H11 | analysis only | yes | no | thresholds | M-cur |
| H14 | 2 | Convergent validity of S_head/D (Design G4) | F/I | construct validity | none | NOT started | an external measure (e.g. a clickbait/incongruity dataset) or human known-groups | partly | — | yes | SV |
| H15 | 2/3 | Verification of v0 AI-assisted labels | B/F | Phases 3–6 rest on them | none (human_final_* empty) | NOT done | compare human analysis labels (H11/H12) with v0 labels on the same units, descriptively; scale mapping per DP-D1 | comes from H11 | from H11 | no | SV for any substantive S/F/D claim; RS+ otherwise |
| H16 | 2 | A1/A2 pilot provenance discrepancy | J | pilot credibility | unresolved | open | annotator explanation, if obtainable | n/a | — | no | RS+ |
| H17 | 2 | A1/A2 random-sample α (n = 30) re-verification | stat | pilot report primary figure | not re-verified (private key) | open | authorised key access | yes | no | authorise | Opt |
| H18 | 3 | Supervisor review of Phase 3 (5 questions) | H | interpretation, dedup primacy | package ready | NOT done | meeting/written review | n/a | supervisor | **yes** | M-cur |
| H19 | 3 | Phase 3 claims about S/F/D *as constructs* | F | currently claims about AI labels only | AI-assisted labels | limited | only via H15 (or re-run Phase 3 on human labels if a full sample existed) | from H11 | — | decide | SV (only if such claims are made) |
| H20 | 4 | ABS C1 vs human S_body/S_head (criterion association) | F/I | the ABS validity claim | protocol v1 + harness | blocked by H11 | uses the H11 labels (no new annotation) | from H11 | from H11 | S1, S2 | SV |
| H21 | 4 | ABS C3b/C3a vs human D | F/I | same | same | blocked | same | from H11 | from H11 | same | SV |
| H22 | 4 | ABS C4 device count vs S_head | F/I | same | same | blocked | same | from H11 | — | — | SV (secondary) |
| H23 | 4 | ABS C2 (framing intensity) | — | v0 F withdrawn; no human counterpart | — | **not validatable** | none possible without a new construct | — | — | record | — |
| H24 | 4 | ABS generalisation to new events | F/I + new data | Phase 4 fails LOEO; within-pool only | — | NOT possible on the corpus | human labels on articles from new events | researcher can be one rater on new articles (YELLOW) | audit subset | yes | SV for a "measurement" claim |
| H25 | 4 | Validation decisions M1–M3, S1–S2 | H/G | pre-specification | listed | open | record decisions; freeze protocol | — | — | **yes** | M-cur |
| H26 | 4 | Removal or redefinition of weak ABS features | G | construct | audit done | deferred to human evidence | after H20–H22 | yes (with a rule) | — | yes | RS+ |
| H27 | 5 | RS construct definition | G/H | none exists | roadmap only | missing | definition, or a decision to drop | researcher + supervisor | expert review recommended | **yes** | M-orig (README) / Design recommends drop |
| H28 | 5 | RS codebook + pilot | A/G | needed for labels | none | missing | rubric; 20-unit pilot | researcher drafts | — | yes | M-orig if RS retained |
| H29 | 5 | RS human labels + reliability | A, D | any RS score | none | missing | ≥ 2 annotators on a reliability sample | **RED** | yes | yes | M-orig if retained |
| H30 | 5 | RS scoring model + validation on held-out human labels | F/I | — | none | missing | development/holdout split of the RS labels | — | — | yes | SV if retained |
| H31 | 6 | ABS–RS associations as construct relations | F/I | currently exploratory | Phase 6 | exploratory | needs H20–H22 and H29–H30 | — | — | — | SV for any non-exploratory claim |
| H32 | 6 | Engagement regression; cross-medium | — | **external data**, not human labels | none | blocked | new data sources | n/a | n/a | scope | — (not human) |
| H33 | Stage 2 | RQ2a/P1–P5 on a veracity benchmark | A, D, F | human S/D on benchmark items | none | not started | benchmark choice; transfer check (Design G7); human S/D on a stratified sample of low-entropy predictions | researcher may be one rater on unseen benchmark items (Design §E1); reliability needs ≥ 2 | yes | **yes** | M-cur (thesis RQ) |
| H34 | all | Scope decisions: drop RS, no ABS composite, title, α_min, smallest effect of interest, annotator funding/ethics | H | Design §K step 1 | none recorded as approved | open | supervisor meeting | — | — | **yes** | M-cur |
| H35 | all | Final claims audit before submission | G/J | claim accuracy | methods/limitations text prepared | done (by drafting) | supervisor read-through | — | supervisor | yes | RS+ |

---

## 4. Original protocol requirements (exact)
- **[R] README §18:** "annotate a representative subset using multiple annotators"; "Measure agreement … Krippendorff's
  alpha"; "Develop and validate" ABS and RS.
- **[R] Protocol draft-0.5:**
  - §8: "Fully crossed: every annotator scores every reliability unit. **Minimum 2 external annotators**, preferably 3";
    reliability on pre-adjudication scores of the random sample; rule A2 (α ≥ 0.800 and CI lower bound ≥ 0.667).
  - §9: adjudication "by a third annotator or by the researcher **where the researcher is blind to the item**".
  - §11: the researcher is not a reliability annotator for units already seen with labels.
- **[R] Recovery Research Design:**
  - §E: "At least two independent external annotators, blind …"; §E1 (researcher non-blind on the corpus).
  - §H: gates G1–G7, pre-registered.
  - §I: drop RS and the ABS composite (needs supervisor approval).
  - §J: "Without at least two blind external annotators, no part of this design can produce a reliability claim."
- **Status:** Phase 2b protocol work packages 8 / 14. Reliability round, adjudication and freeze are not started.

---

## 5. Single-annotator feasibility (GREEN / YELLOW / RED)
| ID | Task | Rating | Reasoning |
|---|---|---|---|
| H01, H02, H09, H10 | data audit, duplicate rule, sample-size calculation, freeze record | **GREEN** | no blind independent judgement required |
| H03, H06 | codebook revision | **YELLOW** | the researcher can author it, but the evidence for each change must come from annotator disagreements (H05), and the version needs approval |
| H05 | disagreement review | **YELLOW** | can be done **asynchronously in writing** (no meeting); still needs A3 and A4 to state their reasoning |
| H07 | calibration rounds 2–3 | **RED** alone | calibration exists to measure agreement between coders |
| H11 | reliability (rule A2) | **RED** alone | reproducibility requires ≥ 2 independent coders; the researcher is non-blind on these units |
| H11-alt | intra-researcher test–retest on new articles | **YELLOW** | measures stability only; can be reported as such, never as inter-annotator reliability |
| H12 | adjudication | **RED** for the researcher on corpus units (non-blind) / **YELLOW** if documented as non-blind adjudication with a rule | protocol §9 wording |
| H15 | AI-label verification | **RED** by the researcher alone on the corpus: exposure → anchoring toward the labels being verified |
| H20–H22 | ABS validation | inherits from H11: **RED** with researcher-only corpus labels; **YELLOW** with researcher labels on new articles plus an independent audit subset |
| H24 | ABS on new events | **YELLOW** | the researcher can be a blind rater on new material (Design §E1); an independent subset is still needed |
| H27 | RS definition | **GREEN** (with supervisor) | conceptual work |
| H28–H30 | RS labels and validation | **RED** alone | a new construct needs its own reliability evidence |
| H18, H25, H34 | supervisor decisions | n/a | not annotation; cannot be substituted |
| H33 | Stage 2 annotation | **YELLOW** | the researcher may be one rater on unseen benchmark items; reliability needs a second rater on at least a subset |

---

## 6. Phase 2 completion plan
**Keep separate records** for the original protocol (8 / 14, unchanged), any approved revised protocol, the deviations,
and the new evidence. A1/A2 (draft-0.4) and A3/A4 (draft-0.5) are never pooled.

**[Rec] Plan P2-A (recommended; no protocol change except "asynchronous review"):**
1. Obtain the A3 and A4 self-declarations (H08).
2. Run a **written disagreement review**. Each annotator receives the prepared packet (78 cells) and returns, for each
   cell, their reasoning plus cause (ambiguity / error / text problem). The researcher synthesises the returns into
   numbered change requests. This is a deviation from "discuss" (protocol §5.3): it needs a ledger note and, ideally,
   supervisor acknowledgement.
3. Write codebook draft-0.6, with anchors only from cases both annotators agreed on in writing (E3).
4. Calibration Round 2: 20 fresh units, each annotator alone and asynchronously; α plus a written review.
5. Round 3 only if needed; then the §6 sample-size calculation and the §7 freeze.
6. Reliability round on the frame's **RELIABILITY 150** (random). A smaller n is possible only if the §6 calculation
   supports it; it cannot be set now.
7. Adjudication of disagreements. The researcher is non-blind, so either a third person adjudicates, or the
   researcher's adjudication is documented as non-blind with a fixed rule (e.g. the lower score unless evidence spans
   support the higher). It is never used for reliability.

**[Rec] Plan P2-B (only if no external annotator can be obtained; needs a formal protocol amendment + supervisor
approval):**
- Freeze a codebook version without further calibration.
- The researcher annotates **new articles** (new events, never seen with labels) blind, as the sole full annotator.
- Blind repeat on a subset after an interval (intra-rater stability).
- **One** independent person annotates an audit subset, which gives inter-rater α with wide CIs.
- The original rule A2 cannot be claimed as met; a new, pre-registered criterion would be needed.
- This **cannot complete** H05, H07 or H11 as originally specified. It replaces them with different evidence that must
  be reported as such.

**What cannot legitimately be marked complete through an amendment:** "inter-annotator reliability under rule A2 with ≥
2 external blind annotators" (H11) has no single-annotator equivalent.

---

## 7. Phase 3 human dependencies (only where actually required)
- Phase 3 claims are explicitly about AI-assisted labels. **No human annotation is required for those claims to stand.**
- Required:
  - **H18** supervisor review (not annotation);
  - **H15/H19** only if Phase 3 findings are to be stated as facts about sensationalism, framing or misalignment
    rather than about the AI labels.
- [Rec] Do **not** re-run Phase 3 on human labels unless a full human-labelled sample exists. The reliability sample
  (150 units) is a sample for reliability, not a replacement for the 733-record analysis.

---

## 8. Phase 4 ABS human validation (design: existing protocol v1, unchanged)
- **[R] What ABS is:** 4 components, no composite; failures on leave-one-event-out; an event shortcut; C3b cannot model
  headline–body relations; outlet confounding; C2 not validatable.
- **Smallest defensible experiment:** the **same 150 RELIABILITY units**, with human labels frozen before linking
  (gates G1–G5 in `validate_against_human.py`). **No extra annotation.**
  - P1: ρ(C1, human S_body).
  - P2: AUC(C3b, human D > 0).
  - Secondary analyses as in protocol v1.
  - Discriminant checks against length and event.
  - Human–human ceiling.
- **Event robustness:** per-event results only where n allows; the 150 units span 9 events (E003 2, E007 4, E010 5:
  "not assessable").
- **Generalisation claim:** needs articles from **new events** (H24). The corpus cannot provide them, because every
  event was used in training.
- **Single annotator:**
  - researcher labels on corpus units → RED (non-blind; AI-exposed);
  - researcher labels on new-event articles + independent audit subset → YELLOW, reported as "single-rater criterion
    association with an inter-rater audit subset".
- **Failure handling:** predefined in protocol §7 (proposed; S1 approval). A failed validation is reported as such; ABS
  is not modified to pass it.

---

## 9. Phase 5 RS
- **[R] What RS is:** a prototype of 13 descriptive features; no score, construct, codebook or labels. Feature
  circularity is low (no labels used), but it has **no target**.
- **[Rec] Option RS-0 (smallest, defensible):** the supervisor approves **deferring RS** (Design §I). It is reported as
  a feature prototype plus future work. No human work.
- **Option RS-1 (if RS must stay):**
  1. definition (H27);
  2. rubric of 2–4 observable items (e.g. attribution present; evidence for the central claim stated; counter-position
     acknowledged), scored on the body;
  3. 20-unit pilot;
  4. freeze;
  5. ≥ 2 annotators on a reliability subset;
  6. development/holdout split for any scoring model.

  This is roughly a second Phase 2. One annotator can only produce stability evidence (RED for reliability).
- Do **not** aggregate the 13 features without a construct and labels (the prototype already refuses).

---

## 10. Phase 6 and downstream
| Result / question | Human annotation required? | Current data? | One annotator? | Permitted now |
|---|---|---|---|---|
| ABS–RS associations | for a construct interpretation: H20–H22 + H29–H30 | yes (exploratory) | no | exploratory association only |
| Input ablation; error analysis | no | yes | — | as reported (exploratory) |
| Engagement regression, cross-medium | **no: external data** | no | — | none |
| Stage 2 P1–P5 | yes (H33) + benchmark | no | partly | none |
| Phase 6 vs A3 comparisons | already done descriptively | — | — | descriptive only |

---

## 11. Shared annotation and sample strategy
**Principle: reuse the article, not the judgement.** A label may serve several analyses only if none of them was used
to develop the thing being tested.

| Article sample (frame) | Phase 2 | ABS validation | RS (if kept) | Development | Holdout | Repeat annotation |
|---|---|---|---|---|---|---|
| TRAINING 20 | training only | no | RS pilot possible | yes | no | no |
| CALIBRATION 40 (used) + 2 × 20 fresh (from the 95 non-pilot unallocated) | calibration | no (excluded, gate G2) | no | codebook development | no | no |
| RELIABILITY 150 | **reliability** (pre-adjudication) | **yes**: the same frozen human labels (ABS was not developed on human labels, so no circularity) | separate session, separate rubric, if kept | no | partly: must not be used to retrain ABS if FINAL_VALIDATION is to stay clean | subset of 30 for intra-rater stability (supplementary) |
| FINAL_VALIDATION 100 | no | reserved for testing **any ABS retrained on human labels** | RS holdout | no | **yes: untouched** | no |
| Pilot 40 | excluded | no | no | no | no | no |
| New-event articles (if collected) | — | generalisation test | — | no | yes | — |

Rules:
- **No pooling:** S/D/F constructs are scored in one session (one rubric, as now). RS is scored in a separate session
  with its own rubric (to avoid S–RS contamination). Labels from different codebook versions are never pooled.
- **Separate uses of the same labels:**
  - The AI-label verification (H15) uses the RELIABILITY labels **descriptively**. It is not circular, because the AI
    labels were hidden from the annotators.
  - If ABS is later **retrained** on the RELIABILITY labels, its evaluation must use FINAL_VALIDATION. That keeps the
    two uses apart.

---

## 12. Sample-size recommendation (from the actual frame; no invented power)
| Task | Minimum | Recommended | Repeat | Holdout | Justification |
|---|---:|---:|---:|---|---|
| Calibration round | 20 | 20 per round (≤ 2 more) | — | — | protocol §5.1 (E1) |
| Reliability (S_head, S_body, D) | set by the protocol §6 calculation after the last calibration round | 150 (frame allocation) | 30 (stability, supplementary) | — | Design §E6: depends on α_min, CI width and the rarest category; ATLAS.ti/Krippendorff example: ≥ 139 codings for 4 equiprobable codes at α_min 0.800, p 0.05 (as cited in the Design; to be verified) |
| D upper levels | — | enrichment set analysed separately (protocol §5a) | — | — | D ≥ 1 ≈ 12 % in the v0 labels; D = 2 is rarer |
| ABS validation | the 150 reliability units | the same | — | FINAL_VALIDATION 100 if ABS is retrained | protocol v1 §3 (≈ ±0.15 CI half-width for ρ = 0.3 at n = 150, ignoring clustering) |
| Independent audit (if P2-B) | 30–40 items | 50 | — | — | gives inter-rater α with wide CIs; a project-specific choice, not a standard |
| RS (if kept) | pilot 20; reliability by the same §6 procedure | — | — | FINAL_VALIDATION | — |

**The corpus is insufficient for:**
- event-level generalisation: only 9 events, 3 of them tiny;
- rare-category reliability (S ≥ 3, D = 2) without enrichment;
- any generalisation beyond mainstream English online news.

---

## 13. Annotation workflow (for each annotator, asynchronous)
1. Freeze the codebook version (hash).
2. Build packets with the existing tool (`build_packets_draft05.py`). It already hides AI labels, IDs and strata,
   randomises order per annotator, and records seeds.
3. Send by email; the annotator works alone (no meetings).
4. Intake (`intake_draft05.py`): hash, structure, required spans; self-declaration.
5. Convert, then compute α and the round analysis (existing tools).
6. Disagreement review **in writing** (packet generator exists).
7. For a repeat or stability subset: a new packet with fresh item IDs and a new order, built ≥ 2 weeks later (a
   project-specific interval). Previous scores are never included.
8. Freeze the human labels (hash), then link to ABS (`validate_against_human.py`).

Interface: the existing Excel packet design meets every requirement in the request (text shown, predictions hidden,
evidence and rationale fields, minutes, randomised order, hashed originals). No new interface is needed.

---

## 14. Workload (measured basis: A3/A4 median 7 and 5 min per item for the full draft-0.5 set; A1/A2 about 5 min for 3 constructs)
| Item | Per annotator | Researcher |
|---|---|---|
| Written review of round 1 (78 cells) | 2–3 h | 3–4 h synthesis + change requests |
| Codebook draft-0.6 | — | 4–6 h |
| Round 2 (20 units) | ~2 h | 1 h intake/analysis |
| Possible round 3 (20 units) | ~2 h | 1 h |
| Reliability round (150 units, 8 constructs) | **~13–18 h** (≥ 6 sessions of ≤ 2.5 h) | 2 h intake/analysis |
| Adjudication (est. 40–60 % of units with ≥ 1 disagreement) | (third person ~4–6 h) | or 5–8 h documented non-blind |
| ABS validation run + report | — | 3–4 h |
| Stability subset (30 units, if used) | ~3 h | 1 h |
| RS-1 (if kept) | +2–4 min per item on the reliability units, plus pilot | 15–25 h |

Calendar (asynchronous):
- rounds 2–3: about 2 weeks;
- reliability round: 2–3 weeks;
- analysis and validation: 1 week.

**Total about 5–6 weeks**, dominated by annotator availability, not by researcher hours.

---

## 15. Statistics and acceptance criteria (predefined)
| Study | Statistic | Why | Failure | If it fails |
|---|---|---|---|---|
| Reliability | Krippendorff's α (ordinal; nominal for binary F), bootstrap CI over units; per-category agreement; confusion matrices | protocol standard; handles missing data and ordinal scales | rule A2 (protocol, already fixed) | construct not reliable → Design go/no-go (narrow the scope to the constructs that pass) |
| Stability (supplementary) | α or weighted κ between the two sessions of one rater | stability only | project-specific; must be fixed before the repeat | report; never substitute for reliability |
| Category coverage, distinctness, event generalisation | Design G2, G3, G6 | gates | margins **[U]** to be fixed before unblinding | collapse categories by the pre-written rule |
| ABS | Spearman ρ, AUC, cluster bootstrap CIs; discriminant ρ with length/event; human–human ceiling | protocol v1 | protocol v1 §7 (proposed; S1) | report a negative result; no redesign |
| AI-label verification | confusion matrix and α between the human analysis label and the v0 label (after the DP-D1 descriptive mapping) | describes how far Phases 3–6 can be read as human-meaningful | descriptive; no pass/fail unless pre-specified | qualify the Phase 3–6 wording |

**No universal threshold is introduced.** The only fixed thresholds are rule A2 and the F drop rule (already in the
protocol). Everything else must be pre-registered before data are seen (Design §H).

---

## 16. Risks and limitations
- **Researcher bias / anchoring:** exposure to the AI labels for all 759 records. This is the decisive reason the
  researcher cannot be a blind rater on corpus units.
- **Memory effects in test–retest:** a short interval inflates stability. Use fresh item IDs and order, and an interval
  fixed in advance.
- **Circular validation:**
  - using the researcher's AI-exposed labels to "validate" models trained on the same AI labels;
  - validating ABS on labels it was retrained on.
- **Construct overlap:** S and F (evaluative wording); S_head and D. To be tested on human labels (G3).
- **Leakage:** the FINAL_VALIDATION units must stay unseen by anyone who develops a model on human labels.
- **Sample:** 9 events, mainstream news, rare upper categories.
- **Independence:** an asynchronous review must still forbid annotators contacting each other during scoring rounds.
- **Provenance:** A4 history (5 file versions) and A1/A2 metadata; future returns should go through intake on the
  original attachment.

---

## 17. Supervisor approval needed
1. Scope:
   - drop or defer RS;
   - no ABS composite;
   - thesis title and the Stage 1 / Stage 2 structure (Design §K step 1).
2. Asynchronous written disagreement review (a deviation from "discuss"), if used.
3. α_min use per construct; gate margins (G2, G3, G6); the ABS acceptance criteria (S1, S2); decisions M1–M3.
4. Any single-researcher protocol amendment (P2-B), including new data collection for new events.
5. The adjudication method (third person vs documented non-blind researcher).
6. The Phase 3 review package (5 questions).
7. Annotator recruitment, funding and ethics, if annotators are paid participants.

---

## 18. Master validation matrix
| ID | Phase | Task | Human evidence | Original req. | Current evidence | Status | Single-annotator | Indep. reviewer | Supervisor | Proposed method | Sample | Acceptance | Est. hours | Depends on |
|---|---|---|---|---|---|---|---|---|---|---|---:|---|---|---|
| H05 | 2 | CAL1 review | C | M | packet | open | YELLOW (written, async) | A3, A4 | ack | written review | 78 cells | log complete | 3+4 | H08 |
| H06 | 2 | change requests / draft-0.6 | G/H | M | none | open | YELLOW | — | yes | CR register | — | approved version | 6 | H05 |
| H07 | 2 | rounds 2–3 | A, D | M | — | open | RED | 2 annotators | no | existing tools | 20 + 20 | protocol §5.4 rules | 2 + 2 each | H06 |
| H08 | 2 | self-declarations | J | M | — | open | n/a | — | no | form | 2 | signed | 0.5 | — |
| H09 | 2 | sample size and N | stat | M | — | open | GREEN | — | α_min | §6 bootstrap | — | recorded | 3 | H07 |
| H10 | 2 | freeze | H | M | — | open | GREEN | — | yes | version + date | — | hash | 1 | H09 |
| H11 | 2 | reliability | A, D | M | — | open | RED | ≥ 2 | yes | fully crossed | 150 | rule A2 | 15 each | H10 |
| H12 | 2 | adjudication | C | M | — | open | RED/YELLOW | third or documented | method | rule-based | disagreements | provenance | 5–8 | H11 |
| H13 | 2 | G2/G3/G6 | stat | M-cur | — | open | GREEN | — | margins | analysis | 150 | pre-set | 3 | H11 |
| H14 | 2 | convergent validity | F/I | SV | — | open | partly | — | yes | external measure | subset | pre-stated directions | 4–8 | H11 |
| H15 | 2/3 | AI-label verification | B/F | SV | — | open | from H11 | from H11 | no | crosstab/α | 150 | descriptive | 2 | H12 |
| H18 | 3 | Phase 3 review | H | M-cur | package | open | n/a | supervisor | yes | meeting | — | decisions | 1–2 | — |
| H20–22 | 4 | ABS criterion validation | F/I | SV | protocol + harness | blocked | inherits | from H11 | S1–S2 | harness | 150 | protocol §7 | 3–4 | H11, H25 |
| H24 | 4 | ABS new events | F/I | SV | — | needs data | YELLOW | audit subset | yes | new collection + labels | ≥ 100 new | protocol §7 | 20–30 + collection | H10 |
| H25 | 4 | M1–M3, S1–S2 | H | M-cur | listed | open | n/a | — | yes | ledger | — | recorded | 1 | — |
| H27 | 5 | RS definition or drop | G/H | M-orig | none | open | GREEN | expert opt. | yes | decision | — | recorded | 1–6 | — |
| H28–30 | 5 | RS labels and validation | A, D, F | if kept | none | open | RED | ≥ 2 | yes | second Phase 2 | pilot 20 + reliability | rule A2-type | 15–25 + annotators | H27 |
| H33 | S2 | benchmark S/D | A, D, F | M-cur | none | not started | YELLOW | ≥ 1 | yes | Design §G, §J | per pre-registration | Design G7 | large | H10, benchmark |
| H34 | all | scope decisions | H | M-cur | none | open | n/a | — | yes | meeting | — | recorded | 1–2 | — |

(H01–H04, H16, H17, H19, H23, H26, H31, H32, H35 are covered in §3; they are low-effort, optional or not human tasks.)

---

## 19. Proposed scripts and file structure (NOT created)
- `reports/Phase2/CAL1_WRITTEN_REVIEW_FORM_A3.xlsx` / `_A4.xlsx`: generated from the existing packet; one row per
  required cell; fields: reasoning, cause, suggested clarification.
- `scripts/phase2_cal1_written_review_intake_<date>.py`: hash and merge the returned forms into the disagreement log.
- `phase2_v1/04_codebook/CHANGE_REQUEST_REGISTER_draft-0.6.csv`: CR id, source cells, proposal, decision, date.
- Existing tools reused unchanged for rounds 2–3 and reliability: `build_packets_draft05.py`, `intake_draft05.py`,
  `convert_to_long_draft05.py`, `round_analysis_draft05.py`, `alpha_draft05.py`, `sample_size_and_N_draft05.py`,
  `adjudication_store_draft05.py`.
- `reports/phase4/ABS_HUMAN_VALIDATION_PROTOCOL_v1.sha256` + a ledger entry when frozen;
  `scripts/phase4_abs/validate_against_human.py` already exists.
- If P2-B: `reports/Phase2/PROTOCOL_AMENDMENT_01_SINGLE_RESEARCHER_<date>.md` (supervisor-signed) and
  `scripts/phase2_stability_repeat_packet_<date>.py`.

---

## 20. Execution roadmap
1. **Supervisor meeting** (H34, H18, H25 and approval of P2-A): scope, RS decision, asynchronous review, criteria.
2. Self-declarations (H08). Send the written review forms (H05).
3. Change requests → draft-0.6 (H06) → Round 2 (H07) → [Round 3] → §6 (H09) → freeze (H10).
4. Reliability round, 150 units (H11) → adjudication (H12) → gates (H13) → AI-label verification (H15).
5. ABS validation on the frozen labels (H20–H22), by protocol v1.
6. Optional: new-event collection for generalisation (H24); RS-1 only if approved; Stage 2 (H33).

---

## 21. Final answers
- **A. Simplest scientifically defensible path:** keep two annotators but make the work **asynchronous** (written
  review, emailed packets, no meetings). Defer RS by supervisor decision. Use the single 150-unit reliability sample for
  Phase 2 reliability, AI-label verification **and** ABS validation.
- **B. Minimum workload:** per annotator about 20–25 h in total (review, 1–2 calibration rounds, 150-unit reliability
  round); researcher about 30–40 h. About 5–6 weeks of calendar time, set by annotator availability.
- **C. What one researcher can complete alone:**
  - construct definitions and the RS decision (with the supervisor);
  - the duplicate rule;
  - data and error audits;
  - the change-request synthesis;
  - sample-size calculations;
  - the freeze;
  - all analyses and ABS validation runs;
  - documented non-blind adjudication;
  - and, on **new** articles, blind annotation as one rater plus test–retest stability.
- **D. Which tasks can share articles:** the RELIABILITY 150 serves Phase 2 reliability, AI-label verification and ABS
  validation (with the same labels). FINAL_VALIDATION 100 stays untouched as the holdout for any model retrained on human
  labels.
- **E. Which tasks require independent reviewers:**
  - calibration rounds and reliability (≥ 2 external annotators);
  - the round 1 review (A3, A4);
  - blind adjudication (a third person) if non-blind adjudication is not accepted;
  - an audit subset in any single-researcher design;
  - RS reliability, if RS is kept;
  - the Stage 2 transfer check.
- **F. Which tasks require supervisor approval:**
  - scope (RS, composite, title);
  - deviations and amendments;
  - α_min and gate margins;
  - the ABS criteria S1–S2;
  - the adjudication method;
  - the Phase 3 review;
  - recruitment, funding and ethics.
- **G. What human-dependent work remains:** everything in §3 marked open: H05–H15, H18, H20–H22, H24–H25, H27–H30
  (if RS is kept), H33–H34.
- **H. What can be completed using the existing 759-record corpus:**
  - Phase 2 calibration and reliability (frame units);
  - AI-label verification;
  - within-pool ABS criterion validation;
  - RS definition and pilot (if kept).
- **I. What requires additional data:**
  - ABS generalisation to new events;
  - engagement and cross-medium analyses;
  - Stage 2 P1–P5 (a veracity benchmark);
  - any single-researcher blind annotation (new articles).
- **J. What cannot be scientifically claimed even after single-researcher work:**
  - inter-annotator reliability or rule A2;
  - blind human ground truth on the existing corpus;
  - independent validation of ABS or RS;
  - generalisation beyond the 9 pilot events;
  - construct validity from one coefficient;
  - that the AI-assisted labels are human-verified.
