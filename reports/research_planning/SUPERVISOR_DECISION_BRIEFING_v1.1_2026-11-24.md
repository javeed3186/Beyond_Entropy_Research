# Beyond Entropy — Supervisor Decision Briefing (planning framework v1.1, 24 November 2026)

> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** This briefing requests decisions. None of the decisions below
> has been taken yet.
> - It follows the Phase 2 briefing of 21 November 2026 (`phase2_v1/03_supervisor/SUPERVISOR_BRIEFING_2026-11-21.md`),
>   which remains unchanged. Its decisions D1–D5 were never recorded.
> - Full plans: `v1.0_2026-11-24/`, `v1.1_2026-11-24/`, and the supporting audits in this folder.

## 1. Where the project stands (verified from repository files and data)
| Item | Finding |
|---|---|
| Corpus | 759 GDELT articles, 10 events (E004 empty), 419 domains; 733 eligible records; 548 unique headline–body groups; 517 content clusters |
| **Retrieval truncation (new)** | Raw GDELT files hold exactly **200** records for E001, E002, E008 and E009 (collector limit 200), and exactly **20** for E003, E007 and E010 (an earlier collector limit of 20). Only E005 (30) and E006 (135) are below the limit. **7 of 9 events are truncated**, so event sizes and event comparisons partly reflect retrieval limits. The 21 Nov briefing noted the 200-limit only |
| Corpus labels | all S/F/D labels are AI-assisted and researcher-approved; no human corpus labels. The researcher has seen them, so is not a blind annotator on this corpus |
| Human agreement | **Pilot** (A1/A2, draft-0.4, 40 items): α S_head 1.00, S_body 0.88, D 0.92 (provenance caveats; pilot units excluded from formal reliability). **Calibration Round 1** (A3/A4, draft-0.5, 40 units, provisional): α S_head 0.25, S_body 0.28, D 0.10, F1 0.84, F2 0.34, F3 0.11, F4 0.10, F5 0.30. No construct meets rule A2 |
| A4 provenance | five file versions; the original preserved return was overwritten; the current file is accepted provisionally on the researcher's statement; self-declarations not received |
| Phase 3 | event differences in AI labels; the S effect largely disappears after deduplication (η²_H 0.23 → 0.04); F robust; 95 / 95 numbers verified |
| Phase 4 (ABS) | weak agreement with AI labels; fails on held-out events; learns event identity; the D classifier cannot represent headline–body pairs; external clickbait check ρ ≤ 0.09 |
| Phase 5 (RS) | 13 surface features; no construct, codebook or labels |
| Phase 6 | exploratory analyses only; the central entropy question not started |
| Submission | Stage 1 report written (`reports/final_submission_20261124/`). **Its limitations section does not yet disclose the retrieval truncation** |
| Reproducibility | analyses rerun byte-identically. `requirements.txt` omits scikit-learn, joblib and sentence-transformers. Most work since commit `6cbdadd` is untracked; data folders are git-ignored |

## 2. Proposed redesign (v1.1; all six phases retained)
- **Phase 1:**
  - v1 corpus frozen;
  - **D-C** a new corpus, with ≥ 20 events and paginated, uncapped, pre-registered sampling;
  - **D-B** a veracity benchmark: FakeNewsNet (PolitiFact, GossipCop) plus BuzzFeed-Webis 2016;
  - **D-X** external human datasets, kept separate.
- **Phase 2:** codebook v0.6.
  - Part A: S_head, S_body, D, F1–F5. Part C: four RS dimensions.
  - 3 trained external annotators; written disagreement review; 2 calibration rounds; freeze; reliability round;
    adjudication.
  - Annotation of training, dev and test units, and of the Phase 6 sample, blind to veracity.
  - Reliability rules and scale collapses fixed before the freeze.
- **Phase 3:** measurement statistics on human labels, using mixed models for outlet and cluster.
- **Phase 4:** ABS as a validated **profile**: S_head and S_body models, a pair-based D model, F if reliable. Tests on
  held-out events and outlets.
- **Phase 5:** RS redefined as the **Reasoning-and-Substantiation profile**.
  - Dimensions: attribution, evidential support, epistemic qualification, explanatory structure. Kept separate; a
    composite only under theoretical and unidimensionality rules.
  - External convergent checks: PARC 3.0, NewsClaims, Webis-Editorials-16.
  - Not a measure of reasoning quality.
- **Phase 6:**
  - **Experiment 1 (confirmatory):** confident errors vs confident correct predictions, plus a non-confident reference
    set; stratified sampling with design weights; outlet-cluster CIs. The primary shift is **source-held-out within
    domain**; cross-domain, temporal and BuzzFeed-Webis conditions are secondary.
  - **Experiment 2 (conditional):** risk-based exclusion vs entropy-only selection in test-time adaptation at matched
    retention, with random-exclusion and oracle controls. Confirmatory only if its prerequisites hold.
  - **Additional analyses:** ABS–RS relationship, engagement (Upworthy), post vs article, held-out generalisation.

## 3. Resources (estimates; no costs committed)
| Resource | Estimate | Basis |
|---|---|---|
| Annotation | ≈ 550–800 annotator-hours (3 annotators), plus 2 experts × 4–6 h for the RS content review | measured 5–7 min per unit (A3/A4); sample sizes provisional until power simulation |
| Researcher | ≈ 300–450 h | task estimates in v1.0 §J and v1.1 R6 |
| Compute | CPU for linear models; tens of GPU-hours for transformer fine-tuning and test-time adaptation (not measured) | — |
| Calendar | ≈ 7–9 months | critical path: recruitment → calibration → reliability → Phase 6 sample |
| Cost | annotator-hours × the institution's rate (not known) | — |

## 4. Decisions required
| # | Decision | Recommendation |
|---|---|---|
| S-1 | Approve the six-phase integrated framework v1.1 as the research plan (Version 2), with v1 frozen as the pilot | approve |
| S-2 | Reliability rules: rule A2 for confirmatory use; 0.667 for descriptive use; the pre-registered collapse list (D → binary; S_body → 3 levels; F5 and RS R1/R2/R4 → binary), only before the freeze | approve |
| S-3 | Annotators: 3 trained external annotators; recruitment route; payment; consent/ethics approval; whether A3/A4 continue | approve 3; confirm ethics route |
| S-4 | Benchmarks: FakeNewsNet primary, BuzzFeed-Webis secondary; primary shift = source-held-out within domain | approve, subject to licence verification |
| S-5 | Pre-registration: where (e.g. OSF or a dated committed file) and the unresolved values (the smallest effect of interest; confidence quantile; CE:CC ratio; outlet caps; retention levels; seeds; composite thresholds) | decide venue; fix values with the researcher |
| S-6 | RS terminology ("Reasoning-and-Substantiation profile") and its composite rule | approve |
| S-7 | Experiment 2: if prerequisites fail, run as labelled exploratory, or not at all | decide |
| S-8 | Current submission: accept the Stage 1 report with a correction disclosing the retrieval truncation; answer the 5 Phase 3 review questions | approve the correction |
| S-9 | Resources: annotation budget, GPU access, timeline | decide |
| S-10 | Version control: a commit and archiving plan for the currently untracked research work and git-ignored data | approve a plan (no commit made yet) |

## 5. What happens after the decisions
Pre-registration (S1 in the roadmap), then annotator recruitment, and in parallel:
- the corpus v2 design;
- the benchmark licence audit;
- external dataset audits.

Nothing is executed before approval.
