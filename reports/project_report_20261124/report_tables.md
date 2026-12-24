<!-- T01_v1_records_by_event -->
| event_id | event | records | eligible_records | content_clusters | domains |
|---|---|---|---|---|---|
| E001 | US federal government shutdown ends | 171 | 169.000 | 50.000 | 163 |
| E002 | Red Fort car blast in Old Delhi | 144 | 144.000 | 138.000 | 37 |
| E003 | WHO declares Ebola (Bundibugyo virus) PHEIC in DRC/Uganda | 6 | — | — | 5 |
| E005 | 2025 Cebu earthquake | 24 | 24.000 | 24.000 | 11 |
| E006 | Hurricane Genevieve reaches Category 5 | 104 | 104.000 | 59.000 | 76 |
| E007 | Nvidia physical AI keynote at CES 2026 | 11 | — | — | 9 |
| E008 | Google I/O 2026 - Gemini 3.5 and Gemini Omni launch | 148 | 144.000 | 128.000 | 83 |
| E009 | One Battle After Another wins Best Picture at the 2026 Academy Awards | 137 | 117.000 | 87.000 | 108 |
| E010 | Sarah Mullally installed as Archbishop of Canterbury | 14 | — | — | 11 |

<!-- T02_v1_top_domains -->
| domain | records |
|---|---|
| livemint.com | 21 |
| moneycontrol.com | 19 |
| news18.com | 19 |
| timesofindia.indiatimes.com | 19 |
| hindustantimes.com | 14 |
| economictimes.indiatimes.com | 13 |
| digit.in | 11 |
| finance.yahoo.com | 10 |
| dnaindia.com | 9 |
| engadget.com | 8 |
| mashable.com | 8 |
| rappler.com | 7 |
| yahoo.com | 7 |
| rediff.com | 7 |
| indianexpress.com | 6 |

<!-- T05_v1_human_agreement -->
| exercise | construct | metric | alpha | ci95_lo | ci95_hi |
|---|---|---|---|---|---|
| Pilot (draft-0.4, 40 items) | S_head | ordinal | 1.000 | 1.000 | 1.000 |
| Pilot (draft-0.4, 40 items) | S_body | ordinal | 0.883 | 0.754 | 0.965 |
| Pilot (draft-0.4, 40 items) | D | ordinal | 0.919 | 0.691 | 1.000 |
| Calibration round 1 (draft-0.5, 40 units) | S_head | ordinal | 0.253 | -0.099 | 0.551 |
| Calibration round 1 (draft-0.5, 40 units) | S_body | ordinal | 0.281 | -0.035 | 0.550 |
| Calibration round 1 (draft-0.5, 40 units) | D | ordinal | 0.097 | -0.162 | 0.480 |
| Calibration round 1 (draft-0.5, 40 units) | F1 | nominal | 0.844 | 0.643 | 1.000 |
| Calibration round 1 (draft-0.5, 40 units) | F2 | nominal | 0.337 | -0.013 | 0.631 |
| Calibration round 1 (draft-0.5, 40 units) | F3 | nominal | 0.109 | -0.197 | 0.434 |
| Calibration round 1 (draft-0.5, 40 units) | F4 | nominal | 0.097 | -0.162 | 0.480 |
| Calibration round 1 (draft-0.5, 40 units) | F5 | ordinal | 0.298 | -0.043 | 0.589 |

<!-- T06_v1_event_effects_dedup -->
| construct | analysis_label | n | kruskal_H | epsilon_squared | holm_adjusted_omnibus_p | significant_pairwise_of_15 |
|---|---|---|---|---|---|---|
| S | All records | 702 | 166.425 | 0.232 | 1.3e-33 | 9 |
| S | One record per cluster | 486 | 25.861 | 0.043 | 1.9e-04 | 2 |
| S | Cluster means | 486 | 25.634 | 0.043 | 2.1e-04 | 2 |
| F | All records | 702 | 112.082 | 0.154 | 3.0e-22 | 8 |
| F | One record per cluster | 486 | 88.524 | 0.174 | 4.1e-17 | 8 |
| F | Cluster means | 486 | 89.237 | 0.175 | 2.9e-17 | 8 |
| D | All records | 701 | 36.413 | 0.045 | 7.9e-07 | 4 |
| D | One record per cluster | 485 | 18.030 | 0.027 | 0.003 | 0 |
| D | Cluster means | 485 | 16.147 | 0.023 | 0.006 | 0 |

