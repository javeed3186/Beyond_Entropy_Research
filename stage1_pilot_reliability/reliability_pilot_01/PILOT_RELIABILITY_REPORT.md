# Stage 1 Pilot Reliability Report — A1 / A2

**Status:** pilot reliability estimate on draft-0.4 (codebook **not approved**; decision points open). Two annotators, 40 items. Thresholds were **not** fixed before the round, so no construct is declared passed or failed; values are shown against reference levels 0.800 / 0.667 (Krippendorff 2019; verify wording before citing); thresholds not pre-fixed.

## Provenance status (added 2026-11-21)

**PROVENANCE — RESEARCHER-REPORTED HUMAN ANNOTATION; METADATA DISCREPANCY UNRESOLVED**

Following researcher-reported telephone clarification on 21 November 2026, both annotators stated that they
personally read the articles and completed the annotations in Excel independently, without discussing
scoring decisions with one another. Annotation durations were reported as mostly actual time (~90%), with
minor adjustments to some entries. These statements are researcher-reported and were not independently
verified.

Both returned files contain Openpyxl 3.1.5 writer metadata and Unix-type creation metadata. This is
inconsistent with the reported use of Microsoft Excel. Metadata alone does not establish who entered the
scores, whether AI was used, or the complete editing workflow. The discrepancy remains unexplained. There is
no conclusive evidence in the available metadata alone that AI generated the scores.

Timing discrepancy (unresolved): The reported annotation durations were 206 minutes for A1 and 196 minutes for A2. The recorded packet-generation-to-last-save intervals were approximately 87 and 125 minutes, respectively. These timestamps do not establish the total time spent reading and annotating, but the discrepancy remains undocumented.

The α results below are retained as a **preliminary pilot analysis**. They rest on annotation whose human
origin and independence are supported only by researcher-reported verbal statements; this caveat applies
to every figure in this report. Details: `../returned/INTAKE_LOG_A1_sumanth.md` and
`../returned/INTAKE_LOG_A2_vasanth.md` (provenance clarification sections).

The report text below was generated on 2026-11-21 before this section was added and is otherwise
unchanged. Its line "Annotation process as reported in the two intake logs" refers to the logs including
their appended clarification sections.

## Inputs

| Input | SHA-256 |
|---|---|
| `stage1_pilot_reliability/returned/A1_sumanth_2026-11-21.xlsx` | `5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef` |
| `stage1_pilot_reliability/returned/A2_vasanth_2026-11-21.xlsx` | `0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96` |
| `scripts/phase2_v1_runC_krippendorff_alpha.py` (tool) | `e7816ba3ad736e7d0778eb08e33ab38ad774e3e1583050db6caf5445a953fb17` |
| `stage1_pilot_reliability/reliability_pilot_01/pilot_annotations_long.csv` (generated long data) | `40c386222158f4213d72de3238ce2b6985543c2af6f4a08289b7b0d7110d3e0c` |

Units are packet items (one exact-content cluster each; no two items share a Run A unit). Key read only for `stratum` and `event_id`; AI-assisted scores not read. Metric: ordinal α. Bootstrap: 10000 resamples over units, seed 20261121.

Alpha tool self-test (run before analysis):

```
Self-test 1: Krippendorff's published 4-coder example
  nominal  coincidence=0.743421 pairwise=0.743421 published=0.743 MATCH cross-check OK
  ordinal  coincidence=0.815388 pairwise=0.815388 published=0.815 MATCH cross-check OK
  interval coincidence=0.849107 pairwise=0.849107 published=0.849 MATCH cross-check OK
  ratio    coincidence=0.797403 pairwise=0.797403 published=0.797 MATCH cross-check OK
Self-test 2: perfect agreement -> alpha = 1.000000 OK
Self-test 3: no variation -> alpha undefined (nan): OK
Self-test 4: bootstrap deterministic with fixed seed: OK (example CI 0.461–1.000, 2000 valid resamples)
SELF-TEST PASSED
```

Tool command-line output on the pooled 40 items (cross-check of the in-script values):

```
construct=S_head metric=ordinal units=40 alpha=1.0000 (cross-check 1.0000) 95% bootstrap CI 1.0000–1.0000 (10000 resamples, seed 20261121)
construct=S_body metric=ordinal units=40 alpha=0.8830 (cross-check 0.8830) 95% bootstrap CI 0.7543–0.9653 (10000 resamples, seed 20261121)
construct=D metric=ordinal units=40 alpha=0.9190 (cross-check 0.9190) 95% bootstrap CI 0.6914–1.0000 (9998 resamples, seed 20261121)
```

## Random sample (primary, n=30)

| Construct | Pairable units | α (ordinal) | Cross-check | 95% CI | Exact agreement | Within ±1 |
|---|---:|---:|---:|---|---:|---:|
| S_head | 30 | 1.000 | 1.000 | 1.000 – 1.000 (10000 valid) | 100.0% | 100.0% |
| S_body | 30 | 0.845 | 0.845 | 0.656 – 0.964 (10000 valid) | 83.3% | 100.0% |
| D | 30 | 1.000 | 1.000 | 1.000 – 1.000 (9963 valid) | 100.0% | 100.0% |

