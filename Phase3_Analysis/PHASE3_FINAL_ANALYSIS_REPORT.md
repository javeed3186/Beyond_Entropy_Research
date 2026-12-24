# Beyond Entropy Research
## Phase 3 - Statistical Analysis and Visualization Report

**Report generated:** 2026-11-01
**Input dataset:** `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`
**Analysis directory:** `Phase3_Analysis`

---

## 1. Purpose

Phase 3 examines the distributions of three article-level
constructs and explores variation across selected event groups
and media domains.

The constructs are:

- **Sensationalism (S)**
- **Framing Intensity (F)**
- **Headline-Body Misalignment (D)**

The analysis is descriptive and exploratory. It does not establish
causal relationships or prove that observed differences are
independent of media-source composition.

## 2. Analysis population and eligibility

The original Phase 2 dataset contains 759 records. The analysis
retains records marked `eligible` or
`eligible_with_quality_caveat` and excludes records marked
`excluded`.

The included analysis population is 733 records:

- 726 eligible records.
- 7 eligible-with-quality-caveat records.
- 26 excluded records.

No missing construct scores were imputed. The construct-specific
sample sizes are S = 733, F = 733 and D = 732. There are 732
complete S/F/D triplets. One included record has S and F scores
but a missing D score.

Quality-caveat records are retained in the main eligible
population and should be distinguished in sensitivity reporting.
The underlying researcher-approval field identifies AI-assisted
decisions authorized by the researcher; it must not be described
as independent human annotation or gold-standard validation.


### Codebook status and annotation provenance

The Phase 2 annotation codebook available for reference is
`PHASE2_ANNOTATION_CODEBOOK_DRAFT.md`, version `draft-0.2`,
with status DRAFT / REQUIRES RESEARCHER REVIEW. It describes
proposed pilot scoring definitions and anchors for Sensationalism,
Framing Intensity and Headline–Body Misalignment. It explicitly
states that these are not validated measurements.

The final Phase 2 dataset does not contain a `codebook_version`
column. Consequently, the specific codebook version governing
each final scoring decision cannot be established from the
final dataset metadata.

All 759 records carry the same
`final_decision_provenance` designation:
AI-assisted decisions authorized by the researcher in chat
on 2026-10-25. The historical `human_final_S`,
`human_final_F` and `human_final_D` columns contain no
non-missing values. The final scores must therefore not be
described as independent human annotations.

The final dataset also does not contain `reason_score`
or `confidence` columns. These variables are not included
in the Phase 3 analysis.

No independent human annotation, inter-annotator reliability
assessment, or gold-standard validation is established by
the files examined. The findings should be interpreted as
analyses of researcher-authorized, AI-assisted scoring
decisions using the available dataset.

## 3. Descriptive statistics

| construct                      |   n |   mean |     sd |   median |   q1 |   q3 |   iqr |   minimum |   maximum |
|:-------------------------------|----:|-------:|-------:|---------:|-----:|-----:|------:|----------:|----------:|
| Sensationalism (S)             | 733 | 0.9782 | 0.7481 |        1 |    0 |    1 |     1 |         0 |         4 |
| Framing Intensity (F)          | 733 | 1.8895 | 0.8509 |        2 |    1 |    2 |     1 |         0 |         4 |
| Headline-Body Misalignment (D) | 732 | 0.1817 | 0.5294 |        0 |    0 |    0 |     0 |         0 |         4 |

### Interpretation

S has a mean of approximately 0.978 and a median of 1.
F has a mean of approximately 1.889 and a median of 2.
D has a mean of approximately 0.182 and a median of 0.

The D distribution is strongly concentrated at zero.
Specifically, 641 of 732 scored records (87.57%) have D = 0.
The mean should therefore not be interpreted without reference
to this distribution.

For S, 561 of 733 records (76.54%) have scores of 0 or 1.
For F, score 2 is the modal category, representing 329 of 733
records (44.88%).

These are descriptions of the operationalized scoring constructs.
They do not independently establish article accuracy, journalistic
quality, bias, or audience effects.

## 4. Event-level descriptive analysis

The descriptive event tables include all nine events.
Event sample sizes vary substantially, from 6 to 169 records.

| event_id   |   included_records |   S_n |   F_n |   D_n |
|:-----------|-------------------:|------:|------:|------:|
| E001       |                169 |   169 |   169 |   169 |
| E002       |                144 |   144 |   144 |   144 |
| E003       |                  6 |     6 |     6 |     6 |
| E005       |                 24 |    24 |    24 |    24 |
| E006       |                104 |   104 |   104 |   104 |
| E007       |                 11 |    11 |    11 |    11 |
| E008       |                144 |   144 |   144 |   144 |
| E009       |                117 |   117 |   117 |   116 |
| E010       |                 14 |    14 |    14 |    14 |

