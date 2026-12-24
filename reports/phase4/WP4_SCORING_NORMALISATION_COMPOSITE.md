# WP4 — Scoring, Normalisation and Composite (Phase 4 v1)

## Component scales (no normalisation applied)
| Component | Native scale | Direction | Transformation | Missingness | Uncertainty reported |
|---|---|---|---|---|---|
| C1 S | ordinal 0–4 (predicted class) | higher = more sensational | none | refuse empty input; no imputation | cluster-bootstrap 95 % CI of macro-F1 and QWK |
| C2 F | ordinal 0–4 | higher = stronger framing | none | same | same |
| C3 classifier | ordinal 0–4 | higher = more misaligned | none | same | same |
| C3 proxy | cosine 0–1 (clipped for rounding) | lower = less similar | misalignment proxy = 1 − cosine | same | cluster-bootstrap CI of AUC vs D |
| C4 | counts and per-1,000-word rates; device count 0–6 | higher = more devices | none | same | descriptive only |

Normalisation is **not required** because no composite is formed. Rescaling (min–max, z-scores, percentiles) would
only be needed to combine scales; applying it here would add false comparability.

## Composite: not built
Evidence against a defensible composite (`run_20261122b/component_spearman_correlations.csv`, Spearman, input groups):

| | S | F | D | cos_headline_lead | device count |
|---|---|---|---|---|---|
| S | 1 | 0.54 | 0.35 | −0.00 | 0.01 |
| F | | 1 | 0.29 | −0.02 | −0.04 |
| D | | | 1 | −0.00 | 0.06 |

- S and F (AI-assisted labels) overlap substantially (ρ = 0.54): summing them would double-count.
- The label-free components (C3 proxy, C4) are unrelated to everything else (|ρ| ≤ 0.06).
- No theory for combination exists in the project documents (Recovery Research Design §I), and no defensible
  regression target exists for learned weights (the 13 Nov roadmap's own safeguard).
- Researcher decision 2026-11-22: **components only**. `composite()` raises an error by design.

Weight sensitivity analysis: not applicable (no weights). Status of any future composite:
**BLOCKED — REQUIRES RESEARCHER DECISION** (and a theory plus a human-labelled target).