## Enriched items (enrich_S + enrich_D, n=10)

| Construct | Pairable units | α (ordinal) | Cross-check | 95% CI | Exact agreement | Within ±1 |
|---|---:|---:|---:|---|---:|---:|
| S_head | 10 | 1.000 | 1.000 | 1.000 – 1.000 (9998 valid) | 100.0% | 100.0% |
| S_body | 10 | 0.921 | 0.921 | 0.562 – 1.000 (9998 valid) | 90.0% | 100.0% |
| D | 10 | 0.747 | 0.747 | -0.056 – 1.000 (9703 valid) | 90.0% | 100.0% |

## Pooled, all 40 items (random + enriched; not a representative estimate)

| Construct | Pairable units | α (ordinal) | Cross-check | 95% CI | Exact agreement | Within ±1 |
|---|---:|---:|---:|---|---:|---:|
| S_head | 40 | 1.000 | 1.000 | 1.000 – 1.000 (10000 valid) | 100.0% | 100.0% |
| S_body | 40 | 0.883 | 0.883 | 0.754 – 0.965 (10000 valid) | 85.0% | 100.0% |
| D | 40 | 0.919 | 0.919 | 0.691 – 1.000 (9998 valid) | 97.5% | 100.0% |

## Category detail (random sample, primary)

### S_head

Confusion matrix (rows A1, columns A2):

| A1 \ A2 | 0 | 1 | 2 |
|---|---:|---:|---:|
| 0 | 16 | 0 | 0 |
| 1 | 0 | 12 | 0 |
| 2 | 0 | 0 | 2 |

| Category | A1 count | A2 count | Prevalence (both) | Specific agreement |
|---|---:|---:|---:|---:|
| 0 | 16 | 16 | 53.3% | 100.0% |
| 1 | 12 | 12 | 40.0% | 100.0% |
| 2 | 2 | 2 | 6.7% | 100.0% |

### S_body

Confusion matrix (rows A1, columns A2):

| A1 \ A2 | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 11 | 1 | 0 | 0 | 0 |
| 1 | 2 | 10 | 0 | 0 | 0 |
| 2 | 0 | 2 | 3 | 0 | 0 |
| 3 | 0 | 0 | 0 | 1 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 |

| Category | A1 count | A2 count | Prevalence (both) | Specific agreement |
|---|---:|---:|---:|---:|
| 0 | 12 | 13 | 41.7% | 88.0% |
| 1 | 12 | 13 | 41.7% | 80.0% |
| 2 | 5 | 3 | 13.3% | 75.0% |
| 3 | 1 | 1 | 3.3% | 100.0% |
| 4 | 0 | 0 | 0.0% | — |

### D

Confusion matrix (rows A1, columns A2):

| A1 \ A2 | 0 | 1 | 2 |
|---|---:|---:|---:|
| 0 | 25 | 0 | 0 |
| 1 | 0 | 5 | 0 |
| 2 | 0 | 0 | 0 |

| Category | A1 count | A2 count | Prevalence (both) | Specific agreement |
|---|---:|---:|---:|---:|
| 0 | 25 | 25 | 83.3% | 100.0% |
| 1 | 5 | 5 | 16.7% | 100.0% |
| 2 | 0 | 0 | 0.0% | — |

## Per-event α (random sample)

Rule fixed in the script before results: α reported only with ≥ 5 pairable units; otherwise "not assessable" (not a pass).

| Event | Items | S_head | S_body | D |
|---|---:|---:|---:|---:|
| E001 | 3 | not assessable | not assessable | not assessable |
| E002 | 8 | 1.000 | 0.826 | 1.000 |
| E003 | 1 | not assessable | not assessable | not assessable |
| E005 | 1 | not assessable | not assessable | not assessable |
| E006 | 3 | not assessable | not assessable | not assessable |
| E007 | 1 | not assessable | not assessable | not assessable |
| E008 | 7 | 1.000 | 0.797 | 1.000 |
| E009 | 5 | 1.000 | 0.733 | 1.000 |
| E010 | 1 | not assessable | not assessable | not assessable |

## Scorability (scored vs blank)

Neither annotator left any S_head, S_body or D blank, so scorability α is undefined (no variation) and not assessable in this round.

## Interpretation limits

- 2 annotators and 30 random items: wide confidence intervals; this is a pilot, not the reliability round (RELIABILITY_STUDY_DESIGN.md requires calibration, a sample-size calculation and pre-fixed thresholds).
- Codebook draft-0.4 is proposed, not approved; scores use the proposed scales (S_head 0–2, S_body 0–4, D 0–2).
- Where one category dominates (e.g. D = 0), α should be read with the category table, per design §8.
- Annotation process as reported in the two intake logs; `minutes` is not used.
- No comparison with AI-assisted scores was made.
