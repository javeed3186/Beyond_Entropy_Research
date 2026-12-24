# Beyond Entropy — Recovery Research Design (Stage 1 / Stage 2)

Nov 21, 2026 · @Javeed

**Recommendation:** proceed with the two-stage recovery, with four changes. Validate the measurement on the population Stage 2 will use, not only on the pilot corpus. Test the Stage 2 theory diagnostically on a human-annotated sample before building any automated S/F/D model. Revise S so it no longer depends on judging truth. Drop RS and the ABS composite from the thesis scope.

**Evidence key.** Each claim below is tagged:

- **\[E\] Established:** read from project files on 21 Nov 2026, or from a cited source.
- **\[T\] Theoretical reasoning:** my argument; it needs empirical testing.
- **\[U\] Unresolved:** a decision for the researcher or supervisor.

**What the files establish \[E\]:**

- The Phase 2 final dataset holds 759 records; 733 were analysed in Phase 3, across 9 events (E004 absent). Event sizes range from 6 to 169 records.
- All 759 final scores are "AI-assisted decisions authorized by the researcher". The `human_final_S/F/D` columns are empty.
- One researcher annotated a 27-record calibration sample. No second annotator exists; inter-annotator agreement was never measured.
- The codebook on disk is `draft-0.2`. The 1 Nov calibration report cites an approved `draft 0.3`. The final dataset has no `codebook_version` column.
- AI-assisted label distributions: D = 0 for 87.6% of records; S = 3 or 4 for 11 of 733; F = 4 for 9 of 733.
- Phase 4 S models are weak (best macro-F1 0.32, QWK 0.47) and were evaluated on 103 content clusters, not held out by event.
- I could not find the earlier "recovery decision" in this project's files or chats. This document reviews the two-stage plan on its merits.

## A. Final proposed research questions

The original objective survives as one testable claim: entropy misses some confident-but-wrong pseudo-labels, and journalistic presentation features identify part of what it misses. Everything else is scaffolding for testing that claim.

**Primary research question (Stage 2) \[T\]:**

> Under a specified distribution shift in article-level veracity classification, do independently and reliably measured presentation features (sensationalism, headline–body misalignment and possibly framing) explain pseudo-label errors among low-entropy predictions, beyond what entropy and known confounders explain?

It splits into two sub-questions with different evidence requirements:

- **RQ2a, diagnostic:** among predictions that entropy-based selection would accept, are human-measured S/F/D associated with error, after controlling for entropy, predicted class, topic, source and length? This needs human annotations on a sample, not an automated S/F/D model.
- **RQ2b, interventional:** does adding S/F/D-informed filtering to entropy-based pseudo-label selection improve test-time adaptation over entropy-only selection? This needs an automated S/F/D proxy, validated against human labels. It is attempted only if RQ2a is positive.

**Measurement question (Stage 1) \[T\]:**

> Can S, F and D be defined so that independent human annotators, blind to AI labels and veracity, apply them with acceptable reliability, adequate category coverage and empirical distinctness, at a defensible unit of analysis?

**What changed from the original framing \[T\]:**

- RQ2a comes before RQ2b. The current repository went straight to RQ2b-style modelling (predicting S from text) without first establishing that the target is measurable or theoretically useful.
- "Beyond Entropy" becomes a hypothesis, not a premise. A null result on RQ2a is a legitimate, reportable finding.
- **\[U\]** Whether the thesis title survives is a supervisor decision. A title naming entropy-based pseudo-label selection under shift fits better than one implying a new score.

## B. Theoretical rationale and falsifiable predictions

The defensible theory is a style-shortcut argument. It predicts an *interaction* between style and the predicted class, not a simple "more sensational means more errors" effect. That distinction is what makes it falsifiable.

### B1. Why entropy can miss errors \[E\]

