# Phase 3 Statistics — Supervisor Review Package (prepared 2026-11-23)

**Status: Ready for supervisor review — not yet supervisor-approved.**

This package summarises Phase 3 so that it can be reviewed without reading the repository. The underlying documents
are:
- `Phase3_Analysis/PHASE3_FINAL_ANALYSIS_REPORT.md` (2026-11-01; original, unchanged);
- `Phase3_Analysis/PHASE3_AUDIT_ADDENDUM_2026-11-23.md`;
- `reports/final_evidence/task3_phase3_dedup_sensitivity/` and `reports/final_evidence/phase3_audit_20261123/`.

## 1. Research questions (descriptive and exploratory)
1. How are the three scored constructs distributed in the pilot corpus?
   - Sensationalism (S), 0–4
   - Framing intensity (F), 0–4
   - Headline–body misalignment (D), 0–4
2. Do the score distributions differ between news events?
3. How do they vary across media domains, and can the event differences be separated from source composition?

There are no confirmatory hypotheses. The Stage 2 hypotheses (P1–P5) belong to a different dataset.

## 2. Data and sample

**Corpus:** 759 online news records collected through GDELT for a 10-event pilot.
- 9 events have records; E004 has none.
- The dataset is frozen: `Phase2_Final/…759_2026-10-25.csv`, SHA-256 `3f9c81f0…`.

**The labels are AI-assisted.** Every S/F/D score is an AI-assisted decision authorised by the researcher. None is an
independent human annotation, and no inter-annotator reliability exists for these labels. The Phase 2 human
reliability work is still blocked.

**Analysis population:** 733 records (726 eligible + 7 eligible with a quality caveat).
- 26 records were excluded: off-event, corrupted or unrelated bodies. They carry no scores.
- n = 733 for S and F, and 732 for D. No imputation was done.

**Inferential subset:** the six events with ≥ 20 records (E001, E002, E005, E006, E008, E009), 702 records.
E003 (n = 6), E007 (n = 11) and E010 (n = 14) are described only.

**Deduplication:** syndicated copies are grouped into content clusters (identical normalised body text).
- The 702 records form 486 (event, cluster) units.
- E001 has 169 records but only 50 clusters.
- The primary analysis uses records. Deduplicated analyses are sensitivity checks: one random record per cluster
  (B), or cluster means (C).

## 3. Methods and rationale
| Analysis | Method | Why |
|---|---|---|
| Distributions | n, mean, SD, median, IQR, frequencies | ordinal scores |
| Event differences | Kruskal–Wallis per construct; Holm across 3 | rank-based, suits ordinal data with ties; no normality assumption |
| Effect size | η²_H = (H − k + 1)/(n − k) (the original tables call it "epsilon_squared"; see §6) | rank-based variance explained |
| Pairwise | Mann–Whitney U, two-sided; Holm across all 45 pairs; rank-biserial r | follow-up of the omnibus tests; family-wise error control |
| Domains | descriptive only, domains with n ≥ 5 | 407 domains; only 21 have ≥ 5 articles |
| Source composition | concentration (effective number of domains), shared-domain overlap, domain-matched descriptive pairs | to judge whether event and outlet can be separated |

**Assumptions:**
- Independent observations. This is **violated**: there are syndicated copies and shared outlets. It was addressed by
  the sensitivity analyses below, not by a model.
- Similar distribution shapes are needed if the tests are to be read as location shifts. Here the tests are read as
  differences in distribution.

## 4. Results
Distributions:
- **S:** mean 0.98, median 1; 76.5 % of records score 0–1.
- **F:** mean 1.89; the modal score is 2 (44.9 %).
- **D:** 87.6 % of records score 0.

Event comparisons (six events):

| | n | H | η²_H [95 % CI, content-cluster bootstrap] | [95 % CI, domain bootstrap] | Significant pairs / 15 (Holm) |
|---|---|---|---|---|---|
| S | 702 | 166.4 | 0.232 [0.046, 0.459] | [0.176, 0.307] | 9 |
| F | 702 | 112.1 | 0.154 [0.102, 0.262] | [0.109, 0.221] | 8 |
| D | 701 | 36.4 | 0.045 [0.019, 0.094] | [0.020, 0.081] | 4 |

All three omnibus tests have Holm-adjusted p < 10⁻⁶. Because the units are not independent, these p-values overstate
the evidence.

Domains:
- 21 domains meet n ≥ 5. They cover 208 articles (28 % of the scored articles).
- Event-pair domain overlap is sparse: 6 of 15 pairs share any qualifying domain, and 1 pair shares three or more.

## 5. Robustness
| Check | Result |
|---|---|
| Deduplication (B: one record per cluster; C: cluster means; n = 486) | S η²_H 0.232 → **0.044 / 0.043**, significant pairs 9 → 2; F 0.154 → 0.174 / 0.175 (8 pairs; 0.176 corrected to 0.175 on 2026-11-24, rounding); D 0.045 → 0.027 / 0.023 (0 pairs) |
| Cluster-bootstrap CIs | the S CI is very wide when content clusters are resampled; F and D CIs exclude values near 0 under both cluster definitions |
| Leave-one-domain-out (394 domains) | maximum η²_H change ≤ 0.007; every omnibus p-value < 10⁻⁵; no single outlet drives a result |
| Quality-caveat records (7) | means change by ≤ 0.012 |
| Independent recomputation | 95 / 95 reported numbers reproduced; the rerun is byte-identical |

## 6. Corrections found in the 2026-11-23 audit
1. **Effect-size label:** "epsilon-squared" should read η²_H. The values and the conclusions are unchanged.
2. **S claim:** the original conclusion names S as the strongest event effect. That holds only without deduplication.
   With deduplication, F is the strongest, and the S effect is small and fragile.

## 7. Interpretation (proposed)
- **F:** event differences are robust to deduplication and to single outlets.
- **D:** event differences are small.
- **S:** the apparent S differences are largely driven by syndicated duplicates.
- **What none of this shows:**
  - that event differences are independent of the outlet mix;
  - anything causal;
  - anything about the true sensationalism, framing or misalignment of the articles. The labels are AI-assisted and not
    human-validated.

## 8. Limitations
- AI-assisted labels, with no human reliability.
- A pilot corpus: 9 events, GDELT only, with large differences in event size.
- Event and outlet cannot be separated (sparse overlap).
- Units are not independent.
- D is zero-inflated.
- Small events are described only.
- Many tests (48), controlled by Holm within each family.

## 9. Questions requiring supervisor judgement
1. Should the **deduplicated analysis (B or C) be the primary event analysis**, with the record-level analysis as
   sensitivity? This would reverse the current presentation. It is recommended, given the S result.
2. Is the exploratory framing acceptable while the S/F/D labels are AI-assisted? Or must Phase 3 be re-run on human
   labels once Phase 2b produces them?
3. Should the effect-size label be corrected in the original tables (as a new version), or only in this addendum?
4. Is a source-adjusted model out of scope, given the sparse overlap (as currently decided)?
5. Is the 10-event pilot an adequate scope for the thesis or report? Or is Track B (a larger corpus) required?

## 10. Reproduction (repository root)
```
python -I -B scripts/phase3_dedup_sensitivity_20261122.py <new_dir>
python -I -B scripts/phase3_verification_and_robustness_20261123.py <new_dir>
```
Details are in `REPRODUCE.md`.