<!-- T07_v1_abs_cross_validated -->
| component | n_units | accuracy | baseline_accuracy | macro_f1 | macro_f1_lo | macro_f1_hi | baseline_macro_f1 | qwk | qwk_lo | qwk_hi | within_one_accuracy | loeo_mean_macro_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 Sensationalism (S) | 544 | 0.566 | 0.551 | 0.327 | 0.292 | 0.441 | 0.142 | 0.420 | 0.316 | 0.520 | 0.960 | 0.246 |
| C2 Framing intensity (F) | 542 | 0.555 | 0.434 | 0.428 | 0.383 | 0.470 | 0.121 | 0.536 | 0.451 | 0.608 | 0.934 | 0.213 |
| C3b Misalignment (D) | 545 | 0.776 | 0.848 | 0.258 | 0.227 | 0.369 | 0.184 | 0.250 | 0.134 | 0.372 | 0.921 | 0.300 |

<!-- T08_v1_abs_leave_one_event_out -->
| component | held_out_event | n | accuracy | majority_baseline_accuracy | macro_f1_present_classes | qwk |
|---|---|---|---|---|---|---|
| C1 Sensationalism (S) | E001 | 65 | 0.631 | 0.431 | 0.341 | 0.483 |
| C1 Sensationalism (S) | E002 | 139 | 0.504 | 0.518 | 0.194 | 0.055 |
| C1 Sensationalism (S) | E005 | 24 | 0.583 | 0.583 | 0.381 | 0.103 |
| C1 Sensationalism (S) | E006 | 60 | 0.500 | 0.550 | 0.167 | 0.021 |
| C1 Sensationalism (S) | E008 | 128 | 0.312 | 0.664 | 0.148 | 0.045 |
| C1 Sensationalism (S) | E009 | 97 | 0.505 | 0.526 | 0.245 | 0.195 |
| C2 Framing intensity (F) | E001 | 64 | 0.688 | 0.688 | 0.164 | 0.138 |
| C2 Framing intensity (F) | E002 | 139 | 0.460 | 0.410 | 0.170 | 0.075 |
| C2 Framing intensity (F) | E005 | 24 | 0.583 | 0.458 | 0.372 | 0.273 |
| C2 Framing intensity (F) | E006 | 60 | 0.467 | 0.433 | 0.189 | 0.048 |
| C2 Framing intensity (F) | E008 | 127 | 0.528 | 0.433 | 0.211 | 0.108 |
| C2 Framing intensity (F) | E009 | 97 | 0.299 | 0.278 | 0.171 | 0.213 |
| C3b Misalignment (D) | E001 | 64 | 0.938 | 0.938 | 0.323 | 0.000 |
| C3b Misalignment (D) | E002 | 139 | 0.755 | 0.755 | 0.215 | 0.000 |
| C3b Misalignment (D) | E005 | 24 | 0.917 | 0.917 | 0.478 | 0.000 |
| C3b Misalignment (D) | E006 | 62 | 0.903 | 0.903 | 0.237 | 0.000 |
| C3b Misalignment (D) | E008 | 128 | 0.805 | 0.805 | 0.223 | 0.000 |
| C3b Misalignment (D) | E009 | 97 | 0.928 | 0.928 | 0.321 | 0.000 |

<!-- T09_v1_abs_predicted_vs_label -->
| component | class | label_count | predicted_count | recall_of_class |
|---|---|---|---|---|
| S | 0 | 111 | 121 | 0.568 |
| S | 1 | 300 | 289 | 0.623 |
| S | 2 | 122 | 133 | 0.475 |
| S | 3 | 10 | 1 | 0.000 |
| S | 4 | 1 | 0 | 0.000 |
| F | 0 | 30 | 28 | 0.433 |
| F | 1 | 146 | 157 | 0.603 |
| F | 2 | 235 | 209 | 0.545 |
| F | 3 | 122 | 148 | 0.590 |
| F | 4 | 9 | 0 | 0.000 |
| D | 0 | 462 | 461 | 0.881 |
| D | 1 | 46 | 43 | 0.109 |
| D | 2 | 33 | 41 | 0.333 |
| D | 3 | 3 | 0 | 0.000 |
| D | 4 | 1 | 0 | 0.000 |

