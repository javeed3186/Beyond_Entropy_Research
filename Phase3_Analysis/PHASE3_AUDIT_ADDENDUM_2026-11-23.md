# Phase 3 — Audit Addendum (2026-11-23)

This addendum adds to `PHASE3_FINAL_ANALYSIS_REPORT.md` (2026-11-01). It does not replace that report, and no Phase 3
table, chart or script was changed.

Evidence:
- `reports/final_evidence/phase3_audit_20261123/`, produced by
  `scripts/phase3_verification_and_robustness_20261123.py` (rerun byte-identical);
- `reports/final_evidence/task3_phase3_dedup_sensitivity/` (2026-11-22).

All scores are AI-assisted, researcher-approved labels. Every analysis is exploratory.

## 1. Verification (V)
Every table the report relies on was recomputed independently from the frozen dataset (`3f9c81f0…`):
- descriptives;
- frequencies;
- event sizes;
- Kruskal–Wallis tests;
- the 45 Mann–Whitney tests with Holm adjustment;
- domain coverage.

Each number quoted in the report was also checked, for example:
- 641 / 732 records with D = 0;
- the 21 domains and 208 articles that meet n ≥ 5;
- E002's 37 domains, an effective number of domains of 15.47, and a largest domain share of 13.2 %;
- the eligible-only means.

**95 / 95 checks match** (`V_verification_checks.csv`).

Test selection and implementation are correct for ordinal 0–4 scores with many ties:
- `scipy.stats.kruskal` applies the tie correction.
- `mannwhitneyu` is two-sided and asymptotic, with tie and continuity correction.
- Holm is applied correctly: once across the 3 omnibus tests, and once across the 45 pairwise tests.
- The rank-biserial r = 2U/(n_a·n_b) − 1 has the documented direction (negative means the first event tends to have
  lower scores).

## 2. Correction: effect-size label (R1)
The column `epsilon_squared` (report §5) is computed as (H − k + 1)/(n − k). That formula is **η²_H** (Tomczak &
Tomczak, 2014), not ε²_H = H/(n − 1).

| | η²_H (the existing values) | ε²_H |
|---|---|---|
| S | 0.232 | 0.237 |
| F | 0.154 | 0.160 |
| D | 0.045 | 0.052 |

The ordering and every test are unchanged. Wherever the report writes "epsilon-squared", read **η²_H**. The existing
tables are left as they are.

## 3. Statistical weaknesses confirmed
1. **Non-independent units.**
   - Syndicated copies: the 702 records in the six events form 486 (event, content-cluster) units. E001 has 169
     records but only 50 content clusters.
   - Shared outlets: articles come from the same domains.
   - Consequence: the p-values (as small as 10⁻³⁴) assume independent articles. They overstate the evidence and
     should not be read at face value.
2. **The S event effect is not robust to deduplication** (2026-11-22):
   - η²_H drops from 0.232 to 0.044 with one record per cluster, and to 0.043 with cluster means.
   - Significant S pairs drop from 9 to 2.
   - F stays at 0.154–0.176, with 8 significant pairs.
   - D drops from 0.045 to 0.023–0.027, with 0 significant pairs.

   **The report's conclusion that "the strongest omnibus differentiation is observed for S" holds only for the
   non-deduplicated analysis.** After deduplication, F shows the strongest event differentiation.
3. The analysis cannot separate events from source composition, because domain overlap across events is sparse (report
   §8–9). This was already stated.

## 4. Robustness checks added (R2, R3)

### Uncertainty (R2)
Event-stratified cluster bootstrap: 2,000 resamples, seed 20261122. 95 % percentile CIs, not adjusted for
multiplicity.

| | η²_H | CI, content-cluster resampling | CI, domain resampling |
|---|---|---|---|
| S | 0.232 | [0.046, 0.459] | [0.176, 0.307] |
| F | 0.154 | [0.102, 0.262] | [0.109, 0.221] |
| D | 0.045 | [0.019, 0.094] | [0.020, 0.081] |

- **S:** the content-cluster CI is very wide, which agrees with the deduplication result. The S effect rests heavily on
  a few large syndication clusters.
- **F and D:** their CIs exclude values near 0 under both cluster definitions.

### Pairwise r (`R2_pairwise_rank_biserial_CIs.csv`)
- **Content-cluster resampling:** the CI excludes 0 for 7 of the 9 Holm-significant S pairs, 6 of 8 F pairs and 4 of 4
  D pairs.
  - S pairs whose CI includes 0: E001–E009 and E002–E006.
  - F pairs whose CI includes 0: E001–E008 and E006–E009.
- **Domain resampling:** the CI excludes 0 for every Holm-significant pair.
- **Not significant after Holm, but CI excludes 0:** 7 pairs. These unadjusted CIs are descriptive and do not overturn
  the Holm decisions.

### Influence of single sources (R3: leave-one-domain-out, 394 domains)
| | η²_H range | Largest drop |
|---|---|---|
| S | 0.228–0.247 | −0.004 |
| F | 0.148–0.164 | −0.006 |
| D | 0.039–0.049 | −0.007 |

Every omnibus p-value stays below 10⁻⁵. **No single outlet drives an omnibus result.** The fragility found in R2 comes
from syndication clusters, not from any one domain.

## 5. Claims audit
Phase 3 does **not** claim any of the following, and the wording was checked:
- independent human annotation;
- inter-annotator reliability;
- human confirmation of AI labels;
- causal effects;
- representativeness or outlet rankings.

Corrections needed (applied here only, not in the original files):
1. "epsilon-squared" should read η²_H.
2. S as the "strongest" event effect needs the deduplication qualification.
3. The p-values need the non-independence caveat.

The 13 Nov roadmap dashboard sentence "all three dimensions show significant event differences" needs the same
qualification.

## 6. Not done (and why)
- **No source-adjusted inferential model.** The domain overlap is too sparse (report §8–9; Phase 3 tracker "do not begin
  a new inferential model solely to obtain adjusted significance").
- **No alternative tests or transformations.** These would be specification searching.
- **Excluded-records sensitivity: not possible.** The 26 excluded records carry no S/F/D scores (0 / 26). They were
  excluded as off-event, corrupted or unreadable bodies, or bodies unrelated to the headline.
- **Quality-caveat sensitivity:** already reported (report §10).
