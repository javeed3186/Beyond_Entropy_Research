# Beyond Entropy Research — Roadmap Audit and Reconciled Execution Plan (2026-11-23)

Read-only audit of every phase's instructions, work packages and progress bars. No research file was changed.

## 1. Instruction sources and their authority (highest first)

| # | Source | Classification |
|---|---|---|
| 1 | Researcher's explicit instructions of 2026-11-22/23 (Phase 4 decisions; ABS name "Attention-Bias Score"; RS feature-only prototype; Phase 6 exploratory scope; A3/A4 clarification) | CURRENT AND APPROVED |
| 2 | Decision ledger (219 rows), codebook/protocol draft-0.5, RB-04, frame v1 | CURRENT AND APPROVED |
| 3 | Repository implementation and outputs (verified today) | CURRENT, evidence of what exists, not of correctness |
| 4 | Recovery Research Design (Stage 1 / Stage 2) | VALID AND RETAIN for gates and theory; its "drop RS and ABS composite" recommendation is **partly superseded** by source 1 for RS (prototype approved) and **followed** for the composite; it still requires supervisor approval (§I) |
| 5 | 13 Nov progress dashboard / six-phase roadmap (chat) | HISTORICAL for its percentages; VALID AND RETAIN for phase objectives and work-package intent |
| 6 | `README.md` §18–20, `research_progress.md` | HISTORICAL / SUPERSEDED: describes Media Cloud as the current phase (the corpus is GDELT-only), defines ABS as a "reliability-related score", and a 50–100-event plan never executed |
| 7 | `PHASE 2 PROCESS DONE.md` (2026-10-20), Phase 2 v0 reports (25 Oct) | HISTORICAL; accurate for their date |
| 8 | Phase 3 tracker / report (1 Nov) | VALID AND RETAIN; its "pending verification" items remain open |

**Conflicts found**
- **ABS meaning:** README "reliability-related score" vs roadmap "Attention-Bias Score" vs the Phase 4 prompt's "Automated Beyond-Entropy Scoring System". **Resolved by source 1: Attention-Bias Score.**
- **"Ablation":** README = removing reliability components from the Stage 2 *sample-selection method* (TTA); roadmap Phase 6 = "whether each ABS component contributes meaningfully" (to an unspecified outcome). Neither is defined for the current data → see Phase 6.
- **RS:** README "reasoning/source-related score"; roadmap features (citations/sources, claims per sentence, connectives); Recovery Design "no definition, scale or annotation rule; drop". **Current: feature-only prototype (source 1); supervisor approval still outstanding.**
- **Engagement / medium:** README and roadmap Phase 6 assume engagement and multi-medium data; the corpus has neither.

## 2. Phase-by-phase audit