<!-- T10_v1_abs_input_ablation -->
| component | variant | n | macro_f1 | qwk | diff_macro_f1_vs_ref | diff_macro_f1_ci95 |
|---|---|---|---|---|---|---|
| S | headline+body | 544 | 0.327 | 0.420 | — | — |
| S | headline_only | 544 | 0.280 | 0.223 | -0.046 | [-0.09035185492222349, -0.016454446164918857] |
| S | body_only | 544 | 0.321 | 0.400 | -0.005 | [-0.016023776197653862, 0.002745318980476636] |
| F | headline+body | 542 | 0.428 | 0.536 | — | — |
| F | headline_only | 542 | 0.331 | 0.421 | -0.096 | [-0.13721394661959443, -0.05482286888515] |
| F | body_only | 542 | 0.426 | 0.536 | -0.002 | [-0.015838882855957685, 0.007872850861060422] |
| D | headline+body | 545 | 0.258 | 0.250 | — | — |
| D | headline_only | 545 | 0.222 | 0.120 | -0.036 | [-0.07549934395313135, -0.00953626878290219] |
| D | body_only | 545 | 0.258 | 0.259 | -4.7e-04 | [-0.0034853894869661295, 0.002587631199496565] |

<!-- T11_v1_abs_external_clickbait17 -->
| test | n_posts | spearman_rho | ci95_lo | ci95_hi |
|---|---|---|---|---|
| E1_C4_postText | 2343 | 0.043 | 0.001 | 0.083 |
| E2_C4_targetTitle | 2343 | 0.008 | -0.034 | 0.048 |
| E3_C1_prediction | 2343 | 0.093 | 0.050 | 0.133 |

<!-- T12_v1_rs_feature_distributions -->
| dimension | feature | count | mean | 50% | 75% | max | zero_share |
|---|---|---|---|---|---|---|---|
| Structure (control) | n_words | 548.000 | 635.743 | 489.000 | 746.500 | 4930.000 | 0.000 |
| Structure (control) | n_sentences | 548.000 | 27.367 | 20.000 | 32.000 | 238.000 | 0.000 |
| Structure (control) | mean_words_per_sentence | 548.000 | 25.106 | 22.771 | 26.388 | 327.800 | 0.000 |
| R1 Attribution | attribution_verbs_per_1k_words | 548.000 | 11.851 | 11.502 | 17.350 | 52.174 | 0.093 |
| R1 Attribution | according_to_per_1k_words | 548.000 | 1.066 | 0.000 | 1.799 | 16.129 | 0.619 |
| R1 Attribution | quoted_spans_per_1k_words | 548.000 | 12.448 | 5.693 | 11.412 | 207.110 | 0.190 |
| R1 Attribution | attributed_sentence_share | 548.000 | 0.254 | 0.239 | 0.367 | 0.909 | 0.093 |
| R1 Attribution | named_attribution_sentence_share | 548.000 | 0.221 | 0.208 | 0.320 | 0.800 | 0.104 |
| R2 Evidential support (proxy) | numeric_sentence_share | 548.000 | 0.307 | 0.286 | 0.413 | 1.000 | 0.018 |
| R3 Epistemic qualification | hedged_sentence_share | 548.000 | 0.065 | 0.048 | 0.091 | 0.611 | 0.385 |
| R4 Explanatory structure | causal_connectives_per_1k_words | 548.000 | 1.134 | 0.000 | 1.669 | 16.194 | 0.644 |
| R4 Explanatory structure | contrastive_connectives_per_1k_words | 548.000 | 2.398 | 1.739 | 3.788 | 19.391 | 0.425 |
| R4 Explanatory structure | inferential_connectives_per_1k_words | 548.000 | 0.086 | 0.000 | 0.000 | 5.682 | 0.965 |

<!-- T14_v1_rs_dimension_consistency -->
| dimension | n_features | mean_inter_feature_rho | cronbach_alpha_rank_z | composite_supported |
|---|---|---|---|---|
| R1 Attribution | 5 | 0.449 | 0.803 | yes (α ≥ 0.70) |
| R2 Evidential support (proxy) | 1 | — | — | single indicator |
| R3 Epistemic qualification | 1 | — | — | single indicator |
| R4 Explanatory structure | 3 | 0.055 | 0.149 | no (α < 0.70) |

