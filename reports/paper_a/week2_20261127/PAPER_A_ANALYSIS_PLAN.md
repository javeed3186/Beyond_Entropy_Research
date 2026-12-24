# Paper A: Analysis Plan, Week 2 Step 1 (written before any computation, 2026-11-27)

**Status:** pre-specified plan, written and hashed **before** any analysis is run. Nothing was computed for this
plan. All inputs are read-only.

**Authority:** Command [N+8]. Follows the Week 1 claims sheet
(`reports/paper_a/week1_20261127/PAPER_A_CLAIMS_SHEET.md`, SHA-256
`c4c5e5e9e9a88e1840fea97e2890040c66b9ff91cba554ec0b639b35efa224f6`) and AM1 r6 §I.1.

**Change rule:** any change to this plan after its hash is recorded needs a dated, hashed amendment made **before** the
script is run. Results produced under an unregistered change are reported as deviations.

---

## 0. Inputs (read-only) and population

| Input | Path | SHA-256 |
|---|---|---|
| V1 frozen dataset (labels, eligibility, event, url, domain) | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| V1 article texts (url-matched `text`, as in the Phase 3 dedup analysis) | `data/processed/pilot_text_dataset_review_ready.csv` | `6cebb5b054e8df4622c676a2c5a49e3325108e09e0d7a7bbef2227c3eff7f730` (as recorded in the dedup run's `RUN_METADATA.json`; **re-verify at run time; abort on mismatch**) |
| RS features (one row per input group) | `models/phase5_rs_v1/run_20261123/rs_features.csv` | `ab698f4f1be9c97c10603e7d7a816749c969a29e7d1e8f69554a95476e09cd53` |
| Normalisation and hash rule | `scripts/reconcile_phase4_labels.py`: `normalize` (line 19), `digest` (line 23), cluster rule (lines 151–153), input-group rule (lines 155–160) | `2c70a537ecdb0d3133c196dc9cfa2d4a5f8177632232c868c765782ed48256ba` (loaded by path, as in the Phase 3 script) |

**Population:**
- **Records:** `final_eligibility_decision` ∈ {eligible, eligible_with_quality_caveat}.
- **Events:** E001, E002, E005, E006, E008, E009 (the same 6 as the Phase 3 dedup analysis and the RS event tests).
- **Expected counts at run time; abort on mismatch:**
  - 702 eligible records (701 with a non-missing D);
  - 517 input groups;
  - 486 content clusters;
  - 0 cross-event clusters.

**Measures** (13; every one is reported, none is selected):
- **AI-assisted labels:** **S** (`final_S`), **F** (`final_F`), **D** (`final_D`).
- **Automatic text features:** all **10 RS features**, `FEATS` in `build_report_assets.py` (lines 257–263):
  - R1 attribution: `attribution_verbs_per_1k_words`, `according_to_per_1k_words`, `quoted_spans_per_1k_words`,
    `attributed_sentence_share`, `named_attribution_sentence_share`;
  - R2: `numeric_sentence_share`;
  - R3: `hedged_sentence_share`;
  - R4: `causal_connectives_per_1k_words`, `contrastive_connectives_per_1k_words`,
    `inferential_connectives_per_1k_words`.

**Deviation from Command [N+8], recorded (P-1):** the command lists **S_head and S_body**. **The V1 dataset has no
such columns.** It has a single `final_S` (plus `human_final_S`, `ai_provisional_S` and other workflow columns).
S_head and S_body are V2 codebook constructs. This plan therefore uses `final_S` as **S**, and does not invent
S_head or S_body values.

**Effect size:** η²_H = max(0, (H − k + 1)/(n − k)), with k = 6 events; Kruskal–Wallis H from
`scipy.stats.kruskal`. This is the same formula as `phase3_dedup_sensitivity_20261122.py` line 64 and
`build_report_assets.py` line 73.

## 1. Common units: fixes A6 and D9

Every measure is computed at three levels:

| Level | Unit | n | How a measure's value is assigned to the unit |
|---|---|---:|---|
| **L0** | record | 702 (D: 701) | **labels:** the record's own value. **RS:** the value of the record's input group (identical headline + body, so identical text-based features) |
| **L1** | input group (identical normalised headline + body; reconcile lines 155–160) | 517 | **labels:** one **randomly drawn member record** per unit (see below). **RS:** the input group's value |
| **L2** | content cluster (identical normalised body; reconcile lines 151–153) within event | 486 | **labels:** one randomly drawn member record. **RS:** one randomly drawn member input group |

**Representative draws:** the single seeded draw of earlier analyses is replaced by **B_draw = 1,000 random
representative draws** per level.
- **Same procedure for all measures:** in each draw, one member is chosen uniformly at random within each unit, with
  the same draw applied to all 13 measures.
- **Report:** per measure and level, the **median η²_H** across draws and the **2.5–97.5% range** across draws. This
  range describes draw variability. It is **not** a confidence interval.
- **Cluster-mean variant** (sensitivity): at L1 and L2, the unit's value is the mean over its members. For RS at L1,
  it equals the single value.

**Note recorded before computation:**
- RS features are computed from the body only (`run_phase5_rs.py` lines 28–33). Members of one exact content
  cluster therefore share RS values.
- So for RS at exact-hash L2, draws can differ only in which value is attached to the unit, and those values are
  identical. RS draw variability is expected to be about 0 at exact-hash L2 and non-zero only for the near-duplicate
  clusterings (§3).

## 2. Uncertainty: cluster bootstrap

- **Resampling unit:** **L2 content clusters**, the unit of independence. Resampling is **stratified by event**:
  clusters are resampled with replacement within each event, keeping each event's cluster count. **B_boot = 2,000.**
- **Per resample:**
  1. rebuild L0, L1 and L2 from the resampled clusters (all members of a drawn cluster come with it);
  2. draw **one fresh random representative** per L1/L2 unit, using the same procedure as §1, so draw variability
     enters the interval;
  3. compute η²_H at L0, L1 and L2, and the **differences L0 − L2 and L1 − L2**, for all 13 measures.
- **Report:** percentile 95% CIs (2.5th and 97.5th percentiles) for each η²_H and each difference. Report the number
  of valid resamples; a resample is invalid if any event loses all units for a measure.
- **Interpretation stated in advance:** **the L0 value is the pseudo-replicated estimate**, i.e. what an analysis
  that ignores syndication would report. L2 is the estimate with each identical body counted once.
- **Not resampled:** events (6, fixed), and outlets/domains. A domain-stratified bootstrap is a possible later
  sensitivity; it is not pre-specified here.

## 3. Near-duplicate sensitivity (V1 used exact hashing only)

- **Similarity:**
  - **exact Jaccard** on **5-word shingles** of the normalised body, using `normalize` from the reconcile script on
    the **first 2,000 characters** of the normalised body;
  - computed over **all pairs within an event**;
  - **pure Python** (standard library only; no new dependencies; no MinHash). Pairs are formed between the L2 exact
    clusters of an event; n ≈ 486 units in total, so all-pairs exact Jaccard within events is feasible.
  - Bodies with fewer than 5 words produce no shingles and are never merged by Jaccard.
- **Thresholds:** J ≥ **0.5 / 0.6 / 0.7**.
  - **Source:** "following arXiv 2611.09203" (researcher-provided; **[UNVERIFIED]**: not checked in this command,
    which allows no network access).
- **Clusters:**
  - at each threshold, take **connected components** of the graph whose nodes are exact clusters and whose edges are
    pairs with J ≥ threshold, within an event only;
  - the result is level **L2(J)**;
  - L0 and L1 are unchanged.
- **Repeat §1 and §2 at each threshold.** The bootstrap resamples **L2(J) components**, stratified by event.
- **Report per threshold:** the number of L2(J) units; the number of exact clusters merged; **how many fewer
  independent units each threshold gives than exact hashing (486)**, per event and in total; and the distribution of
  component sizes.
- **No human review of pairs is part of this plan.** This is a sensitivity analysis, not the V2 τ calibration.

## 4. Label-consistency check (AI-label noise)

- **Scope:** within each **L1 input group with ≥ 2 member records** (identical normalised headline + body), check
  whether the members' **S, F and D labels differ**. Identical text should get identical labels.
- **Report per label:**
  - the number of multi-member input groups;
  - the number and share with any disagreement;
  - the distribution of within-group label ranges;
  - the same at L2 (identical body, possibly different headline). This is reported separately: headline
    differences can legitimately change S.
- **Descriptive only.** It quantifies AI-label noise, and it never changes any label.

## 5. Pre-specified reading of results

- **"Measure-dependent distortion"** is claimed **only if both** hold:
  - (a) the 95% CI of **L0 − L2 excludes 0 for S**; **and**
  - (b) the 95% CI of **L0 − L2 includes 0 for every R1 attribution feature** (all five features listed in §0).
- **Both must hold at two clustering levels:** exact hashing (L2) **and** Jaccard 0.6 (L2(0.6)).
- **Definition of "the attribution features"** [stated before computation]: **all five R1 features**, so that none is
  selected after seeing results. The two lead features of the claims sheet (attribution verbs, attributed-sentence
  share) are a subset. Narrowing (b) to them would need an amendment **before** the run.
- **Otherwise,** Paper A reports the contrast **descriptively**: estimates, CIs and draw ranges for all 13 measures,
  **without** the distortion claim.
- **Reporting rules:**
  - every RS feature is reported, none selected;
  - thresholds 0.5 and 0.7 are reported as sensitivity, whatever they show;
  - L1 − L2 is reported for all measures;
  - direction words are used only where a CI supports them (claims-sheet rule);
  - S, F and D are always labelled AI-assisted.
- **Multiplicity:** the claim rests on one pre-specified conjunction, not on a search over measures. The other CIs are
  descriptive, and no significance narrative is attached to them.

## 6. Open items resolved from the code (read-only)

- **D2: resolved.**
  - `build_report_assets.py` defines `FEATS` from `DIMS` (lines 257–263): 5 + 1 + 1 + 3 = **10 features**.
  - `holm()` (line 77) adjusts over m = the number of p-values passed. At line 326 that is the 10 features of one
    unit set.
  - **Holm is over 10. The column name `p_holm_11` is a misnomer.** The same name is reused at lines 355 and 366.
  - Papers should say "Holm across 10 features".
- **C8 / D3: resolved.**
  - `reports/figure_recreation/scripts/update_report_figures.py` (SHA-256
    `978ea684c9741328b2df339fd5e5553d811651160e8ec4cf97bcf41e623b3ad6`), line 23, maps the asset
    `figures/fig16_v2_interim_syndication_signal.png` to `figures/figure_08_v2_repeated_headline_share.png`.
  - The recreated Figure 8 is drawn by `reports/figure_recreation/scripts/make_figures.py` (SHA-256
    `23ec903744d3fe2248a66428c0268a4c4b6c25c71539f9e392d8a38c233bf4f0`), lines 311 and 361–372, from
    `T23_v2_interim_discovery_by_event.csv` column `repeated_title_share`.
  - The original fig16 (`build_report_assets.py` lines 491 and 520–525) uses the same column.
  - **They show the same data**, renamed and renumbered; report "Figure 16" is a different figure (RS effects).

## 7. Outputs, code and seeds

- **Code:** one new script, `scripts/paper_a/paper_a_dedup_contrast_20261127.py`.
  - **Not written yet; it will be written and reviewed in a later command.**
  - It reads inputs only, aborts if any input hash or expected count (§0) differs, and uses no network access and no
    new dependencies (numpy, pandas and scipy from `.venv`).
- **Outputs:** a new folder only, `reports/paper_a/week2_20261127/results/`, created with `exist_ok=False`.
  - **Planned files:**
    - per-level η²_H with draw medians and ranges;
    - bootstrap CIs and differences;
    - the near-duplicate cluster counts per threshold;
    - the label-consistency table;
    - `RUN_METADATA.json` (input hashes, seeds, package versions, counts, runtime, valid-resample counts).
- **Seeds (fixed and recorded):** one master seed, **20261127**. Independent streams come from
  `numpy.random.SeedSequence(20261127).spawn(n)`, one per clustering level and task (draws; bootstrap) in a fixed,
  documented order. The spawn order is written to `RUN_METADATA.json`.
- **V1 data** are read-only. Nothing is written outside the new results folder.

## 8. Recorded deviations and assumptions (before computation)

| # | Item | Handling |
|---|---|---|
| P-1 | S_head and S_body are not in V1 | `final_S` is used as S (§0) |
| P-2 | Threshold source "arXiv 2611.09203" | **[UNVERIFIED]** (no network). Thresholds are used as given |
| P-3 | "The attribution features" in the decision rule | defined as all 5 R1 features (§5); narrowing needs a pre-run amendment |
| P-4 | Bootstrap and draws are combined by one fresh draw per resample (§2) rather than nesting 1,000 draws in each of the 2,000 resamples | stated in advance; the draw-variability range (§1) is reported separately |
| P-5 | The text source (`text`, url-matched) differs from `full_article_text` for 1 record (claims sheet B2) | `text` is used, as in the Phase 3 dedup analysis; the 1-record difference is noted in outputs |
| P-6 | D has 701 valid records at L0 | D is computed on its available values; the n is reported |

**STOP:** this plan is written and hashed only. Nothing has been run.
