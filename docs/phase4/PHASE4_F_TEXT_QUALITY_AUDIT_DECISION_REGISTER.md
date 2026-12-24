# Beyond Entropy Research
## Phase 4 — F Text-Quality Audit and Decision Register

**Date:** 19 November 2026  
**Status:** Findings consolidated; final eligibility decisions pending.

### 1. Audit scope

The documented F candidate pool contains:

- 174 publication records
- 121 headline-body input groups
- 108 content clusters
- 53 clusters flagged by the quality-screening heuristic
- 55 unflagged clusters

A heuristic flag is a prompt for review, not proof of contamination. An unflagged result does not guarantee article quality.

### 2. Confirmed contamination

**Records 459, 460 and 461 — E006**

These three records share 104 substantial paragraphs, all appearing in all three records despite unrelated article topics:

- 459: Daisy Chain festival
- 460: OC ballot measure
- 461: Cheap dates

Record 461 also shifts into unrelated material about Forest Lawn Drive safety, a Los Angeles mayoral plan, California high-speed rail expenses, Tropical Storm Rachel and black bear coexistence.

**Recommendation:** Hold the affected shared-content cluster from F model input. Preserve all three source records and their original F scores. Excluding only one record would not resolve the shared-content problem.

**Record 386 — E003**

The Ebola report is independently identified as contaminated.

**Recommendation:** Hold record 386 from F model input. Preserve its source record and score. Do not infer that other E003 records are contaminated.

### 3. Other records requiring review

| Record / cluster | Finding | Recommended treatment |
|---|---|---|
| 51 — AMD CES live updates | Very long live-update format | Review coherence and scoring unit |
| 263 — Delhi Red Fort live updates | Long live-update format | Review coherence |
| 4, 11 — Delhi Red Fort | Long live-update format | Review coherence |
| 388 — ASEAN News Headlines | Possible roundup format | Check article-level assessability |
| 656 — Oscars live updates | Live-update format | Review coherence |
| 684, 683 — Oscar win | Short texts | Check completeness; length alone is not grounds for exclusion |
| 487 — Hot Talk Radio | Content-type concern | Check whether it is a news article |
| 413 — Florida heat | Heuristic flag | No automatic exclusion |
| 615 — SpaceX | Heuristic flag | Inspect if evidence warrants |
| 653, 757 — mixed titles | Possible title/text mismatch | Review |
| 603 — US-Iran market wrap | Possible mixed-topic input | Review coherence |
| 566 — Google I/O highlights | Content-boundary concern | Review |
| 277 — Red Fort explosives | High F score may be plausible | Keep sourcing quality separate from F |

These are not confirmed exclusions.

### 4. Eligibility rules

1. Confirmed multi-article contamination: hold the affected input from model use.
2. Incomplete extraction: hold until completeness is established.
3. Non-article content: assess whether it can validly receive an article-level F score.
4. Long live updates: length alone does not justify exclusion.
5. Short articles: retain if complete and assessable.
6. Syndicated copies: preserve existing input grouping.
7. Heuristic flags: never use as automatic exclusion decisions.
8. F scores: do not change scores during the text-quality audit.

### 5. Calibration status

The calibration sample contains 14 clusters:

| F class | Clusters |
|---|---:|
| F0 | 3 |
| F1 | 3 |
| F2 | 3 |
| F3 | 3 |
| F4 | 2 |

All nine events are represented. Only two independent F4 clusters exist, limiting high-class calibration.

Preliminary observations include:

- Record 416: F0 plausible.
- Record 656: F0–1 plausible.
- Red Fort factual reports 324, 325, 334, 338, 339 and 353: F0 plausible.
- Record 561: F1 plausible.
- Record 22: F1–2.
- Record 124 and 148: F2–3.
- Records 467, 468, 469 and 486: F2.
- Records 639 and 647: F2.
- Record 386: contaminated and unassessable.
- Record 59: F2–3.
- Record 378: F3 plausible.
- Record 51: F2–3 may be more defensible than F4 because of competing topics.
- Record 277: F3–4 plausible; sourcing quality is a separate issue.

These are calibration observations, not approved score changes.

### 6. F operational definition

Framing Intensity measures the degree to which an article consistently emphasizes a particular interpretation, causal explanation, responsibility assignment or evaluative perspective.

It is not simply sensationalism, emotional language or frame valence. Neutral language can still have high framing intensity.

The proposed coherence rule is:

> Higher scores require one perspective to organize the article consistently; substantial competing perspectives limit the score when they prevent one perspective from dominating the overall presentation.

The recurrence thresholds discussed during calibration remain proposals unless formally approved:

- F0: no discernible interpretive perspective.
- F1: brief or limited suggestion of a perspective.
- F2: recurrence in at least two substantive parts.
- F3: perspective shapes several substantial parts and the overall presentation.
- F4: perspective dominates the headline and most substantive parts.

### 7. Decisions still required

Before the F candidate pool is frozen:

1. Record the eligibility decision for the shared-content bundle 459/460/461.
2. Record the eligibility decision for record 386.
3. Resolve incomplete-extraction and non-article cases.
4. Review the live-update and roundup inputs for scoring-unit coherence.
5. Freeze a versioned F eligibility register.
6. Record which calibration rules are approved and which remain proposals.
7. Generate F model folds only after eligibility is frozen.

### 8. Closure statement

The F text-quality audit has identified confirmed contamination and additional review cases. It is not yet closed.

No original source data or F scores have been deleted or overwritten. The final eligibility register and approval record must be completed before F model training and evaluation.