<!-- T15_v1_rs_event_tests -->
| dimension | feature | units | n | H | eta2_H | p | p_holm_11 |
|---|---|---|---|---|---|---|---|
| R1 Attribution | attribution_verbs_per_1k_words | input groups | 517 | 144.525 | 0.273 | 2.0e-29 | 2.0e-28 |
| R1 Attribution | according_to_per_1k_words | input groups | 517 | 60.362 | 0.108 | 1.0e-11 | 6.1e-11 |
| R1 Attribution | quoted_spans_per_1k_words | input groups | 517 | 38.644 | 0.066 | 2.8e-07 | 8.4e-07 |
| R1 Attribution | attributed_sentence_share | input groups | 517 | 129.518 | 0.244 | 3.0e-26 | 2.7e-25 |
| R1 Attribution | named_attribution_sentence_share | input groups | 517 | 115.330 | 0.216 | 3.1e-23 | 2.4e-22 |
| R2 Evidential support (proxy) | numeric_sentence_share | input groups | 517 | 12.137 | 0.014 | 0.033 | 0.047 |
| R3 Epistemic qualification | hedged_sentence_share | input groups | 517 | 52.138 | 0.092 | 5.1e-10 | 2.5e-09 |
| R4 Explanatory structure | causal_connectives_per_1k_words | input groups | 517 | 70.872 | 0.129 | 6.7e-14 | 4.7e-13 |
| R4 Explanatory structure | contrastive_connectives_per_1k_words | input groups | 517 | 51.211 | 0.090 | 7.8e-10 | 3.1e-09 |
| R4 Explanatory structure | inferential_connectives_per_1k_words | input groups | 517 | 13.006 | 0.016 | 0.023 | 0.047 |
| R1 Attribution | attribution_verbs_per_1k_words | one per content cluster | 486 | 136.672 | 0.274 | 9.1e-28 | 9.1e-27 |
| R1 Attribution | according_to_per_1k_words | one per content cluster | 486 | 36.921 | 0.067 | 6.2e-07 | 3.0e-06 |
| R1 Attribution | quoted_spans_per_1k_words | one per content cluster | 486 | 32.859 | 0.058 | 4.0e-06 | 1.2e-05 |
| R1 Attribution | attributed_sentence_share | one per content cluster | 486 | 121.662 | 0.243 | 1.4e-24 | 1.3e-23 |
| R1 Attribution | named_attribution_sentence_share | one per content cluster | 486 | 107.251 | 0.213 | 1.6e-21 | 1.2e-20 |
| R2 Evidential support (proxy) | numeric_sentence_share | one per content cluster | 486 | 9.413 | 0.009 | 0.094 | 0.094 |
| R3 Epistemic qualification | hedged_sentence_share | one per content cluster | 486 | 61.826 | 0.118 | 5.1e-12 | 3.1e-11 |
| R4 Explanatory structure | causal_connectives_per_1k_words | one per content cluster | 486 | 36.999 | 0.067 | 6.0e-07 | 3.0e-06 |
| R4 Explanatory structure | contrastive_connectives_per_1k_words | one per content cluster | 486 | 71.176 | 0.138 | 5.8e-14 | 4.1e-13 |
| R4 Explanatory structure | inferential_connectives_per_1k_words | one per content cluster | 486 | 11.909 | 0.014 | 0.036 | 0.072 |

<!-- T16_v1_rs_outlet_tests -->
| feature | n | k_outlets | H | eta2_H | p | p_holm_11 |
|---|---|---|---|---|---|---|
| attribution_verbs_per_1k_words | 203 | 20 | 45.239 | 0.143 | 6.3e-04 | 0.005 |
| according_to_per_1k_words | 203 | 20 | 17.245 | -0.010 | 0.573 | 1.000 |
| quoted_spans_per_1k_words | 203 | 20 | 58.416 | 0.215 | 6.9e-06 | 6.9e-05 |
| attributed_sentence_share | 203 | 20 | 46.370 | 0.150 | 4.4e-04 | 0.004 |
| named_attribution_sentence_share | 203 | 20 | 41.037 | 0.120 | 0.002 | 0.017 |
| numeric_sentence_share | 203 | 20 | 25.650 | 0.036 | 0.140 | 0.701 |
| hedged_sentence_share | 203 | 20 | 17.046 | -0.011 | 0.587 | 1.000 |
| causal_connectives_per_1k_words | 203 | 20 | 22.070 | 0.017 | 0.281 | 0.882 |
| contrastive_connectives_per_1k_words | 203 | 20 | 34.776 | 0.086 | 0.015 | 0.089 |
| inferential_connectives_per_1k_words | 203 | 20 | 23.390 | 0.024 | 0.221 | 0.882 |

