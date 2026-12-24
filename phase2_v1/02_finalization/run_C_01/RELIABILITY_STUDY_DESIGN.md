# Independent Reliability Study — Design (PROPOSED — NOT EXECUTED)

**Independent inter-annotator reliability is NOT YET ESTABLISHED.** No α value exists for any Phase 2
construct. This document specifies how it will be estimated. Nothing here has been run on study data.

## 1. Question

Can independent, blind, trained human annotators apply codebook `draft-0.4` (frozen version) to Phase 2
canonical units with acceptable reliability, separately for S (S_head, S_body), D and, if retained, F?

## 2. Annotators

- **Minimum:** 2 external annotators. **Preferred:** 3, which stabilizes estimates for rare categories and
  allows majority adjudication.
- All must meet the qualification criteria in `CALIBRATION_PROTOCOL.md` §10.
- The researcher is **not** a reliability annotator for pilot records (non-blind to all 759; Run B A15).
- **Design:** fully crossed. Every annotator scores every reliability unit, which keeps α estimation simple
  and the missing-data pattern limited to genuine blanks.

## 3. Sampling procedure

1. **Frame:** Run A `sampling/sampling_frame_PROVISIONAL.csv`, units with `sampling_eligibility = ELIGIBLE`
   **after** the Run A human review is complete. Units still pending review are not sampled.
2. **Strata:** event. Sampling probability is proportional to eligible units per event; the probabilities
   are recorded.
3. **Random component:** fixed seed, recorded before sampling; hash-based ranking as in Run A.
4. **Rare-category enrichment (optional, separate):** v0 AI labels contain very few high S or D values
   (eligible units with AI S ≥ 3: 7; AI D ≥ 2: 32). If enrichment is wanted, candidates are found by a
   **human screening pass** by someone who is not a reliability annotator. They must not be chosen by AI
   labels alone. Enriched items are analysed separately and never pooled silently with the random sample.
5. **Disjointness:** the training, calibration, reliability and final-validation sets are mutually disjoint
   (checked by script). Anchor examples come only from training and calibration.

## 4. Sample-size rationale (procedure, not a number)

A fixed number is deliberately **not** given, because the required size depends on quantities that are
not yet known:

1. **α_min** for each construct, set before the round (§6);
2. the desired **precision**: the maximum acceptable 95% CI half-width;
3. the **category prevalences** under human coding, which are unknown (the v0 distributions are
   AI-assisted and cannot be trusted as estimates);
4. the number of annotators.

**Procedure**
1. After the final calibration round, estimate category prevalences and α with its bootstrap CI from the
   calibration data.
2. Project the reliability-sample size needed for the target CI half-width, using the approximation that
   CI width shrinks with √n. Confirm by bootstrap-resampling the calibration data at the projected size.
3. If a category needed for Stage 2 has expected support too small to estimate (e.g. fewer than about 10
   independent units at the projected size), collapse categories by a pre-written rule or add an
   enrichment sample. **Do not** simply enlarge a random sample of a near-empty category.
4. Record the calculation and the resulting size, with a date, **before** reliability data are collected.

Run A's exploratory allocation uses a **placeholder** of 150 reliability units. It is not this calculation.

## 5. Data format

Long format, one row per unit × annotator × construct: `templates/ANNOTATION_DATA_TEMPLATE.csv`.

| Column | Content |
|---|---|
| `canonical_unit_id` | Run A unit ID |
| `representative_record_id` | Record shown to the annotator |
| `annotator_id` | Pseudonymous ID |
| `annotation_round` | `TRAINING`, `CALIBRATION_1…3`, `RELIABILITY`, `VALIDATION` |
| `construct` | `S_head`, `S_body` (or `S`), `D`, `F1`…`F5` |
| `value` | Integer score, or blank |
| `insufficient_evidence_code` | Code from codebook §6 when blank |
| `rationale`, `evidence_span` | As codebook §8 |
| `codebook_version` | e.g. `draft-0.4` |
| `annotation_date` | YYYY-MM-DD |
| `annotation_provenance` | `INDEPENDENT_HUMAN_BLIND` for reliability data; anything else is refused by the α script |
| `ai_tools_used` | `NONE` |
| `notes` | Free text |

## 6. Statistical plan

| Construct | Metric |
|---|---|
| S_head, S_body (or S) | Ordinal α |
| D (3 or 5 levels) | Ordinal α |
| F Option A items F1–F4 | Nominal α per item |
| F5 one-sidedness | Ordinal α |
| Scorability (scored vs blank), per construct | Nominal α |

- **Tool:** `scripts/phase2_v1_runC_krippendorff_alpha.py`. It reproduces Krippendorff's published example
  (nominal 0.743, ordinal 0.815, interval 0.849, ratio 0.797) and agrees with an independent pairwise
  formulation. The published reference values should be checked against the original source before citation.
- **Missing data:** blanks are missing values; α handles unequal numbers of values per unit. Units with
  fewer than 2 values are not pairable and are reported.
- **Uncertainty:** 95% percentile bootstrap CI, resampling canonical units (10,000 resamples, seed recorded).
- **Also reported:** per-category agreement, pairwise confusion matrices, category prevalence, number of
  pairable units, and α per event stratum where it can be estimated (strata with too few units are reported
  as "not assessable", not as passing).
- **Never** computed on adjudicated scores, AI-assisted labels, or any data not marked
  `INDEPENDENT_HUMAN_BLIND`.

## 7. Decision thresholds (to be fixed before the round)

Conventional reference levels for α are **0.800** (reliable) and **0.667** (tentative conclusions only),
following Krippendorff, *Content Analysis* (4th ed., 2019). Verify the wording against the book before
citing. The study must choose α_min per construct, justified by use: a construct entering a hypothesis
test needs the higher level. **Decision rule:** a construct passes if the **lower bound** of its 95% CI is
at or above α_min.

## 8. Interpretation guidelines

- A construct that passes is reliable **for this codebook version, this annotator pool and this corpus
  type**. It does not show validity or transfer to other text genres.
- A construct that fails is revised or dropped. Thresholds are not lowered afterwards.
- A high α driven by one dominant category (e.g. most D = 0) is reported with per-category agreement. α
  alone can hide agreement only on the dominant value.
- Reliability on the pilot corpus does not establish reliability on a Stage 2 benchmark. A transfer check
  repeats the reliability gate there.

## 9. Ethics and logistics (outside the repository)

Recruitment, payment, consent, data protection for annotator IDs, and supervisor approval of the design
are required before any annotation and are not addressed by these files.