| Phase | Existing instructions | Verified completed work | Remaining work | Instruction problems | Order / dependency problems | Recommended corrections | Final approved sequence |
|---|---|---|---|---|---|---|---|
| **1 Data** | Roadmap: events, collection, matching (100 %); research_progress: 50–100 events | 10-event register, 9 with records, 759 records, all GDELT, anchor +7-day windows verified; text QA | none for the pilot corpus | "100 %" refers to the **pilot corpus**; the 50–100-event plan and Media Cloud migration (README) were never executed | none for current scope | Relabel: "complete for the 10-event pilot corpus"; README §20 is stale (do not follow) | Closed (pilot scope); Track B (5,200 items) future |
| **2 Annotation & codebook** | Roadmap: "100 % complete for agreed release", "primary human annotation"; protocol draft-0.5: training → calibration (≤3) → freeze → reliability → adjudication | v0 release (759 records, **AI-assisted researcher-approved labels**); Phase 2 v1 frame, codebook/protocol draft-0.5, tools (55 tests), training returns (provenance pending), calibration packets | independent calibration; reliability round; adjudication (needs A5); freeze | Dashboard wording "primary human annotation" is **incorrect** (Phase 3 report, RB-04); "100 %" conflates the v0 release with human reliability | Phase 3 inference was run on v0 labels **before** any human reliability (research design gates require reliability first) — historical, already disclosed in Phase 3 | Split into **2a v0 release (complete, AI-assisted)** and **2b human reliability (blocked)**; record A3/A4 clarification | 2b: genuine A4 return → independence check → round-1 analysis → review → (round 2) → freeze → reliability → adjudication |
| **3 Statistics** | Tracker: all tasks checked; "pending verification" (supervisor review, terminology, Git) | descriptive, KW + Holm, domain analyses; dedup sensitivity (A reproduces exactly) | supervisor review; terminology check | Dashboard "important findings: all three dimensions show significant event differences" omits that **S effects largely disappear after deduplication** (ε² 0.23 → 0.04) | uses AI-assisted labels (see Phase 2) | Carry the dedup result and the AI-label caveat forward into every Phase 3 claim | Closed pending supervisor review |
| **4 ABS** | Roadmap WP1–WP6 (framework → architecture → inputs → scoring → implementation → testing/documentation); target-label safeguard | WP1–WP6 delivered as **experimental prototype**: 4 components, no composite, 21/21 tests, byte-identical re-run, leakage audit | ledger record (dry run ready), rename to Attention-Bias Score, closure; human validation (blocked) | WP3 (inputs) placed **after** WP2 (architecture) although data determine architecture; **no WP for the target-label decision** (the roadmap's own safeguard; became P4-01); WP6 conflates software testing with scientific validation; "engagement-oriented formatting" presumes engagement data | composite with regression weights required a target that does not exist → superseded by decision | Order: framework → inputs → target-label decision → architecture → scoring → implementation → **6a software tests** / **6b validation (blocked: human labels)** | Close as "experimental prototype — implemented, tested, reproducible, not human-validated" |
| **5 RS** | Roadmap: define theory → RS codebook → target labels → features → scoring model → held-out evaluation → documentation | nothing | everything | No RS definition in any repository file; roadmap features only; "counting connectives ≠ reasoning quality" (roadmap itself) | Roadmap order is **correct**; the approved prototype legitimately covers only steps 1 (partial), 4, 7; steps 2, 3, 5, 6 are **blocked** (no codebook, no labels) | Write the construct/scope and the **feature specification before computing any feature**; no aggregate score | 5.1 definition & scope → 5.2 feature spec (fixed) → 5.3 implementation + tests → 5.4 descriptive outputs & internal checks → 5.5 documentation; blocked: 5.6 codebook, 5.7 labels, 5.8 scoring/validation |
| **6 Hypothesis testing** | Roadmap table: ABS–RS, engagement regression, cross-medium, held-out, ablation, weight sensitivity, error analysis, robustness; Recovery Design P1–P5 | nothing | the testable exploratory subset; untestable matrix | **No formal hypotheses exist** for the current corpus (P1–P5 belong to Stage 2 on a benchmark); engagement, medium, veracity variables do not exist; weight sensitivity meaningless without a composite; ablation undefined | Phase 6 assumes **validated** ABS/RS — neither is validated, so every Phase 6 result is exploratory | Title it "exploratory analysis", **write the analysis plan before running anything**, define ablation explicitly, drop weight sensitivity | 6.0 plan (fixed) → 6.1 ABS–RS associations → 6.2 ablation → 6.3 error analysis → 6.4 robustness → 6.5 untestable matrix → 6.6 report |

## 3. Work-package corrections (future phases)

**Phase 4** (closing): WP1 ✔ framework; WP3 ✔ inputs; *WP3b target-label decision* ✔ (P4-01, record in ledger); WP2 ✔ architecture; WP4 ✔ scoring (no composite); WP5 ✔ implementation; WP6a ✔ tests; **WP6b human validation — BLOCKED**; WP7 closure: ledger + tracker + rename.

**Phase 5** (acceptance criteria in brackets):
- 5.1 Construct and scope [document stating what RS indicators measure and do not measure; source = 13 Nov roadmap; no claim of reasoning quality]
- 5.2 Feature specification [every feature defined, unit, formula, missing-data rule — fixed before computation]
- 5.3 Implementation + tests [modular functions; unit/edge tests pass; deterministic]
- 5.4 Outputs and internal checks [features for all units; distributions; redundancy among features; no labels used]
- 5.5 Documentation [feature dictionary, limitations, reproducibility]
- 5.6–5.8 RS codebook, labels, scoring model and validation — BLOCKED (requires researcher definition and human annotation)

**Phase 6**:
- 6.0 Prerequisite checklist + analysis plan, written and hashed before any Phase 6 statistic is computed
- 6.1 ABS–RS association (Spearman with content-cluster bootstrap CIs; event-stratified check) — exploratory
- 6.2 Ablation, defined as: contribution of input parts (headline-only vs body-only vs both) to each supervised ABS component; and RS feature-group removal from any RS–ABS association model — fixed in 6.0
- 6.3 Error analysis: ABS out-of-fold errors vs v0 labels by class and event; descriptive discrepancies vs the provisional A3 reference on 40 units (out-of-fold predictions only; scale mismatch stated)
- 6.4 Robustness: record vs input-group level; excluding label-conflict groups; per-event stability where n permits
- 6.5 Untestable matrix (engagement, cross-medium, P1–P5, human validation, reliability)
- 6.6 Report

## 4. Progress bars — corrected

The 13 Nov "3 / 6 = 50 %" counts phases as equal milestones and counts AI-assisted Phase 2 labels as completed annotation.
It is replaced by two measures per phase, each based on evidence:

| Phase | Implementation (deliverables exist and are tested) | Scientific validation | Comment |
|---|---|---|---|
| 1 | complete (pilot scope) | collection verified | corpus is a pilot (9 events) |
| 2a v0 release | complete | **not validated** (AI-assisted labels) | |
| 2b human reliability | infrastructure complete; training reported; calibration round 1 **compromised** | **none** | blocked on a genuine A4 return |
| 3 | complete | descriptive of AI-assisted labels; S event effect not robust to deduplication | supervisor review pending |
| 4 | complete (prototype) | **none** (no human labels); fails across events | close as experimental prototype |
| 5 | not started | not possible now | prototype only |
| 6 | not started | exploratory only | several questions untestable |

No single percentage is given: averaging implementation with validation would be misleading.

## 5. Transitions

- 1 → 2: valid (corpus frozen, hashed).
- 2 → 3: **premature by the research design's own gates** (inference before human reliability). Already disclosed in Phase 3; carry forward.
- 3 → 4: Phase 3's syndication finding correctly informed Phase 4 (content-cluster grouping). D's zero-inflation (87.6 %) predicted the weak D component.
- 4 → 5: independent; shared text pipeline only.
- 4/5 → 6: Phase 6 must not treat ABS predictions or RS features as validated measurements; all Phase 6 results are exploratory.

## 5a. Refinements accepted by the researcher (2026-11-23), fixed before any Phase 6 result exists

**Experiment types are kept distinct**
- *Input ablation*: remove an input (headline or body) from a supervised model and measure the change. Performed.
- *Component ablation*: remove a component from a composite ABS and measure its contribution to an outcome.
  **Not performed**: no composite exists (P4-SCOPE-01) and no outcome is defined. No claim about component
  contributions to an ABS score will be made.
- *Feature-group sensitivity (RS)*: see below; **omitted**.

**Input ablation (Phase 6.2): exact specification**

| Item | Specification |
|---|---|
| Question | How much of each supervised ABS component's agreement with the v0 AI-assisted labels is carried by the headline text, the body text, or both? |
| Components | C1 Sensationalism (S), C2 Framing intensity (F), C3b D classifier. Not C3a (alignment proxy needs both texts by definition) and not C4 (label-free). |
| Variants | (i) headline + body (reference = Phase 4 v1 model); (ii) headline only; (iii) body only |
| Model | identical to Phase 4 v1 `TextClassifier` (TF-IDF word 1–2 grams, min_df 2, sublinear tf, max 20,000 features; LogisticRegression C = 1.0, class_weight balanced); no tuning |
| Target / data | v0 label of each input group; the Phase 4 v1 units (S 544, F 542, D 545) |
| Split | the **same** 5-fold content-cluster folds as Phase 4 v1 (seed 20261122); identical fold assignment for all variants |
| Leakage control | vectoriser and model fitted inside each training fold only; no cluster in two folds (asserted) |
| Metrics | out-of-fold accuracy, macro-F1 (present classes), QWK; paired content-cluster bootstrap (1,000, seed 20261122) of the difference variant − reference for macro-F1 and QWK |
| Can support | whether headline or body text carries the signal that predicts the AI-assisted labels within this corpus |
| Cannot support | anything about the constructs themselves, human judgements, cross-event generalisation, or component contributions to a composite ABS |
| Classification | exploratory |

**RS feature-group sensitivity: omitted.** The RS prototype produces separate features with no aggregate score and
no model. ABS–RS associations are computed feature by feature (one coefficient per RS feature × ABS indicator), so
"removing a feature group" would only delete rows from that table; it tests nothing. A multivariate model (e.g.
predicting ABS outputs from all RS features) would treat unvalidated ABS predictions as an outcome and is not
defensible. Per-feature associations are reported instead.

**Phase 6 analysis plan**: written after Phase 5 is implemented (its variables must exist), versioned, hashed
with SHA-256, the hash recorded in the ledger, and re-verified before every Phase 6 run. The hash is an
integrity safeguard only; it does not establish validity.

**Execution order**: (1) Phase 4 closure; (2) Phase 5 prototype; (3) Phase 6 plan, freeze and hash;
(4) Phase 6 analyses; (5) tests, audit, documentation, final status report.

## 6. Decisions still needed from the researcher (none blocks tomorrow's work)
1. Supervisor approval of the scope changes (RS prototype instead of a validated RS; no ABS composite; no engagement / cross-medium analyses).
2. A genuine, independent A4 Calibration Round 1 return.