<!-- T17_v1_rs_length_association -->
| feature | spearman_rho_vs_log_words | p | p_holm_11 |
|---|---|---|---|
| attribution_verbs_per_1k_words | -0.039 | 0.362 | 1.000 |
| according_to_per_1k_words | 0.023 | 0.594 | 1.000 |
| quoted_spans_per_1k_words | 0.138 | 0.001 | 0.007 |
| attributed_sentence_share | 8.2e-04 | 0.985 | 1.000 |
| named_attribution_sentence_share | -0.012 | 0.773 | 1.000 |
| numeric_sentence_share | -0.157 | 2.2e-04 | 0.002 |
| hedged_sentence_share | 0.217 | 2.7e-07 | 2.5e-06 |
| causal_connectives_per_1k_words | 0.151 | 4.0e-04 | 0.003 |
| contrastive_connectives_per_1k_words | 0.276 | 4.9e-11 | 4.9e-10 |
| inferential_connectives_per_1k_words | 0.001 | 0.972 | 1.000 |

<!-- T19_v1_abs_rs_stability -->
| analysis | abs_indicator | rs_feature | n | spearman_rho | ci95_lo | ci95_hi | p_asymptotic | p_holm_66 | spearman_rho_cl | ci95_lo_cl | ci95_hi_cl | spearman_rho_short | ci95_lo_short | ci95_hi_short | stable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6.1 main (input groups) | S_oof | mean_words_per_sentence | 544 | 0.060 | -0.071 | 0.193 | 0.164 | 1.000 | 0.048 | -0.038 | 0.137 | 0.070 | -0.060 | 0.188 | False |
| 6.1 main (input groups) | S_oof | attribution_verbs_per_1k_words | 544 | 0.055 | -0.061 | 0.168 | 0.197 | 1.000 | -0.013 | -0.108 | 0.082 | 0.042 | -0.064 | 0.153 | False |
| 6.1 main (input groups) | S_oof | according_to_per_1k_words | 544 | -0.022 | -0.206 | 0.130 | 0.607 | 1.000 | 0.034 | -0.051 | 0.123 | -0.034 | -0.221 | 0.123 | False |
| 6.1 main (input groups) | S_oof | quoted_spans_per_1k_words | 544 | -0.153 | -0.263 | -0.039 | 3.5e-04 | 0.019 | -0.152 | -0.238 | -0.062 | -0.163 | -0.279 | -0.054 | True |
| 6.1 main (input groups) | S_oof | attributed_sentence_share | 544 | 0.076 | -0.036 | 0.184 | 0.077 | 1.000 | 0.013 | -0.081 | 0.112 | 0.064 | -0.046 | 0.169 | False |
| 6.1 main (input groups) | S_oof | named_attribution_sentence_share | 544 | 0.080 | -0.027 | 0.179 | 0.061 | 1.000 | 0.026 | -0.067 | 0.119 | 0.069 | -0.035 | 0.168 | False |
| 6.1 main (input groups) | S_oof | numeric_sentence_share | 544 | -0.064 | -0.207 | 0.073 | 0.134 | 1.000 | 0.014 | -0.066 | 0.097 | -0.067 | -0.209 | 0.065 | False |
| 6.1 main (input groups) | S_oof | hedged_sentence_share | 544 | 0.299 | 0.190 | 0.412 | 1.1e-12 | 7.3e-11 | 0.231 | 0.157 | 0.314 | 0.289 | 0.176 | 0.403 | True |
| 6.1 main (input groups) | S_oof | causal_connectives_per_1k_words | 544 | -0.046 | -0.245 | 0.123 | 0.280 | 1.000 | 0.020 | -0.068 | 0.111 | -0.058 | -0.254 | 0.120 | False |
| 6.1 main (input groups) | S_oof | contrastive_connectives_per_1k_words | 544 | 0.165 | 0.046 | 0.291 | 1.1e-04 | 0.006 | 0.104 | 0.016 | 0.188 | 0.153 | 0.031 | 0.279 | True |
| 6.1 main (input groups) | S_oof | inferential_connectives_per_1k_words | 544 | 0.022 | -0.062 | 0.102 | 0.610 | 1.000 | 0.011 | -0.078 | 0.098 | 0.019 | -0.069 | 0.099 | False |
| 6.1 main (input groups) | F_oof | mean_words_per_sentence | 542 | -0.076 | -0.175 | 0.018 | 0.079 | 1.000 | -0.050 | -0.139 | 0.035 | -0.070 | -0.173 | 0.028 | False |
| 6.1 main (input groups) | F_oof | attribution_verbs_per_1k_words | 542 | 0.087 | -0.009 | 0.188 | 0.043 | 1.000 | 0.058 | -0.037 | 0.149 | 0.081 | -0.025 | 0.184 | False |
| 6.1 main (input groups) | F_oof | according_to_per_1k_words | 542 | 0.097 | 0.015 | 0.178 | 0.024 | 1.000 | 0.083 | -0.002 | 0.163 | 0.081 | -0.003 | 0.167 | False |
| 6.1 main (input groups) | F_oof | quoted_spans_per_1k_words | 542 | -0.109 | -0.209 | -0.015 | 0.011 | 0.524 | -0.077 | -0.168 | 0.007 | -0.127 | -0.227 | -0.024 | False |
| 6.1 main (input groups) | F_oof | attributed_sentence_share | 542 | 0.092 | -0.006 | 0.188 | 0.033 | 1.000 | 0.071 | -0.023 | 0.161 | 0.088 | -0.014 | 0.187 | False |
| 6.1 main (input groups) | F_oof | named_attribution_sentence_share | 542 | 0.112 | 0.010 | 0.205 | 0.009 | 0.455 | 0.094 | -0.001 | 0.183 | 0.108 | 0.008 | 0.205 | False |
| 6.1 main (input groups) | F_oof | numeric_sentence_share | 542 | -0.115 | -0.213 | -0.018 | 0.008 | 0.375 | -0.103 | -0.198 | -0.012 | -0.123 | -0.221 | -0.029 | True |
| 6.1 main (input groups) | F_oof | hedged_sentence_share | 542 | 0.241 | 0.161 | 0.322 | 1.4e-08 | 9.0e-07 | 0.229 | 0.152 | 0.310 | 0.215 | 0.131 | 0.301 | True |
| 6.1 main (input groups) | F_oof | causal_connectives_per_1k_words | 542 | 0.075 | -0.007 | 0.150 | 0.083 | 1.000 | 0.062 | -0.018 | 0.137 | 0.059 | -0.026 | 0.144 | False |
| 6.1 main (input groups) | F_oof | contrastive_connectives_per_1k_words | 542 | 0.162 | 0.072 | 0.244 | 1.5e-04 | 0.009 | 0.155 | 0.069 | 0.231 | 0.136 | 0.045 | 0.221 | True |
| 6.1 main (input groups) | F_oof | inferential_connectives_per_1k_words | 542 | -0.004 | -0.087 | 0.080 | 0.928 | 1.000 | -0.008 | -0.094 | 0.077 | -0.009 | -0.095 | 0.078 | False |
| 6.1 main (input groups) | D_oof | mean_words_per_sentence | 545 | 0.057 | -0.029 | 0.143 | 0.183 | 1.000 | 0.053 | -0.024 | 0.129 | 0.061 | -0.023 | 0.143 | False |
| 6.1 main (input groups) | D_oof | attribution_verbs_per_1k_words | 545 | 0.067 | -0.009 | 0.147 | 0.119 | 1.000 | 0.049 | -0.028 | 0.128 | 0.064 | -0.016 | 0.138 | False |
| 6.1 main (input groups) | D_oof | according_to_per_1k_words | 545 | 0.092 | -0.008 | 0.193 | 0.031 | 1.000 | 0.113 | 0.026 | 0.206 | 0.087 | -0.016 | 0.200 | False |

