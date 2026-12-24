# Phase 3 - Initial Descriptive Analysis

## Input and population
Input: `BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`. The original Phase 2 CSV is read-only.
Original records: 759
Included eligible records: 733
Excluded records: 26
Complete S/F/D triplets: 732

## Eligibility-status reconciliation

A comparison was conducted between the 759-record Phase 2 master-working CSV contained in the verification package dated 2026-10-25 and the final Phase 2 dataset used for Phase 3.

All 759 unique record IDs were present in both datasets, with no master-only or final-only IDs. The master-working file contained 34 columns and the final dataset contained 86 columns. Eighteen columns were shared; among these, `annotation_eligibility_status` was the only column whose values differed across all 759 records.

The observed eligibility-status transitions were:

| Previous master-working status | Final eligible | Final eligible with quality caveat | Final excluded | Total |
|---|---:|---:|---:|---:|
| `eligible_pending_researcher_confirmation` | 441 | 2 | 24 | 467 |
| `quality_review_recommended` | 281 | 5 | 2 | 288 |
| `extraction_review_required` | 4 | 0 | 0 | 4 |
| **Total** | **726** | **7** | **26** | **759** |

This comparison documents the resolution of eligibility classifications while retaining the same 759-record population. The transition counts do not independently establish the rationale for each individual decision.

The verification-package master-working CSV is treated as a comparison snapshot, not as an authoritative original-final-dataset baseline. The final dataset and its separate Phase 2 audit-folder copy have matching SHA256 hashes. Historical byte-for-byte immutability from the original creation of the final dataset has not been established.
## Score-specific sample sizes
S: 733
F: 733
D: 732

## Analysis rules
- Uses final_S, final_F and final_D.
- Includes eligible and eligible_with_quality_caveat records.
- Excludes records marked excluded.
- Missing scores are not imputed; record 707 retains missing D.
- Scores are ordinal values from 0 to 4.
- Event comparisons are descriptive; groups below n=20 are flagged.
- Domain comparisons require at least 5 scored records per domain.
- Domain comparisons are exploratory, not source rankings.
- No inferential tests or causal claims are made in this initial analysis.
- Scores are AI-assisted decisions authorized by the researcher, not independent human annotations or validated gold-standard labels.

## Outputs
- tables/: frequency, descriptive, event, domain, sample-size and missingness tables.
- charts/: score distributions and descriptive event/domain comparisons.
- Beyond_Entropy_Phase3_Analysis_Tables.xlsx: combined Excel tables.

## Limitations
Event differences may reflect event composition. Domain comparisons are limited by small and unequal source sample sizes. Quality-caveat records remain included and should be examined in sensitivity analysis before strong conclusions are drawn.



## Phase 3 script inventory and execution workflow

The six Phase 3 analysis scripts are stored in the project root:
`D:\Beyond_Entropy_Research\`. Their outputs are written to the
`Phase3_Analysis` directory.

| Script | Responsibility |
|---|---|
| `phase3_initial_analysis.py` | Calculates descriptive statistics, score frequencies, missingness audits, event summaries and domain summaries. Generates distribution, event and domain charts and the combined Excel workbook. |
| `phase3_event_inferential_analysis.py` | Performs six-event Kruskal-Wallis tests and pairwise Mann-Whitney comparisons, including Holm correction across the 45 pairwise tests. |
| `phase3_shared_source_sensitivity.py` | Examines event comparisons using shared media domains and minimum article support requirements. |
| `phase3_domain_pair_support.py` | Summarises domain-event support and identifies the available domain overlap for event-pair comparisons. |
| `phase3_corrected_domain_matching.py` | Performs construct-specific domain matching and produces corrected matched-domain event-pair summaries. |
| `phase3_improve_figures.py` | Generates domain charts with sample-size labels, the supplementary zoomed D-by-event chart, and a requirements file and output inventory. |

### Workflow stages

1. Run the initial descriptive analysis to establish the analysis population, score distributions and descriptive summaries.
2. Run the event inferential analysis for the six events meeting the operational minimum sample-size threshold.
3. Run the shared-source sensitivity analysis to examine the limitations caused by differences in source composition.
4. Run the domain-pair support analysis to quantify available domain overlap.
5. Run the corrected domain-matching analysis separately for S, F and D.
6. Run the figure-improvement script to generate the supplementary readability figures.

The documentation-generation script, `create_phase3_documentation.py`,
is a separate project-root utility. It is not one of the six statistical
analysis scripts.

The inventory records each script's documented responsibility. It does
not by itself establish that every script can be rerun successfully from
a clean environment. Reproducibility still requires verification of
inputs, dependencies, execution order and generated outputs.
