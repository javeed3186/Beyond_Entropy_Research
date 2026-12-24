# Beyond Entropy — Executive and presentation summary (24 November 2026)

Companion to `BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24` (.md / .docx / .pdf). Every number comes from
project artefacts; see the report's Appendix C and `ASSET_MANIFEST.json`.

## Research question
Can presentation-related signals help identify confidently incorrect model predictions that entropy-based uncertainty
methods fail to detect?

## Slide 1 — Why this matters
- Entropy-based selection, as in test-time adaptation, trusts confident predictions.
- Under distribution shift, models can be **confidently wrong**, and entropy cannot see it.
- Hypothesis: observable presentation (sensationalism, headline–body misalignment, framing, attribution and evidence)
  marks texts where veracity models fail confidently.

## Slide 2 — What V1 (pilot) found
- **Corpus:** 759 articles; 733 eligible; 9 events; 419 outlets; frozen (SHA-256 `3f9c81f0…`).
- **Measurement is the bottleneck.** Calibration round 1 gave α = 0.25 (S_head), 0.28 (S_body) and 0.10 (D). Only F1
  passed the minimum (0.84).
- **Syndication** inflated the sensationalism event effect fivefold: η²_H 0.232 → 0.043. Framing is robust (0.154 →
  0.174).
- **ABS proxies:**
  - macro-F1 0.33 / 0.43 / 0.26 against baselines of 0.14 / 0.12 / 0.18;
  - they fail on held-out events and learn event identity;
  - ρ ≤ 0.09 with human clickbait ratings.

## Slide 3 — New analysis in this report (RS structure, exploratory)
- **Attribution** is a coherent dimension (α = 0.80), independent of length, and strongly event-dependent (η²_H ≈
  0.27, robust to deduplication).
- **Explanatory structure** (connectives) is not coherent (α = 0.15). An all-feature composite is not supported (α =
  0.60).
- **Implication:** RS stays a profile of separate dimensions, and event and length are required covariates.

## Slide 4 — V2: data foundation built
- **GDELT dropped:** 15/27 audit queries rate-limited; 1/15 recovered.
- **Media Cloud adopted:** pagination works and pages repeat exactly; two collections are queried together.
- **Text:** publisher retrieval plus a restricted Wayback fallback gave **17/20 full text** in the feasibility sample.
  Paywall and robots restrictions are respected.
- **Interim collection:** 9/10 events discovered; **3,700 unique articles** from **336 outlets** (V1 had 759 capped
  records).
- **Integrity:** append-only tables, SHA-256 manifests at every checkpoint, and **50/50** data-layer tests passing.

## Slide 5 — Measurement design for one annotator
- **Codebook:** v0.6 → v0.7 frozen, with decision trees, a central-claim step and mandatory evidence spans.
- **Screening:** a screening tool is built (8/8 tests). Screening runs in random order within event-day strata, with
  outlet, URL and pre-screen hidden.
- **Stability rule:** simulation showed that 20 repeat items cannot test the 0.80 gate, so it is revised to **at
  least 80 (preferably 120) embedded repeats**.

## Slide 6 — Hypotheses and status
| Test | Status |
|---|---|
| E1 (P1–P4): human S/D add out-of-sample value beyond entropy for confident errors | not yet executable: needs the benchmark licence audit, classifier and annotated sample |
| E2 (P5): risk-informed selection improves adaptation at matched retention | conditional on E1 and on validated proxies |
| V1 exploratory experiments X1–X8 | completed |

## Slide 7 — Next steps
1. Finish E002 discovery, then retrieval, QC and the archive fallback (after the Internet Archive terms check).
2. Relevance screening; dedup thresholds; syndication review; **frame freeze**.
3. Codebook v0.7; single-annotator pilot; repeat annotation.
4. Benchmark licence audit; classifier; E1 sample; E1 annotation; E1 tests; then E2 if eligible.