<!-- T20_v2_source_volume_comparison -->
| event_id | v1_raw_retrieved | v1_hit_cap | gdelt_matched_all_languages | gdelt_matched_english | mediacloud_query_variant | mediacloud_matches_chosen_query |
|---|---|---|---|---|---|---|
| E001 | 200 | True | — | — | FT | 267 |
| E002 | 200 | True | 3417 | — | FT | 2353 |
| E003 | 20 | True | — | 2322 | FT | 1795 |
| E004 | — | — | 19 | 17 | FT | 17 |
| E005 | 30 | False | — | 26 | FT | 159 |
| E006 | 135 | False | 135 | 132 | FT | 91 |
| E007 | 20 | True | — | — | TI | 241 |
| E008 | 200 | True | 211 | — | FT | 349 |
| E009 | 200 | True | — | 2732 | TI | 260 |
| E010 | 20 | True | 317 | 317 | FT | 158 |

<!-- T21_v2_query_precision_samples -->
| event_id | variant | n | ON_EVENT | PERIPHERAL | OFF_EVENT | on_event_share | chosen |
|---|---|---|---|---|---|---|---|
| E001 | FT | 20 | 15 | 1 | 4 | 0.75 | yes |
| E002 | FT | 20 | 19 | 1 | 0 | 0.95 | yes |
| E003 | FT | 20 | 20 | 0 | 0 | 1.00 | yes |
| E004 | FT | 17 | 13 | 4 | 0 | 0.76 | yes |
| E005 | FT | 20 | 20 | 0 | 0 | 1.00 | yes |
| E006 | FT | 20 | 19 | 1 | 0 | 0.95 | yes |
| E007 | FT | 20 | 4 | 3 | 13 | 0.20 |  |
| E007 | TI | 20 | 13 | 6 | 1 | 0.65 | yes |
| E008 | FT | 20 | 19 | 0 | 1 | 0.95 | yes |
| E009 | FT | 20 | 7 | 13 | 0 | 0.35 |  |
| E009 | TI | 20 | 20 | 0 | 0 | 1.00 | yes |
| E010 | FT | 20 | 17 | 3 | 0 | 0.85 | yes |