- Tent adapts at test time by minimising prediction entropy. Its authors justify entropy by its link to error: more confident predictions are, overall, more often correct ([Wang et al., 2021](https://arxiv.org/abs/2006.10726)).
- That link weakens under shift. A large benchmark found calibration degrades as dataset shift increases ([Ovadia et al., 2019](https://arxiv.org/abs/1906.02530)).
- Confidence-based pseudo-labelling admits errors because poorly calibrated models make wrong predictions with high confidence ([Rizve et al., 2021](https://arxiv.org/abs/2101.06329v2)). EATA selects "reliable" samples for entropy minimisation by filtering out high-entropy ones ([Niu et al., 2022](https://arxiv.org/abs/2204.02610)), so it inherits the same blind spot.

### B2. Why presentation style might locate those errors \[T\]

1. Veracity classifiers can learn shortcuts: features that predict the label in training but are not the intended concept ([Geirhos et al., 2020](https://link.springer.com/article/10.1038/s42256-020-00257-z)).
2. Style is a plausible shortcut. Fake and real news differ systematically in title structure and body style ([Horne & Adalı, 2017](https://ojs.aaai.org/index.php/ICWSM/article/view/14976)).
3. Under shift, the style–veracity association can change. Credible outlets cover dramatic events in intense language. Fabricated content can be written in restrained style; language-model misinformation is stylistically consistent with legitimate text ([Schuster et al., 2020](https://aclanthology.org/2020.cl-2.8)).
4. A model relying on the shortcut is therefore *confidently* wrong where style and truth disagree: sensational-but-true articles predicted "false", and restrained-but-false articles predicted "true".
5. Entropy cannot flag these cases, because the shortcut is exactly what makes the model confident.

### B3. Counterarguments \[T\]

- **Redundancy.** The model's representation may already encode style, so entropy already reflects it and S/F/D add nothing.
- **Confounding.** S/F/D may proxy topic, event or outlet. Any "style" effect could be a source or topic effect.
- **Label artefact.** If veracity labels are assigned per source, not per article, style predicts the label through the source. The finding would not transfer.
- **Coverage.** High-S and high-D articles are rare in mainstream news (S ≥ 3 in 11 of 733 pilot records). The region where the theory bites may be too sparse to test.
- **Annotation contamination.** Annotators who suspect an article is false may rate it more sensational. That builds the hypothesised association into the measurement.
- **Direction.** The current S definition ("beyond what the evidence supports") partly encodes a truth judgement. See C1.

### B4. Falsifiable predictions (pre-register before Stage 2 data are unblinded) \[T\]

| ID | Prediction | Falsified if |
| --- | --- | --- |
| P1 | Among low-entropy predictions, adding S/D to an error model with entropy, predicted class, topic, source and length improves out-of-sample error prediction. | The improvement's CI includes zero or falls below the pre-set smallest effect of interest. |
| P2 | The effect is an S × predicted-class interaction: errors concentrate in sensational-predicted-true and restrained-predicted-false cases. | A main effect appears without the interaction, or the interaction runs the other way. That would point to a mechanism other than a style shortcut. |
| P3 | The association is larger under shift than in distribution. | Equal or larger in distribution: the effect is not about shift. |
| P4 | The association survives controls for source and topic. | It disappears: S/D proxy source or topic. |
| P5 | (RQ2b only) S/D-informed selection gives higher post-adaptation accuracy than entropy-only selection at matched retention rates. | No gain at matched retention: filtering just discards data. |

**\[U\]** The smallest effect size of interest must be fixed and justified before analysis, for example by the cost of annotation relative to the expected gain. I am not proposing a number.

## C. Construct-by-construct assessment of S, F, D

Retain and revise S and D as the core constructs. Demote F to secondary, to be dropped if it fails its gate. No composite.

|  | S: Sensationalism | F: Framing intensity | D: Headline–body misalignment |
| --- | --- | --- | --- |
| Theoretically meaningful? | Yes. Grabe et al. separate sensational content from sensational form ([2001](https://doi.org/10.1207/s15506878jobem4504_6)). | Partly. Entman defines framing as selection and salience serving problem definition, causal interpretation, moral evaluation and remedy ([1993](https://doi.org/10.1111/j.1460-2466.1993.tb01304.x)). "Intensity" with no frame content is weakly grounded. | Yes. Headline incongruity is an established misinformation construct ([Yoon et al., 2019](https://ojs.aaai.org/index.php/AAAI/article/view/3756)). |
| Operationalisable as written? | No. "Beyond what the available evidence supports" asks annotators to judge warrant, which slides into a veracity judgement. | Weakly. Anchors rest on "recurrence" and "organises the article", which the codebook itself flags as unresolved. | Mostly. The 2-vs-3 threshold and "contradicted" need explicit rules. |
| Overlap risk | With D when a sensational headline drives both; with F through evaluative wording. | With S (evaluative wording) and with topic (some events invite one causal story). | With S, through the headline. |
| Link to pseudo-label error (B2) | Strongest: the direct style shortcut. | Weakest: no clear mechanism. | Strong: incongruent headlines are a recognised misinformation signal. |
| Pilot signal (AI-assisted, unvalidated) | 76.5% at 0–1; 11 records at 3–4. | Mode 2 (44.9%); possible central-tendency scale use. | 87.6% at 0; 4 records at 3–4. |
| Decision | Retain, revise | Revise and demote; drop if it fails its gate | Retain, revise |

**S revision \[T\].** Define S by observable presentation relative to the event *as described in the text*, never relative to truth. Observable evidence: intensifiers and superlatives; emotionally arousing or alarm vocabulary; urgency markers ("breaking", "shocking"); hyperbolic metaphor; typographic emphasis; dramatised narrative framing. Rule: severe events plainly described score low. Score the journalist's voice separately from quoted sources, or decide explicitly to include quotes.

**F revision \[T\].** Two defensible options: (a) score which of Entman's four functions the text explicitly asserts, plus whether it presents a single interpretation with no alternative (one-sidedness); or (b) drop F. Option (a) gives annotators something observable; the current intensity scale does not. **\[U\]** Choose (a) or (b).

**D revision \[T\].** Keep D as a property of the headline–body pair. Observable evidence: the headline's central claim, matched against body statements; omitted qualifiers (hedges, conditions, "proposed" vs "enacted"); numbers changed or rounded; question headlines implying an answer the body does not give. Consider collapsing to three levels (aligned / overstated or omitted qualification / unsupported or contradicted), given how sparse levels 3–4 are.

**Overlap test \[T\].** Run it on Stage 1 *human* labels, not AI labels. Two constructs are distinct if their correlation across items is clearly below the inter-annotator agreement *within* each construct (multitrait–multimethod logic). If S–F correlation approaches the S–S agreement between annotators, merge or drop F.

## D. Unit-of-analysis decision

Use a hybrid unit. Body constructs are scored once per unique body; D is scored once per unique headline–body pair; the headline gets its own short S rating. The independent statistical unit is the content cluster.

| Construct | Annotation unit | Why |
| --- | --- | --- |
| S\_body | Unique normalised body | Body style does not change when a syndicated body gets a new headline. Scoring it once avoids treating copies as independent agreement. |
| S\_head | Unique headline | Headline sensationalism is the main way identical bodies differ. Rating it separately keeps it from being blended invisibly into S\_body. |
| F | Unique normalised body | Framing is carried by the body's selection and emphasis. |
| D | Unique headline–body pair | D is by definition a property of the pair. A body with three headlines yields three D judgements. |
| Analysis (Stage 1 and 2) | Content cluster (shared body) | Copies are not independent. Inference uses cluster-level resampling or cluster-robust errors, and folds never split a cluster. |

**When identical bodies have different headlines \[T\]:** S\_body and F are copied to every member of the cluster. S\_head and D vary by headline. That is exactly the variation D is meant to capture, and it is a natural within-body test of D.

**Stage 2 alignment \[T\]:** the classifier sees headline plus body, so its errors are pair-level. Error analysis uses the pair, with S\_body attached from its cluster.

**\[E\]** Phase 4 already hashed headline+body ("input group") and body ("content cluster"). Reuse those definitions, but verify near-duplicate handling: exact hashes miss lightly edited syndication. **\[U\]** The near-duplicate similarity rule must be fixed and documented before sampling, not tuned afterwards.

## E. Annotation design

At least two independent external annotators, blind to AI labels, veracity labels and each other, score a pre-registered sample. Reliability is computed on their pre-adjudication labels. The researcher cannot serve as a blind annotator on the existing 759 records.

### E1. Roles

- **\[E\]** The researcher authorised AI-assisted scores for all 759 records. Exposure to those scores makes the researcher non-blind on every pilot record.
- **Minimum \[T\]:** two external annotators for the reliability sample. The researcher writes the codebook, trains annotators, adjudicates and audits.
- **Preferred \[T\]:** three annotators on the reliability subset. With ordinal scales and rare upper categories, a third rater stabilises estimates and lets adjudication use majority judgement.
- On new, unseen material (benchmark articles), the researcher may annotate as one of the raters, provided blindness is documented.

### E2. Blindness

| Hidden from annotators | Why |
| --- | --- |
| AI-assisted S/F/D scores and rationales | Anchoring would inflate agreement. |
| Veracity labels (Stage 2 items) | Prevents the annotation contamination named in B3. |
| Other annotators' scores | Required for independence ([Krippendorff](https://sk.sagepub.com/ency/edvol/embed/researchdesign/chpt/krippendorffs-alpha)). |
| Outlet name and URL, where removable | The codebook already forbids inference from publisher. **\[U\]** Removing them changes the reading task; decide explicitly. |

### E3. Procedure

1. **Training round** on items excluded from the reliability sample. Discussion allowed.
2. **Calibration round(s)**, independent, on a fresh small set. Disagreements are reviewed afterwards; the codebook is revised and its version incremented.
3. **Codebook freeze.** Version and date recorded before the reliability round.
4. **Reliability round**, independent, on the pre-registered sample. No codebook changes during the round.
5. **Adjudication** produces analysis labels. Reliability is never recomputed on adjudicated labels.

### E4. Sampling

- The reliability sample must represent the data whose reliability is in question ([Krippendorff](https://sk.sagepub.com/ency/edvol/embed/researchdesign/chpt/krippendorffs-alpha)). Draw content clusters at random within event strata, with known inclusion probabilities.
- **Rare categories:** add a separate enrichment sample targeting likely S ≥ 3 and D ≥ 2 cases. Hidden AI labels may be used only as a sampling variable. Report enriched-sample agreement separately, or weight it back to the population; never pool it silently.
- Exclude calibration items from the reliability sample.

### E5. Metrics and uncertainty

- Krippendorff's α (ordinal metric), per construct, with bootstrap confidence intervals ([Krippendorff, bootstrap algorithm](https://asc.upenn.edu/sites/default/files/2021-03/Algorithm%20for%20Bootstrapping%20a%20Distribution%20of%20Alpha.pdf)).
- Also report per-category agreement, confusion matrices between annotator pairs, and category prevalence. For skewed D, α alone can hide the fact that annotators agree only on the dominant zero category.

### E6. Sample-size rationale (no fixed number)

- Required size depends on three inputs: the smallest acceptable α, the significance level, and the probability of the rarest category. Krippendorff's procedure, as documented in ATLAS.ti, needs at least 139 codings for 4 equally likely codes at α\_min 0.800 and p 0.05 ([ATLAS.ti](https://doc.atlasti.com/ManualWin/ICA/ICASampleSizeAndDecisionRules.html)).
- The pilot categories are far from equally likely: D ≥ 3 is about 0.5% of records. At that prevalence the required sample becomes impractical. That is a quantitative argument for collapsing scales or enriching rare categories, not for a larger random sample.
- **Procedure \[T\]:** estimate category prevalence from the calibration rounds, fix α\_min and the target CI width, then compute or simulate the required number of clusters. Record the calculation before the reliability round.

## F. Codebook v0.4 decision list

Seventeen decisions must be settled before the reliability round. The first is a provenance problem: the approved v0.3 is not the file on disk.

**Provenance**

- [ ] F1. Locate the approved `draft 0.3`. The repository holds `draft-0.2`. If 0.3 cannot be found, v0.4 is built from 0.2 and the gap is documented.
- [ ] F2. Add a `codebook_version` field to every future annotation record.

**Sensationalism**

- [ ] F3. Replace "beyond what the evidence supports" with a text-internal standard (C, S revision).
- [ ] F4. Enumerate the observable markers, and give a real corpus example of each, taken from calibration items only.
- [ ] F5. Decide whether quoted sources count, or only the journalist's voice.
- [ ] F6. Split S\_head from S\_body, or write an explicit weighting rule (an open issue already flagged in the 1 Nov report).
- [ ] F7. Anchor examples for adjacent levels, especially 1 vs 2, where the AI-assisted labels cluster.

**Framing**

- [ ] F8. Choose between Entman-function presence plus one-sidedness and dropping F.
- [ ] F9. If retained: a rule for competing perspectives, and for perspectives voiced by quoted sources vs the outlet.

**Headline–body misalignment**

- [ ] F10. Decide the scale: 0–4, or three collapsed levels.
- [ ] F11. Define "contradicted" vs "unsupported", with paired examples.
- [ ] F12. Rules for question headlines, numbers and rounding, and headlines that depend on body context which is missing from the extraction.

**Cross-cutting**

- [ ] F13. Ban outside knowledge of event truth. Annotators judge presentation, never veracity.
- [ ] F14. Unit rules from section D: annotate per unique body or pair; record the cluster ID.
- [ ] F15. Insufficient-evidence rules: extraction contamination, truncated bodies, live blogs (score the snapshot, record its timestamp), paywalls.
- [ ] F16. Require a rationale plus a highlighted evidence span for every score of 2 or more. Spans make adjudication auditable and give any later automated proxy something to learn from.
- [ ] F17. Remove `reason_score` from the instrument (see I). Decide whether to collect a self-rated confidence score; it was deferred in 0.2.

**\[T\]** Anchor examples must come from calibration items, never from the reliability or Stage 2 samples. Otherwise the instrument is tuned on its own test data.

## G. Data strategy comparison

Run Stage 1 on a stratified subset of the existing corpus, then run a transfer check on a sample of the Stage 2 benchmark. Do not re-annotate all 733 records, and do not collect a new corpus.

| Option | Strengths | Weaknesses | Verdict |
| --- | --- | --- | --- |
| Re-annotate the whole existing corpus | Full human labels for Phase 3 | Large cost; reliability needs a representative sample, not every record; gives no veracity labels, so Stage 2 is no closer | Reject |
| **Stratified subset of the existing corpus** | Text already extracted and QC'd; 9 events allow a per-event reliability check; cheap | Mainstream news, so rare categories are scarce; no veracity labels; researcher is non-blind | **Use for Stage 1** |
| Collect a new corpus | Could target the theory directly | Repeats a full Phase 1 pipeline; still no veracity labels unless fact-checked | Reject |
| Existing corpus for Stage 1, external benchmark for Stage 2 | Separates measurement from hypothesis; benchmark brings veracity labels and a shift | The instrument validated on mainstream news may not transfer to the benchmark's genre | **Use, plus a transfer check** |

**Transfer check \[T\].** The same annotators apply the frozen codebook to a sample of benchmark articles. Reliability and category coverage must pass there too before RQ2a. Validity must hold where the measurement is used: a valid pilot instrument does not guarantee a valid benchmark instrument.

**Benchmark requirements \[T\]:**

- Article-level veracity labels, not source-level labels, which would hand the model a source-style shortcut (B3).
- Full headline and body text; short-claim datasets cannot support D.
- A documented, meaningful shift (time, topic or source). Classifier performance on fake news varies with dataset, evaluation design, events and topics ([Bozarth & Budak, 2020](https://ojs.aaai.org/index.php/ICWSM/article/view/7279)).
- Licensing that permits annotation and redistribution of annotations.

**\[U\]** Which benchmark. I have not verified any candidate's label granularity or licence. Claude Code's next research task should be a verified shortlist.

**\[E\] Novelty note.** Test-time adaptation already exists for rumour and misinformation detection, for example [TARD](https://arxiv.org/abs/2403.17735) and [T2ARD](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.407.pdf). The contribution must be the style-shortcut diagnosis of confident errors, not TTA for misinformation as such. A dedicated literature check for prior style-aware pseudo-label selection is mandatory before Stage 2 is designed.

## H. Validation gates

Every gate is a written decision rule, timestamped (an OSF pre-registration or a dated, committed file) before any reliability data are unblinded. Thresholds come from stated conventions or explicit cost reasoning, never from looking at results.

| Gate | Measure | Decision rule (form) | How the threshold is set beforehand |
| --- | --- | --- | --- |
| G1 Reliability | Krippendorff's α (ordinal) per construct, bootstrap CI | Pass if the CI lower bound ≥ α\_min | Krippendorff's commonly used reference levels are 0.667 (tentative) and 0.800 ([ATLAS.ti summary](https://doc.atlasti.com/ManualWin.v9/ICA/ICASampleSizeAndDecisionRules.html)). **\[U\]** Choose α\_min and justify it by the use: a construct entering a hypothesis test needs more than one used descriptively. |
| G2 Category coverage | Independent clusters per category, after adjudication | Pass if every category needed for P1–P2 has at least the number required by a pre-run power simulation | Simulation from calibration-round prevalence. Otherwise collapse categories, by a rule written before the round. |
| G3 Construct distinctness | Between-construct correlation vs within-construct agreement | Pass if the S–F, S–D and F–D correlations are clearly below each construct's own agreement | Multitrait–multimethod logic. **\[U\]** "Clearly below" needs a numeric margin fixed in advance. |
| G4 Construct validity | Convergent and known-groups checks | S\_head should agree with an independent clickbait or headline-incongruity measure; D with headline–body evidence spans | Directions are pre-stated. No source-based known-groups test, because it would be circular with P4. |
| G5 Duplicates and syndication | Cluster audit | Pass if every record maps to one cluster, no cluster spans folds or annotation batches, and the near-duplicate rule is documented | Binary integrity check. |
| G6 Event generalisation | α per event stratum, and leave-one-event-out reliability | Pass if no event with adequate n has a CI entirely below α\_min | Events with too few clusters are reported as not assessable, not as passing. |
| G7 Transfer | G1 and G2 repeated on the benchmark sample | Same rules as G1 and G2 | The same thresholds, fixed before the pilot results are seen. |

**Stage 1 go/no-go \[T\]:**

- **Go (full):** S and D pass G1–G7. F passes or is dropped.
- **Go (narrowed):** only D, or only S, passes. Stage 2 tests that construct alone, and the thesis scope says so.
- **No-go:** neither S nor D passes. The thesis becomes a measurement study: human reliability of sensationalism and misalignment annotation, compared with the AI-assisted labels. That is a complete, reportable contribution, not a failure.

**\[E\] Carried-over integrity check.** Still open from the audit framework: whether the Phase 4 S eligibility rules were defined after the error review. This does not block Stage 1, but it decides how Phase 4 results may be reported.

## I. Decision on RS

**Drop RS from the thesis scope; record it as future work.** It is not needed to answer RQ2a or RQ2b.

- **\[E\]** RS has no definition, scale or annotation rule in any project file; codebook 0.2 leaves it blank. No data exist.
- **\[T\]** Its only route into the research question would be a claim that weak evidential support causes confident errors. That is a different construct (sourcing and evidence), which would need its own theory, codebook and reliability study. Doing that would roughly double the measurement burden.
- **\[T\]** The same reasoning applies to ABS as a composite. The research question uses constructs separately, so an aggregate score needs a theory of why the parts combine, and none exists. Keep the separate constructs and postpone any composite.
- **\[U\]** Dropping RS and ABS changes the original plan, so it needs supervisor approval.

## J. Minimum viable defensible thesis and feasibility

The minimum defensible thesis has three parts. Each produces a complete result even if the next part fails.

1. **Stage 1 measurement study.** Codebook v0.4, independent human reliability with CIs, and a documented comparison with the AI-assisted labels. Stands alone if Stage 2 never runs.
2. **RQ2a diagnostic on one benchmark with one shift.** Human S/D labels on a stratified sample of low-entropy predictions, plus the pre-registered P1–P4 tests. This answers the original question without any automated S/F/D model.
3. **RQ2b (conditional).** Only if P1 holds and an automated proxy passes a pre-set agreement with human labels. Otherwise it is stated as future work.

### Requirements

| Requirement | Mandatory | Desirable |
| --- | --- | --- |
| Annotators | Two external annotators, blind, trained | A third annotator; a journalism-trained annotator |
| Data | Stratified pilot subset; one benchmark with article-level labels, full text and a documented shift | A second benchmark or a second shift type |
| Tools | An annotation tool with locked AI-label columns and span highlighting; Krippendorff's α with bootstrap; a pre-registration record | Dedicated annotation platform; a disagreement dashboard |
| Compute | One baseline veracity classifier plus entropy-based TTA (Tent or EATA-style) | Several architectures |
| Time | Set from annotation throughput measured in the training round; not estimated here | Buffer for a second calibration round |
| Supervisor decisions | Scope change (RS and ABS dropped); title; annotator funding or recruitment; ethics or consent if annotators are paid participants; benchmark choice; α\_min and the smallest effect of interest | Target venue |

**\[U\]** Annotator recruitment is the critical path. Without at least two blind external annotators, no part of this design can produce a reliability claim.

## K. Next-step roadmap

No implementation starts until step 5 below is committed. Each later stage runs only if the gate before it passes, and every failure branch still ends in a reportable thesis.

&#91;embedded content: Recovery roadmap · 6 stages, 3 gates\]

A failed Stage 1 gate turns the thesis into a measurement study. A failed RQ2a leaves RQ2b as future work.

**Immediate next steps, in order:**

1. **Supervisor meeting \[U\].** Approve the restructured questions, dropping RS and ABS, the title, annotator recruitment and funding, and any ethics requirement.
2. **Claude Code, read-only audits.** Locate codebook `draft 0.3`. Establish the Phase 4 eligibility-vs-error-review timeline. Count content clusters per event for the 733 records. Propose (not apply) a near-duplicate rule.
3. **Claude Code, research task.** A verified benchmark shortlist (label granularity, full text, licence, documented shift) and a prior-work search on style-aware pseudo-label selection.
4. **Codebook v0.4.** Resolve F1–F17, with anchor examples taken from calibration items only.
5. **Pre-registration.** Gates G1–G7, α\_min, the sampling plan, predictions P1–P5 and the smallest effect of interest. Timestamped before any reliability data are seen.
6. **Recruit and train annotators.** Measure throughput in the training round, then set the timeline from it.

## References

**Project files read (D:\\Beyond\_Entropy\_Research, 21 Nov 2026):** `PHASE2_ANNOTATION_CODEBOOK_DRAFT.md`; `Phase2_Final/Beyond_Entropy_Phase2_Calibration_and_Completion_Report_2026-11-01.txt`; `Phase3_Analysis/PHASE3_FINAL_ANALYSIS_REPORT.md` and its frequency and sample-size tables; `models/phase4/S_sentence_embeddings/S_MODEL_COMPARISON_AND_DECISION_REPORT.md`; `data/processed/phase4_reconciliation/PHASE4_S_BASELINE_EVALUATION_PROTOCOL.md`; `research_progress.md`.

**Literature** (bibliographic details checked against publisher or index pages; \[T\] arguments in this document are my interpretation, not the authors' claims):

- Bozarth, L., & Budak, C. (2020). [Toward a better performance evaluation framework for fake news classification](https://ojs.aaai.org/index.php/ICWSM/article/view/7279). *ICWSM*. doi:10.1609/icwsm.v14i1.7279
- Card, D., Boydstun, A. E., Gross, J. H., Resnik, P., & Smith, N. A. (2015). [The Media Frames Corpus](https://aclanthology.org/P15-2072/). *ACL-IJCNLP*. doi:10.3115/v1/P15-2072
- Entman, R. M. (1993). [Framing: Toward clarification of a fractured paradigm](https://doi.org/10.1111/j.1460-2466.1993.tb01304.x). *Journal of Communication*, 43(4), 51–58.
- Geirhos, R., et al. (2020). [Shortcut learning in deep neural networks](https://link.springer.com/article/10.1038/s42256-020-00257-z). *Nature Machine Intelligence*, 2, 665–673.
- Grabe, M. E., Zhou, S., & Barnett, B. (2001). [Explicating sensationalism in television news](https://doi.org/10.1207/s15506878jobem4504_6). *Journal of Broadcasting & Electronic Media*, 45(4), 635–655.
- Hayes, A. F., & Krippendorff, K. (2007). [Answering the call for a standard reliability measure for coding data](https://www.asc.upenn.edu/sites/default/files/2021-03/Answering%20the%20Call%20for%20a%20Standard%20Reliability%20Measure%20for%20Coding%20Data.pdf). *Communication Methods and Measures*.
- Horne, B. D., & Adalı, S. (2017). [This just in: Fake news packs a lot in title…](https://ojs.aaai.org/index.php/ICWSM/article/view/14976). *ICWSM*. doi:10.1609/icwsm.v11i1.14976
- Krippendorff, K. [Bootstrapping distributions for Krippendorff's alpha](https://asc.upenn.edu/sites/default/files/2021-03/Algorithm%20for%20Bootstrapping%20a%20Distribution%20of%20Alpha.pdf) (working paper); sample-size rules as summarised by [ATLAS.ti](https://doc.atlasti.com/ManualWin/ICA/ICASampleSizeAndDecisionRules.html). Primary source to cite in the thesis: Krippendorff, *Content Analysis* (2019), to be checked in the book itself.
- Niu, S., et al. (2022). [Efficient test-time model adaptation without forgetting (EATA)](https://arxiv.org/abs/2204.02610). *ICML*.
- Ovadia, Y., et al. (2019). [Can you trust your model's uncertainty?](https://arxiv.org/abs/1906.02530) *NeurIPS*.
- Rizve, M. N., Duarte, K., Rawat, Y. S., & Shah, M. (2021). [In defense of pseudo-labeling (UPS)](https://arxiv.org/abs/2101.06329v2). *ICLR*.
- Schuster, T., Schuster, R., Shah, D. J., & Barzilay, R. (2020). [The limitations of stylometry for detecting machine-generated fake news](https://aclanthology.org/2020.cl-2.8). *Computational Linguistics*, 46(2), 499–510.
- Tao, X., et al. (2024). [Out-of-distribution rumor detection via test-time adaptation (TARD)](https://arxiv.org/abs/2403.17735). arXiv.
- [Cross-domain rumor detection via test-time adaptation (T2ARD)](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.407.pdf) (2025). *EMNLP*. Author list to be completed from the paper.
- Wang, D., Shelhamer, E., Liu, S., Olshausen, B., & Darrell, T. (2021). [Tent: Fully test-time adaptation by entropy minimization](https://arxiv.org/abs/2006.10726). *ICLR*.
- Yoon, S., et al. (2019). [Detecting incongruity between news headline and body text via a deep hierarchical encoder](https://ojs.aaai.org/index.php/AAAI/article/view/3756). *AAAI*. doi:10.1609/aaai.v33i01.3301791
