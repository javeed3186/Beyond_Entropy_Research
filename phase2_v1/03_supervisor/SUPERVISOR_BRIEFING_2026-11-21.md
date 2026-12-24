# Beyond Entropy — Phase 2 Supervisor Briefing

**Date:** 21 November 2026 · **Prepared by:** the researcher · **Status:** Phase 2 computational recovery
complete; human validation pending · Nothing in this briefing has been committed to version control.

## 1. Decisions requested

| # | Decision | Recommendation |
|---|---|---|
| D1 | Approve the revised scope: ABS/RS removed; Stage 1 (measurement on the pilot corpus) then Stage 2 (benchmark) | Approve |
| D2 | Fix α thresholds per construct **before** the main reliability round | α_min = 0.800 for S and D (they enter hypothesis tests), with the rule "lower bound of the 95% CI ≥ α_min" |
| D3 | Codebook decision points (draft-0.4 §10), especially S split, D scale and F | Keep the S split; use 3-level D; decide whether F is revised or dropped (see §4) |
| D4 | Annotator pool, ethics/consent, payment | At least 2 external blind annotators with written consent and a self-declaration (see §5) |
| D5 | Pre-registration of gates, thresholds and sample size | Pre-register after calibration, before the main round |

## 2. Where Phase 2 stands

The Phase 2 v0 dataset (759 records, 9 events; event E004 has no records) carried **AI-assisted labels
only**. The recovery work kept v0 intact and rebuilt Phase 2 as a reproducible measurement-study setup:

- **Provenance:** v0 hashed (315 files) and backed up to two verified off-repository locations.
- **Duplicates:** 759 records → 542 exact-content clusters → **498 proposed canonical units** (provisional).
  97 units (141 records) await 125 researcher review decisions.
- **Label audit:** 0 of 759 labels are human; 8 of 31 exact-duplicate clusters carry conflicting labels.
  The earlier Phase 3 finding that S differs most by event did not survive duplicate removal.
  **The AI-assisted labels cannot be used as measurements.**
- **Instruments:** codebook draft-0.4 (proposed, 8 decision points open), calibration protocol, reliability
  design, and a Krippendorff's α tool that reproduces Krippendorff's published worked example.
- **Collection caveat:** all records come from the GDELT DOC API (anchor date + 7 days). Four events
  (E001, E002, E008, E009) hit the 200-record retrieval cap, so their coverage is truncated.

## 3. Stage 1 pilot reliability (new)

Two annotators independently rated the same 40 items (30 random, 10 enriched) on draft-0.4. Ordinal α,
95% bootstrap CI (10,000 resamples):

| Construct | α, random 30 (primary) | 95% CI | Exact agreement |
|---|---|---|---|
| S_head (0–2) | 1.000 | 1.000–1.000 | 30/30 |
| S_body (0–4) | 0.845 | 0.656–0.964 | 25/30 (all differences 1 point) |
| D (0–2) | 1.000 | 1.000–1.000 | 30/30 |

How to read these figures:

- **This is a pilot, not the reliability round.** The codebook is unapproved, there was no calibration,
  and the thresholds were not fixed in advance; no construct is declared passed or failed.
- **The 1.000 values are not precise.** With zero disagreements the bootstrap interval collapses; 30 items
  cannot rule out materially lower reliability. D is also dominated by one value (83% D = 0; D = 2 never
  used).
- **S_body is the informative construct.** Under the proposed CI rule, its lower bound (0.656) would not
  meet 0.800, nor 0.667. The main round needs a calibrated codebook and a larger, pre-calculated sample.
- Two annotators completed the 40-item preliminary annotation pilot. The annotation was conducted
  unsupervised, and independent, manual completion was reported by the annotators to the researcher but was
  not independently verified. The pilot agreement statistics are retained as preliminary findings. File
  properties and timing records could not be fully reconciled with the reported workflow; these
  observations do not establish AI use, misconduct, or dependence. Detailed observations are documented
  separately in the provenance audit.

Full report: `stage1_pilot_reliability/reliability_pilot_01/PILOT_RELIABILITY_REPORT.md`.

## 4. Codebook decisions the pilot informs

| Decision point | Pilot evidence | Recommendation |
|---|---|---|
| DP-S1: split S into S_head and S_body | Agreement differs sharply between the two parts | Keep the split |
| DP-D1: D on 3 or 5 levels | Level 2 of 3 never used in the random sample | 3 levels; 5 would add unused categories |
| Evidence-span rule (§8) | Both annotators omitted 13–14 required spans, often reasoning in notes instead | Clarify in training, or require spans only for S_body ≥ 2 and D ≥ 1 |
| DP-F1: revise or drop F | Not tested in the pilot | Supervisor decision; dropping F narrows the study to S and D |

Not informed by the pilot: DP-U1 (units), DP-E1 (events), DP-C1 (calibration), DP-A1 (annotators).

## 5. Proposed next steps

| Step | Owner | Depends on |
|---|---|---|
| 1. Complete 125 canonical-unit reviews (pairs, text quality, event relevance) | Researcher | — |
| 2. Decide codebook points; freeze as draft-0.5 for calibration | Researcher + supervisor | D3 |
| 3. Fix thresholds; recruit and consent annotators | Supervisor | D2, D4 |
| 4. Calibration rounds (≤ 3) on fresh items, with an annotator self-declaration (device/app, actual time, tools used, no discussion) | Researcher + annotators | 2, 3 |
| 5. Sample-size calculation; pre-register; freeze codebook v1.0 | Researcher + supervisor | 4, D5 |
| 6. Main reliability round on finalised canonical units; then Phase 3 on human labels | Researcher + annotators | 1, 5 |

## 6. Other items to note

- **Version control:** the Phase 2 v1 and Stage 1 work is not yet committed; committing is pending the
  researcher's decision.
- **Citations to verify before use:** the α reference levels (0.800 / 0.667, Krippendorff, *Content
  Analysis*, 4th ed., 2019) and the published worked-example values used in the tool's self-test.