<!-- T22_v2_retrieval_funnel_sample -->
| stage | n |
|---|---|
| Sampled URLs (T2) | 20 |
| Publisher HTTP 200 | 13 |
| Publisher full text (>= 150 words) | 11 |
| Publisher retrieval failed (403/406/429/robots) | 7 |
| Archive copy exists (of 8 text failures) | 8 |
| Archive fetch permitted and recovered | 6 |
| Restricted (paywall/robots), not fetched | 2 |
| Full text available after fallback | 17 |

<!-- T23_v2_interim_discovery_by_event -->
| event_id | status | mc_matches | hits | unique_articles | duplicate_url_hits | outlets | top5_outlet_share | hhi | english_share | stories_in_repeated_title_groups | repeated_title_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E001 | complete | 267 | 267 | 267 | 0 | 85 | 0.296 | 0.028 | 1.000 | 86 | 0.322 |
| E002 | in progress | 2353 | 400 | 400 | 0 | 58 | 0.620 | 0.100 | 0.978 | 69 | 0.172 |
| E003 | complete | 1795 | 1795 | 1762 | 33 | 258 | 0.174 | 0.012 | 0.833 | 699 | 0.389 |
| E004 | complete | 17 | 17 | 17 | 0 | 14 | 0.471 | 0.087 | 0.941 | 2 | 0.118 |
| E005 | complete | 159 | 159 | 159 | 0 | 15 | 0.887 | 0.332 | 0.994 | 4 | 0.025 |
| E006 | complete | 91 | 91 | 91 | 0 | 39 | 0.374 | 0.043 | 0.978 | 41 | 0.451 |
| E007 | complete | 241 | 241 | 241 | 0 | 57 | 0.548 | 0.125 | 0.672 | 47 | 0.195 |
| E008 | complete | 349 | 349 | 349 | 0 | 91 | 0.613 | 0.245 | 0.450 | 36 | 0.103 |
| E009 | complete | 260 | 260 | 258 | 2 | 127 | 0.173 | 0.015 | 0.900 | 95 | 0.365 |
| E010 | complete | 158 | 158 | 156 | 2 | 84 | 0.266 | 0.025 | 0.873 | 56 | 0.354 |

<!-- T24_v2_interim_languages -->
| language | stories |
|---|---|
| en | 3107 |
| zh | 262 |
| fr | 71 |
| ro | 56 |
| de | 41 |
| pt | 31 |
| es | 30 |
| it | 24 |
| sw | 19 |
| hi | 17 |
| vi | 15 |
| tr | 12 |

<!-- T25_v2_interim_top_outlets -->
| outlet | stories |
|---|---|
| yahoo.com | 354 |
| indiatimes.com | 165 |
| inquirer.com | 101 |
| bbc.com | 99 |
| gmanetwork.com | 96 |
| news18.com | 92 |
| hindustantimes.com | 81 |
| independent.co.uk | 75 |
| dw.com | 62 |
| reuters.com | 60 |
| straitstimes.com | 47 |
| cbsnews.com | 45 |
| thehindu.com | 41 |
| usnews.com | 40 |
| newsday.com | 37 |