Events E003 (n = 6), E007 (n = 11) and E010 (n = 14) have fewer
than 20 included records. They remain in descriptive summaries
but were not included in the six-event inferential comparison.

Among the larger groups, descriptive means vary across events.
These differences are observational and may reflect event
characteristics, source composition, or other unmeasured factors.

## 5. Kruskal-Wallis event comparisons

Kruskal-Wallis tests were conducted separately for S, F and D
across E001, E002, E005, E006, E008 and E009.

The total sample sizes were 702 for S, 702 for F and 701 for D.

| score   |   number_of_events |   total_n |   kruskal_H |   p_value |   epsilon_squared |   holm_adjusted_p | adjusted_significant_0_05   |
|:--------|-------------------:|----------:|------------:|----------:|------------------:|------------------:|:----------------------------|
| final_S |                  6 |       702 |    166.425  | 4.225e-34 |            0.2319 |         1.267e-33 | True                        |
| final_F |                  6 |       702 |    112.082  | 1.487e-22 |            0.1539 |         2.974e-22 | True                        |
| final_D |                  6 |       701 |     36.4126 | 7.854e-07 |            0.0452 |         7.854e-07 | True                        |

All three omnibus tests were statistically significant after
Holm correction across the three construct-level tests.

The epsilon-squared estimates indicate that the strongest
event-group differentiation was observed for S, followed by F,
while D had a smaller estimate.

These are effect-size summaries for the observed group
distributions, not causal event effects.

## 6. Pairwise Mann-Whitney comparisons

Pairwise Mann-Whitney U tests compared the 15 pairs of the six
selected events for each construct. Holm adjustment was applied
jointly across all 45 pairwise tests.

| Construct   |   Significant pairwise comparisons after Holm |   Total comparisons |
|:------------|----------------------------------------------:|--------------------:|
| final_S     |                                             9 |                  15 |
| final_F     |                                             8 |                  15 |
| final_D     |                                             4 |                  15 |

The rank-biserial effect describes the direction and magnitude
of rank separation under the analysis convention. Negative values
indicate that the first event tends to have lower ranks than the
second; positive values indicate the reverse.

Pairwise significance does not establish why event groups differ.
The tests also rely on an independence assumption that may be
questionable when multiple articles originate from the same outlet.

## 7. Media-domain comparisons

The domain comparison analysis required a minimum of five scored
articles per domain for each construct.

| construct                      |   total_scored_articles |   unique_domains_with_scores |   domains_meeting_minimum_n |   articles_in_domains_meeting_minimum_n |   minimum_domain_n |
|:-------------------------------|------------------------:|-----------------------------:|----------------------------:|----------------------------------------:|-------------------:|
| Sensationalism (S)             |                     733 |                          407 |                          21 |                                     208 |                  5 |
| Framing Intensity (F)          |                     733 |                          407 |                          21 |                                     208 |                  5 |
| Headline-Body Misalignment (D) |                     732 |                          406 |                          21 |                                     208 |                  5 |

The 21 domains meeting the minimum threshold account for
208 articles per construct. This is approximately 28.4% of scored
articles. These comparisons are exploratory and should not be
interpreted as representative rankings of media outlets.

## 8. Source-composition audit and sensitivity limitations


### Media-source composition and overlap

The six-event inferential subset contained 702 scored articles.
Source concentration differed substantially across events.

E001 contained 169 articles from 161 domains, with an effective
number of domains of 152.73. E002 contained 144 articles from
37 domains, with an effective number of domains of 15.47.
The largest source share in E002 was 13.2%, compared with
1.8% in E001.

Across the six selected events, 57 domains appeared in at least
two events, contributing 240 articles. Applying the additional
requirement of at least two articles within an event-domain cell
produced 32 qualifying cells and 146 articles. This is the
shared-source sensitivity subset.

The event-pair overlap was sparse. E002-E008 had four qualifying
shared domains; E006-E009 had two; several other pairs had one
or none. This overlap is insufficient for a robust source-adjusted
comparison across all six events.

A separate diagnostic counted all event-domain cells with at
least two articles, including domains appearing in only one event.
That broader rule produced 80 cells and 319 articles. It is a
different descriptive subset and must not be confused with the
146-article shared-source subset.


The event-level tests are therefore unadjusted comparisons of
observed article groups. Source composition may contribute to
the observed differences, and clustering of articles within
domains may affect uncertainty estimates.

The current dataset does not provide enough repeated source
coverage for a robust source-adjusted comparison across all
six events.

## 9. Corrected domain-matched event sensitivity analysis

The corrected matching analysis independently evaluates valid
scores for each construct. A domain is included in an event-pair
comparison only when it has at least two valid article scores
in each of the two events being compared.

### Event-pair support

| construct                  |   event_pairs_with_matched_domains |   event_pairs_with_3plus_domains |   total_event_pairs |
|:---------------------------|-----------------------------------:|---------------------------------:|--------------------:|
| Framing Intensity          |                                  6 |                                1 |                  15 |
| Headline-Body Misalignment |                                  6 |                                1 |                  15 |
| Sensationalism             |                                  6 |                                1 |                  15 |

Across the 15 event pairs per construct, only six have any
matched domains. Only one pair per construct has at least three
matched domains. Nine pairs have no shared qualifying domains.

The strongest overlap is E002-E008, with four matched domains
and 47 valid articles in E002 and 17 in E008 for each construct.

E006-E009 has two matched domains, with five valid articles in
each event for each construct. The remaining supported pairs
have only one matched domain.

### Detailed matched-domain comparisons

| construct                  | event_a   | event_b   |   matched_domains |   event_a_valid_articles |   event_b_valid_articles | median_within_domain_difference   |   domains_event_a_higher |   domains_event_b_higher |   domains_tied |
|:---------------------------|:----------|:----------|------------------:|-------------------------:|-------------------------:|:----------------------------------|-------------------------:|-------------------------:|---------------:|
| Sensationalism             | E001      | E002      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E001      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E001      | E006      |                 1 |                        2 |                        3 | 0.0000                            |                        0 |                        0 |              1 |
| Sensationalism             | E001      | E008      |                 1 |                        3 |                        5 | -1.0000                           |                        0 |                        1 |              0 |
| Sensationalism             | E001      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E002      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E002      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E002      | E008      |                 4 |                       47 |                       17 | 0.0000                            |                        0 |                        1 |              3 |
| Sensationalism             | E002      | E009      |                 1 |                       12 |                        2 | -0.5000                           |                        0 |                        1 |              0 |
| Sensationalism             | E005      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E005      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E005      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E006      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Sensationalism             | E006      | E009      |                 2 |                        5 |                        5 | 1.0000                            |                        2 |                        0 |              0 |
| Sensationalism             | E008      | E009      |                 1 |                        5 |                        2 | -0.5000                           |                        0 |                        1 |              0 |
| Framing Intensity          | E001      | E002      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E001      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E001      | E006      |                 1 |                        2 |                        3 | 0.0000                            |                        0 |                        0 |              1 |
| Framing Intensity          | E001      | E008      |                 1 |                        3 |                        5 | 0.0000                            |                        0 |                        0 |              1 |
| Framing Intensity          | E001      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E002      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E002      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E002      | E008      |                 4 |                       47 |                       17 | -1.0000                           |                        0 |                        3 |              1 |
| Framing Intensity          | E002      | E009      |                 1 |                       12 |                        2 | -0.5000                           |                        0 |                        1 |              0 |
| Framing Intensity          | E005      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E005      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E005      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E006      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Framing Intensity          | E006      | E009      |                 2 |                        5 |                        5 | 0.5000                            |                        1 |                        0 |              1 |
| Framing Intensity          | E008      | E009      |                 1 |                        5 |                        2 | 0.5000                            |                        1 |                        0 |              0 |
| Headline-Body Misalignment | E001      | E002      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E001      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E001      | E006      |                 1 |                        2 |                        3 | 0.0000                            |                        0 |                        0 |              1 |
| Headline-Body Misalignment | E001      | E008      |                 1 |                        3 |                        5 | 0.0000                            |                        0 |                        0 |              1 |
| Headline-Body Misalignment | E001      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E002      | E005      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E002      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E002      | E008      |                 4 |                       47 |                       17 | 0.0000                            |                        0 |                        0 |              4 |
| Headline-Body Misalignment | E002      | E009      |                 1 |                       12 |                        2 | -1.0000                           |                        0 |                        1 |              0 |
| Headline-Body Misalignment | E005      | E006      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E005      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E005      | E009      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E006      | E008      |                 0 |                        0 |                        0 | —                                 |                        0 |                        0 |              0 |
| Headline-Body Misalignment | E006      | E009      |                 2 |                        5 |                        5 | 0.0000                            |                        0 |                        0 |              2 |
| Headline-Body Misalignment | E008      | E009      |                 1 |                        5 |                        2 | -1.0000                           |                        0 |                        1 |              0 |

These comparisons are descriptive sensitivity checks. They do
not constitute a statistical adjustment for source composition,
and no inferential tests are conducted because the number of
matched domains is too small for robust general conclusions.

The results do not establish that event differences are
independent of media-source composition.

## 10. Quality-caveat sensitivity

The earlier sensitivity analysis compared the eligible-only
population with the combined eligible and eligible-with-quality-
caveat population.

The combined-population means changed little:

- S: 0.979 eligible-only versus 0.978 combined.
- F: 1.901 eligible-only versus 1.889 combined.
- D: 0.183 eligible-only versus 0.182 combined.

The caveat group is small (7 records, with 6 D scores).
Its inclusion does not materially change the overall means in
this dataset, although the caveat group has lower F scores
descriptively.

This sensitivity result does not remove the underlying
uncertainty associated with those records.

## 11. Limitations

1. Event groups differ in sample size.
2. Three events have fewer than 20 records and are descriptive
   only in the event inferential analysis.
3. Media-source composition differs substantially across events.
4. Shared-domain overlap is too sparse for robust source-adjusted
   event comparisons.
5. Articles from the same domain may not be statistically
   independent.
6. D has a highly concentrated zero distribution.
7. AI-assisted scoring decisions authorized by the researcher
   are not independent human annotations or gold-standard labels.
8. The analyses are observational and do not support causal claims.
9. Domain-level comparisons with a minimum sample threshold
   cover only a minority of scored articles.

## 12. Conclusion

Phase 3 identifies statistically significant differences in the
observed distributions of S, F and D across the six larger
event groups. The strongest omnibus differentiation is observed
for S, followed by F, with a smaller difference for D.

The overall score distributions also differ: S is concentrated
at low scores, F is most commonly scored 2, and D is predominantly
zero.

The corrected domain-matching analysis provides an additional
descriptive check, but the available shared-domain overlap is
sparse. It does not establish that event differences are
independent of media outlets.

The findings should therefore be presented as exploratory,
sample-specific comparisons. They provide a structured
statistical description of the current dataset, not causal
evidence or definitive rankings of events or media organizations.

## Figures and visual interpretation

The following figures provide visual summaries of the Phase 3 results.
All figure files are stored in the `charts/` directory.

### Overall score distributions

- `charts/final_S_distribution.png` ? Distribution of S scores.
- `charts/final_F_distribution.png` ? Distribution of F scores.
- `charts/final_D_distribution.png` ? Distribution of D scores.

These figures describe the scored analysis sample.

### Event-level comparisons

- `charts/final_S_by_event.png` ? S score means across events.
- `charts/final_F_by_event.png` ? F score means across events.
- `charts/final_D_by_event.png` ? D score means across events.

These are unadjusted descriptive comparisons. Event sample sizes differ.
The smallest event groups are descriptive only. The D score is
concentrated near zero, so retain the full-scale chart when interpreting it.

### Domain-level comparisons

- `charts/final_S_domain_comparison_with_n.png` ? S means by domain, with sample sizes.
- `charts/final_F_domain_comparison_with_n.png` ? F means by domain, with sample sizes.
- `charts/final_D_domain_comparison_with_n.png` ? D means by domain, with sample sizes.

These are the preferred domain figures. Domain means are descriptive
summaries based on the available articles for each domain. Sample sizes
vary and are displayed beside each bar. Domains with small article counts
should be interpreted cautiously. These comparisons are exploratory and
do not constitute rankings of media outlets.

### Supplementary figures

The original top-20 domain charts without sample-size labels are retained
as alternative versions. The supplementary `charts/final_D_by_event_zoomed.png`
uses a narrower vertical scale than the full 0?4 score range. It must be
read alongside, and never instead of, the full-scale D event chart.

The complete list of figures and their purposes is documented in
`PHASE3_FIGURE_REGISTER.md`. Visual inspection supports presentation
quality and apparent consistency; it does not establish statistical
validity, representativeness or freedom from analytical bias.

## 13. Reproducibility and files

The Phase 3 analysis uses the final Phase 2 dataset as its input
and writes derived outputs to the Phase 3 directory. The analysis
workflow does not intentionally modify the input dataset. The
current final dataset and its audit-folder copy have matching
SHA256 hashes; historical byte-for-byte immutability from the
dataset's original creation has not been established.

Key outputs include:

- `tables/S_F_D_descriptive_statistics.csv`
- `tables/event_score_comparisons_descriptive.csv`
- `tables/event_kruskal_wallis_tests.csv`
- `tables/event_pairwise_mann_whitney_tests.csv`
- `tables/domain_comparisons_minimum_n5.csv`
- `tables/domain_comparison_coverage.csv`
- `tables/shared_domain_event_sensitivity.csv`
- `tables/domain_matched_event_pair_support.csv`
- `tables/corrected_domain_matched_event_comparisons.csv`
- `Beyond_Entropy_Phase3_Analysis_Tables.xlsx`
- `charts/`

The report should be read together with the analysis scripts
and methods notes. Statistical output files preserve the
detailed numerical results.
