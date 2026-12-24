> **PLANNING DOCUMENT — NOT APPROVED FOR EXECUTION.** Supporting audit: complete dataset inventory, compatibility matrix and dataset scoring (Parts 5–7). Written under the earlier no-new-annotation strategy; its strategy is superseded by v1.0/v1.1, its dataset assessment is retained.
> Preserved copy made 2026-11-24 from the planning workspace file `WHOLE_PROJECT_COMPLETION_AND_DATASET_FEASIBILITY_AUDIT_2026-11-24.md` (source SHA-256 `528f964e335d344ee5faa758b1dbd64eb3b619c5899f80dd55a919e972872bb6`). Content below this banner is byte-identical to the source. Do not edit; create a new version instead.

# Beyond Entropy Research — Whole-Project Completion and Dataset Feasibility Audit (2026-11-24)

**Audit and planning only.** No repository file was modified, no dataset was downloaded, no model was trained.

Evidence tags:
- **[F]** verified from file;
- **[C]** verified from code;
- **[D]** verified from data (read-only queries);
- **[X]** verified from existing results;
- **[R]** reported, not independently verified (web sources);
- **[I]** inference;
- **[Rec]** recommendation.

---

## Part 1 — Executive decision

**YES, WITH METHODOLOGICAL RESTRICTIONS. The research can be finished computationally, but not validated.**
- **Can be completed:**
  - Phases 1 and 3 (already completed with limitations);
  - the computational parts of Phases 4–6;
  - several external-benchmark analyses that need no new annotation.
- **Cannot be completed as originally specified:**
  - reliability of the project codebook (Phase 2);
  - human validation of ABS and RS;
  - the Stage 2 diagnostic hypotheses that require *human-measured* S/D (RQ2a, P1–P4).

  **No external dataset can substitute for these**, because none measures the project's constructs with the project's
  instrument on the project's population.
- **Can be added without annotation, with real scientific value:**
  1. A systematic comparison of the AI-assisted labels with the **existing** human annotations (80 units in total).
  2. A behavioural engagement test of headline presentation features on a randomised headline-experiment archive
     (Upworthy). This addresses the roadmap's "engagement regression" question, which the corpus cannot answer.
  3. An optional external check of a pair-based headline–body model against human faithfulness judgments.
  4. An optional feature-level association of the RS features with human argument annotations in news editorials.

  Each would be reported as *external or exploratory evidence*, never as validation of the codebook, ABS or RS.

---

## Part 2 — Repository audit (summary of verified state)
| Item | Finding | Tag |
|---|---|---|
| Corpus | 759 records, 10 events (E004 = 0 records), 419 domains (407 among the 733 eligible), GDELT, anchor + 7 days | [D] [F] |
| Labels | S/F/D 0–4 AI-assisted, researcher-approved; `human_final_*` empty; no codebook_version per record | [D] [F] |
| Engagement and medium variables | **none** in the frozen dataset (column search) | [D] |
| Units | 548 input groups, 517 content clusters; six-event subset 702 records → 486 (event, cluster) units | [X] |
| Human annotation | A1/A2 pilot (draft-0.4, 40 items); A3/A4 Calibration Round 1 (draft-0.5, 40 units, provisional); 27-record single-researcher pass (draft-0.3, Nov 1) | [F] [X] |
| Reliability | A1/A2 α 1.00 / 0.88 / 0.92 (S_head, S_body, D); A3/A4 α 0.25 / 0.28 / 0.10, F1 0.84, F2–F5 ≤ 0.34 | [X] |
| Phase 3 | complete; 95 / 95 numbers verified; S effect not robust to deduplication | [X] |
| Phase 4 | 4 components, no composite; weak; fails leave-one-event-out; event shortcut; C3b structural limit; external clickbait ρ ≤ 0.09 | [X] [C] |
| Phase 5 | 13 features, no score, no construct | [X] [C] |
| Phase 6 | frozen plan; exploratory results; untestable matrix | [X] [F] |
| External data already obtained | Webis-Clickbait-17 release 170331 (2,459 posts × 5 judgments) | [D] |
| Final report | `reports/final_submission_20261124/BEYOND_ENTROPY_FINAL_REPORT_2026-11-24.md` (Stage 1 framing) | [F] |
| Git | HEAD `6cbdadd`, nothing staged; most project work is untracked | [D] |

Files opened in this and the preceding audits are listed in
`HUMAN_DEPENDENCY_AUDIT_AND_DESIGN_2026-11-24.md` (scratchpad) §2 and in the session record. Not opened in this audit:
- the batch-review files;
- codebook Part B;
- `RELIABILITY_STUDY_DESIGN.md`;
- `PRIVATE_key_do_not_share.csv`, deliberately.

---

## Part 3 — Phase 1–6 status reconstruction (proposed; repository statuses unchanged)
| Phase | Original objective | Completed | Outstanding | Proposed status |
|---|---|---|---|---|
| 1 Data | event-based multi-source corpus (README plan: 50–100 events, social and TV) | 10-event pilot, 759 records, QC, freeze, syndication clusters | the 50–100-event plan and the social/TV media were never collected | **COMPLETE WITH LIMITATIONS** (pilot scope) |
| 2 Annotation | codebook; multi-annotator annotation; Krippendorff α (README §18; protocol draft-0.5) | v0 AI-assisted labels; codebook draft-0.5; pilot; Calibration Round 1; review packet; submission closure | review, calibration rounds 2–3, freeze, reliability round, adjudication | **PARTIALLY COMPLETE** (submission scope closed with limitations; protocol 8 / 14) |
| 3 Statistics | S/F/D distributions and differences | complete, plus robustness | supervisor review | **COMPLETE WITH LIMITATIONS** (describes AI labels) |
| 4 ABS | develop and validate the components (+ composite) | 4 components, CV, leave-one-event-out, audits, external clickbait check, validation protocol | human validation; composite (not justified) | **COMPLETE WITH LIMITATIONS** (prototype); validation **BLOCKED** |
| 5 RS | develop and validate RS | 13-feature prototype | construct, labels, validation | **PARTIALLY COMPLETE** (prototype); validation **BLOCKED** |
| 6 Hypotheses | ABS–RS, engagement, cross-medium, held-out, ablation, weights, error, robustness; Stage 2 P1–P5 | the exploratory subset | engagement, cross-medium, weights, P1–P5 | **PARTIALLY COMPLETE**; several items **REQUIRE REASSESSMENT** (Part 13) |

---

## Part 4 — Original research questions and hypotheses (from repository files only)
- **README / research_progress (original plan) [F]:**
  - human annotation and inter-annotator agreement;
  - develop and validate ABS/RS;
  - statistical analysis;
  - a fake-news detection baseline;
  - entropy-based sample selection;
  - reliability-aware sample selection;
  - test-time adaptation;
  - ablation and robustness;
  - final evaluation.

  The plan cautions: "Do not present ABS/RS performance … as established findings."
- **13 Nov roadmap, Phase 6 table [F] (via `PROJECT_ROADMAP_AUDIT…`):**
  - ABS–RS relationship;
  - engagement regression;
  - cross-medium analysis;
  - held-out generalisation;
  - ablation;
  - weight sensitivity;
  - error analysis;
  - robustness.
- **Recovery Research Design [F]:**
  - Measurement question: can S, F and D be applied reliably and distinctly by blind annotators?
  - RQ2a: are human-measured S/F/D associated with pseudo-label error among low-entropy predictions?
  - RQ2b: does S/F/D-informed selection improve test-time adaptation?
  - Predictions P1–P5.
  - Gates G1–G7.
- **Final report RQ1–RQ4 [F]:** the Stage 1 operationalisation of the above.

---

## Part 5 — Complete dataset inventory
Existing:
- **[D]** The project corpus (759 / 733).
- **[D]** A1/A2 (40), A3/A4 (40).
- **[D]** Webis-Clickbait-17 release 170331.

External candidates (the earlier 11 + 9 new):

| Dataset | Source | Size | Unit | Annotation | Individual labels | Annotator IDs | Agreement | Text | Licence | Access | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Webis-Clickbait-17 | Potthast et al. 2018; Zenodo 10.5281/zenodo.5530410 | 38,517 (2,459 downloaded) | tweet + linked article | crowd, 5 per post | yes | no | α 0.29 (computed) | post, headline, paragraphs | CC BY 4.0 | yes | [D] |
| **Upworthy Research Archive** | Matias et al., *Scientific Data* 2021 | 32,487 experiments, 150,817 arms | headline package (headline, subhead, summary) | **behavioural** (randomised A/B: impressions, clicks) | n/a | n/a | n/a | headline variants only | code/documentation CC BY 4.0; data licence UNKNOWN — NOT VERIFIED (OSF says "through an agreement") | OSF (exploratory 22,666 packages; confirmatory 105,551) | [R] |
| UCI News Popularity in Multiple Social Media Platforms | Moniz & Torgo 2018; doi 10.24432/C5H029 | ~93,239 | news item (title, headline/summary; 4 topics) | **behavioural counts** (Facebook shares, Google+, LinkedIn) | n/a | n/a | n/a | title + short headline (meaning of the two fields differs by source) | CC BY 4.0 | UCI / Hugging Face | [R] |
| BuzzFeed-Webis Fake News Corpus 2016 | Potthast et al. 2018; Zenodo 1239675 | 1,627 articles, 9 publishers | Facebook post + article | journalist veracity ratings (true / mix / false / n/a) | single label | no | UNKNOWN — NOT VERIFIED | articles archived | UNKNOWN — NOT VERIFIED | Zenodo | [R] |
| BuzzFace | Santia & Williams 2018 (ICWSM) | 2,263 articles | article + Facebook comments/reactions | BuzzFeed veracity + engagement | single | no | — | yes, as reported | UNKNOWN | UNKNOWN | [R] |
| Gun Violence Frame Corpus (GVFC) | Liu et al., CoNLL 2019 | ~3,000 headlines (sizes vary by source) | headline | expert coders, 9 frames | UNKNOWN — NOT VERIFIED | UNKNOWN | extension reports α 0.64–0.88 for other variables | headlines | UNKNOWN | public, as reported | [R] |
| SemEval-2023 Task 3 | Piskorski et al. 2023 | multilingual articles | article (frames), paragraph (persuasion) | annotated, 14 frames (MFC-based) | UNKNOWN | UNKNOWN | UNKNOWN | full articles | UNKNOWN (task data page) | registration, as reported | [R] |
| Media Frames Corpus | Card et al. 2015 | ~20k articles (later versions) | article / spans | trained annotators | yes (as reported) | as reported | reported | needs retrieval | UNKNOWN | GitHub + retrieval | [R] |
| XSum faithfulness annotations | Maynez et al., ACL 2020 | 500 docs × 5 systems; 11,185 faithfulness judgments | document–summary pair | crowd, 3 per pair | yes (as reported) | UNKNOWN | UNKNOWN | BBC article + generated summary | UNKNOWN — NOT VERIFIED | GitHub / Hugging Face | [R] |
| IBM-ArgQ-Rank-30kArgs | Gretz et al., AAAI 2020 | 30,497 arguments | single argument sentence | crowd, 10 per argument | aggregated scores | no | reported in paper | short arguments (not news) | CC BY 3.0 | Hugging Face | [R] |
| Webis-Editorials-16 | Al-Khatib et al., COLING 2016 | 300 editorials, 14,313 units | argumentative unit in editorial | 3 professional annotators | UNKNOWN (likely adjudicated) | UNKNOWN | Fleiss κ 0.56 | full editorials (Al Jazeera, Fox News, Guardian) | UNKNOWN | Zenodo | [R] |
| Media Frames Corpus, Credibility Coalition, FNC-1, CREDBANK, MultiDis, MALINT, Yoon et al., MediaSpin, SENS-HEAD | (earlier investigation) | — | — | — | — | — | — | — | — | — | [F] (earlier report) |

---

## Part 6 — Dataset-to-construct compatibility matrix
| Dataset | S | F | D | F1–F5 | ABS | RS | Engagement | Phase 6 |
|---|---|---|---|---|---|---|---|---|
| Webis-Clickbait-17 | MODERATE (S_head-adjacent; tweet unit) | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | MODERATE (C1/C4 external check; done) | INCOMPATIBLE | LOW (no clicks) | LOW |
| Upworthy Archive | LOW (no sensationalism labels) | INCOMPATIBLE | INCOMPATIBLE (no body) | INCOMPATIBLE | MODERATE for C4 (headline formatting → clicks) only | INCOMPATIBLE | **HIGH** (randomised clicks per headline) | **HIGH** for the engagement question, as a separate study |
| UCI News Popularity | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | LOW–MODERATE (C4 on titles) | INCOMPATIBLE | MODERATE (observational shares; 4 topics) | MODERATE (secondary engagement replication) |
| BuzzFeed-Webis 2016 | INCOMPATIBLE (no S labels) | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | LOW (distribution of ABS outputs by veracity, descriptive) | LOW | UNKNOWN (engagement in the release not verified) | MODERATE as a **Stage 2 benchmark candidate** (article-level veracity, full text), but small and no documented shift |
| GVFC | INCOMPATIBLE | LOW (issue frames, not Entman functions) | INCOMPATIBLE | LOW | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | contextual |
| SemEval-2023 T3 | LOW (persuasion techniques overlap with S devices) | LOW (14 issue frames ≠ F1–F5) | INCOMPATIBLE | LOW | LOW | INCOMPATIBLE | INCOMPATIBLE | contextual |
| Media Frames Corpus | INCOMPATIBLE | LOW | INCOMPATIBLE | LOW | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | contextual |
| XSum faithfulness | INCOMPATIBLE | INCOMPATIBLE | LOW–MODERATE (summary unfaithfulness ≈ "unsupported" headline claims; generated summaries, not editorial headlines) | INCOMPATIBLE | LOW–MODERATE for a **new** pair-based D model only | INCOMPATIBLE | INCOMPATIBLE | contextual |
| IBM-ArgQ-30k | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | LOW (argument quality of isolated sentences, not news reasoning) | INCOMPATIBLE | INCOMPATIBLE |
| Webis-Editorials-16 | INCOMPATIBLE | LOW | INCOMPATIBLE | LOW | INCOMPATIBLE | **MODERATE** (argumentative-unit structure in news editorials; feature-level association only) | INCOMPATIBLE | exploratory |
| FNC-1 / Emergent | INCOMPATIBLE | INCOMPATIBLE | LOW (stance ≠ misalignment; aggregated labels) | INCOMPATIBLE | LOW | INCOMPATIBLE | INCOMPATIBLE | contextual |
| CREDBANK, MultiDis, MALINT | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | INCOMPATIBLE | LOW | INCOMPATIBLE | Stage 2 context only |
| Yoon et al., MediaSpin, SENS-HEAD | LOW (not individual human labels) | — | LOW | — | LOW | — | — | contextual |

Reasons:
- **No dataset reaches HIGH for S, F, D or F1–F5.** Each differs in construct or unit (tweet clickbait, issue frames,
  generated summaries).
- **Upworthy is HIGH only for engagement**, because it provides randomised behavioural outcomes for alternative
  headlines of the same story. This is the strongest causal design available for "presentation → attention".

---

## Part 7 — Dataset recommendations
Scoring (0–3 per dimension):
- construct compatibility is weighted **×3**;
- evaluation usefulness and label quality **×2**;
- text availability, licensing/access, leakage risk and reproducibility **×1**;
- **size is not scored**, and is used only as a minimum-viability check.

| Priority | Dataset | Score / 30 | Role |
|---|---|---|---|
| **P1** | Existing A3/A4 and A1/A2 human annotations (internal) | 24 | AI-label vs human comparison (Phase 2/3 bounding) |
| **P1** | Upworthy Research Archive | 22 (licence to confirm) | separate engagement study (Phase 6 engagement question; C4 claim) |
| P2 | Webis-Clickbait-17 (already used) | 18 | external S_head-adjacent check: done; reuse only for a pre-specified headline-only C1 variant if implemented |
| P2 | XSum faithfulness | 15 | external benchmark for a *new* pair-based D model (optional) |
| P2 | Webis-Editorials-16 | 14 | RS feature association with human argument structure (optional) |
| P3 | UCI News Popularity | 13 | secondary, observational engagement replication |
| P3 | BuzzFeed-Webis 2016 | 12 | Stage 2 benchmark candidate (future); descriptive ABS-by-veracity |
| REJECT | GVFC, SemEval-2023 T3, MFC (for F1–F5), IBM-ArgQ, FNC-1, CREDBANK, MultiDis, MALINT, Yoon, MediaSpin, SENS-HEAD | ≤ 10 | construct mismatch or no individual human labels |

**Earlier rejections reconsidered:** none is reversed. The Media Frames Corpus remains incompatible with F1–F5 (issue
frames, not framing functions). FNC-1 remains incompatible with D (stance).

---

## Part 8 — Phase 1 completion strategy
- **The corpus is adequate for a Stage 1 pilot:**
  - all records are accessible and text is present for every eligible record [C: `load_records` refuses otherwise];
  - headlines are present;
  - event IDs are consistent;
  - exclusions are documented;
  - syndication is clustered.
- **E004 (0 records)** is documented and does not affect the analyses.
- **[Rec]** Preserve the corpus. Do not expand it. External datasets are separate datasets and must never be merged
  into the corpus.
- **Not completable:** the social/TV media and the 50–100 events of the original plan. They are recorded as future
  scope.

## Part 9 — Phase 2 strategy without new annotation
- **What remains defensible:**
  - the pilot agreement (with its caveats);
  - the failed first calibration (provisional);
  - the disagreement patterns;
  - the codebook as an operationally specified, uncalibrated instrument.
- **Not defensible:** codebook reliability, construct validity, or human-validated labels. No external dataset can
  establish them.
- **[Rec] Add one analysis (no annotation): an AI-label vs human comparison.**
  - Calibration units: v0 S vs A3 and A4 S_body/S_head separately; v0 D vs D (with the DP-D1 descriptive mapping).
  - Pilot units: only if you authorise the use of the private key for the item-to-record mapping.
  - Report Spearman, confusion tables and exact agreement after mapping, descriptively, never pooled across codebooks.

  This is the only legitimate way to say anything about how the AI-assisted labels relate to human judgment.
- **Final treatment:** "Phase 2 closed for submission with limitations; protocol 8 / 14; reliability not established."

## Part 10 — Phase 3 strategy
- **Sufficient.** Already done:
  - deduplication;
  - cluster and domain bootstrap CIs;
  - leave-one-domain-out;
  - the quality-caveat sensitivity check;
  - Holm correction.
- **Not recommended:**
  - additional tests (redundant);
  - a source-adjusted model (sparse overlap; impossible);
  - an exclusion sensitivity analysis (excluded records have no scores; impossible).
- **The only addition with value** is the Part 9 comparison, which bounds what Phase 3 says about the constructs.
  **Preserve the results.**

## Part 11 — Phase 4 ABS strategy (component by component)
| Component | State | External option | Feasible now | Final claim |
|---|---|---|---|---|
| C1 Sensationalism (TF-IDF + LR on AI S) | weak; event shortcut; external clickbait ρ 0.09 | Clickbait-17 (done) | optional: a pre-specified headline-only variant tested on Clickbait-17, reported regardless of outcome | exploratory proxy of the AI S labels; no human validity |
| C2 Framing intensity | construct withdrawn | none compatible | none | report as a withdrawn construct |
| C3 Distortion (C3a similarity; C3b classifier) | C3a AUC ≈ 0.5; C3b cannot model the pair | XSum faithfulness for a **new** pair-based model (e.g. NLI-style headline-vs-body entailment) | **amendment needed** (a new component, pre-specified); evaluation on XSum = external faithfulness benchmark, *not* project-D validation | current C3 is invalid for D; a new pair model would be "benchmarked against external faithfulness judgments" |
| C4 Formatting | rare features; ρ ≈ 0 with S and with clickbait | **Upworthy A/B clicks** (within-test randomised headline variants) | yes (separate study) | "engagement-oriented formatting is / is not associated with click-through in randomised headline tests" |

- **Composite ABS: NOT justified.**
  - The components measure different constructs, and C2 and C3b are invalid or withdrawn.
  - The only behavioural target (Upworthy clicks) exists for headlines only and covers a different population. Weights
    regressed on it would define an *engagement* score, not an attention-bias measure.
  - Weights regressed on the AI S labels would be circular.
- **Weight sensitivity** therefore stays N/A.
- **Leakage controls for any new evaluation:**
  - group by experiment (Upworthy) or by document (XSum);
  - never train on the external evaluation set;
  - pre-specify metrics.

## Part 12 — Phase 5 RS strategy
- **Defensible outcome: "RS exploratory feature prototype"**, optionally **"RS features benchmarked against external
  argument-structure annotations"**: Spearman between RS feature rates and the human argumentative-unit proportions
  per editorial in Webis-Editorials-16 (300 editorials).
- **What that shows:** whether the features track human-identified argument structure in a related genre.
- **What it does not show:** reasoning quality.
- **Rejected options:**
  - IBM-ArgQ: isolated arguments, a different construct;
  - credibility and veracity datasets: factuality is not reasoning.
- **No RS score**, no supervised RS without labels, no artificial labels.

## Part 13 — Phase 6 hypothesis strategy
| Hypothesis | Required variables | Available? | Existing result | Feasible without annotation | Test | Final claim |
|---|---|---|---|---|---|---|
| ABS–RS relationship | ABS, RS | yes | 17 / 66 stable, max \|ρ\| 0.30 | done | Spearman + cluster CI | exploratory association between unvalidated proxies |
| Engagement regression | engagement outcome | **not in corpus** [D] | none | **yes, as a separate external study** (Upworthy): within-experiment mixed or conditional logit of clicks on headline features | conditional logit / paired comparison within tests; pre-registered | "in randomised headline tests from one publisher (2013–15), feature X is / is not associated with CTR"; **not** transferable to the corpus |
| Cross-medium | medium variable | no [D] | none | **no compatible data** | — | NOT TESTABLE in this project |
| Held-out generalisation | new events / datasets | leave-one-event-out done; Clickbait-17 done | fails / ≈ 0 | further external tests possible (XSum for a new D model) | — | ABS does not generalise; restricted claim |
| Ablation | — | input ablation done | body carries the signal | done | — | report |
| Weight sensitivity | composite | no composite | — | N/A | — | not applicable (no justified composite) |
| Error analysis | — | done | regression to the middle | done | — | report |
| Robustness | — | done | — | done | — | report |
| Stage 2 RQ2a / P1–P4 | human S/D + veracity classifier + shift | no | — | **not testable as specified** (needs human-measured S/D); an exploratory proxy version on BuzzFeed-Webis would be heavily confounded and small | — | NOT TESTABLE; future work |
| Stage 2 RQ2b / P5 | validated proxy + TTA | no | — | no | — | NOT TESTABLE |

## Part 14 — Shared dataset architecture
| Dataset | Phase | Role | Label / input | Training? | Validation? | Independence concern |
|---|---|---|---|---|---|---|
| Project corpus | 3, 4, 5, 6 | analysis and training | AI S/F/D; text | yes (ABS CV) | internal only | AI labels are the targets: no independent validation |
| A3/A4, A1/A2 | 2, 3, 4 | human reference (descriptive) | human scores | **never** | descriptive comparison | single round, provisional; A3/A4 calibration units are excluded from ABS validation by gate G2, so comparisons are descriptive only |
| Clickbait-17 | 4 | external benchmark | 5-rater mean | **no** | yes (done) | reuse only for pre-specified tests; no tuning on it |
| Upworthy | 6 | separate engagement study | clicks / impressions | features only (no learned model), or train on the exploratory split and test on the confirmatory split | confirmatory split | **the archive's exploratory/confirmatory split must be respected**: develop on exploratory, test once on confirmatory |
| XSum faithfulness | 4 | external benchmark for a new D model | faithfulness judgments | **no** (a pretrained NLI model, zero-shot) | yes | must not tune on XSum; generated summaries ≠ headlines |
| Webis-Editorials-16 | 5 | external feature association | argument-unit labels | no | association only | — |

## Part 15 — Validation strategy (what each can establish)
| Evidence | Can establish | Cannot establish |
|---|---|---|
| Existing human annotations vs AI labels | how far the AI labels match two-person human judgments on 40 + 40 units | that the AI labels are valid |
| External human benchmarks | whether a proxy tracks a *related* human construct elsewhere | validity for the project construct or codebook |
| Cross-dataset evaluation | transfer and robustness of a proxy | measurement validity |
| Held-out evaluation | generalisation within a design | construct validity |
| Robustness / sensitivity | stability of findings | correctness of labels |
| Randomised behavioural data (Upworthy) | an association with clicks, causally interpretable within tests for the headline as a whole | which feature caused the effect; transfer to the corpus |

## Part 16 — Claims that must be restricted
- "Reliable", "validated", "human-annotated corpus", "ABS measures attention bias", "RS measures reasoning",
  "presentation predicts engagement in our corpus", "cross-medium differences", "entropy misses errors that S/D
  catch": all are **UNSUPPORTED or NOT TESTABLE**.
- Retained, with wording:
  - "AI-assisted labels show …";
  - "proxies reproduce AI labels weakly and fail across events";
  - "external clickbait judgments: negligible association";
  - (if run) "in randomised headline experiments …".

## Part 17 — Workload estimates
The basis is the measured run times of the existing scripts (Phase 3 robustness 8 min, the ABS pipeline about 5 min,
the external check about 1 min) plus typical acquisition and documentation effort.

| Task | Min h | Likely h | Max h | Difficulty | One researcher? |
|---|---:|---:|---:|---|---|
| WP-A AI-label vs human comparison (calibration units; pilot if key authorised) | 2 | 4 | 6 | low | yes |
| WP-B Upworthy acquisition, licence check, audit | 2 | 4 | 8 | medium (licence/access) | yes |
| WP-C Upworthy pre-registered engagement analysis (C4 + headline features; within-test models) | 4 | 8 | 14 | medium | yes |
| WP-D pair-based D model (zero-shot NLI) + XSum benchmark + corpus descriptives | 6 | 12 | 20 | medium–high (model download, compute on CPU) | yes |
| WP-E Webis-Editorials-16 RS feature association | 3 | 5 | 8 | low–medium | yes |
| WP-F report revision (new §§, limitations, references) | 3 | 5 | 8 | low | yes |
| WP-G reproducibility and final audit | 2 | 3 | 5 | low | yes |
| **Total (A–G)** | **22** | **41** | **69** | | |
| Minimal path (A + B + C + F + G) | 13 | 24 | 41 | | |

## Part 18 — Risks and methodological problems
1. **Construct substitution:** external labels quietly standing in for project constructs. Mitigation: a separate
   "external evidence" section, with the construct difference stated each time.
2. **Upworthy:**
   - the data licence is not verified;
   - one publisher, 2013–15, viral-oriented;
   - headline packages also vary images and summaries; isolate headline-only variation where possible;
   - multiple comparisons, so pre-register the features.
3. **XSum:** generated summaries differ from editorial headlines, so a good benchmark score does not validate D.
4. **Using AI labels for any "validation"** is circular. It is forbidden.
5. **Forking paths** in new external analyses. Freeze the plans (hash) before running, as with Phase 6.
6. **Time:** the full set A–G exceeds a short deadline. Choose the minimal path.

## Part 19 — Revised completion roadmap
| WP | Phase | Objective | Depends on | Acceptance criterion | Est. h | Priority |
|---|---|---|---|---|---|---|
| WP-A | 2/3 | AI-label vs human comparison on the existing annotations | (key authorisation for the pilot part) | pre-specified tables; no pooling across codebooks; all units listed | 4 | **1** |
| WP-B | 6 | Upworthy licence and data audit | licence confirmation | licence verified; schema and split documented | 4 | 2 |
| WP-C | 6 | engagement study, pre-registered | WP-B; plan frozen | confirmatory-split results reported in full | 8 | 2 |
| WP-D | 4 | pair-based D model + XSum benchmark | approval of the amendment; model availability | pre-specified AUC / ρ with CIs; reported regardless of outcome | 12 | 3 |
| WP-E | 5 | RS feature association with editorial argument units | data access | pre-specified ρ with CIs | 5 | 3 |
| WP-F | all | report revision | A, C (± D, E) | every new number traceable; claims per Part 16 | 5 | 1 |
| WP-G | all | reproducibility and submission audit | F | reruns identical; integrity checks pass | 3 | 1 |

## Part 20 — Recommended immediate next task (one)
**WP-A: a descriptive comparison of the AI-assisted S and D labels with the existing human annotations.**
- **Scope:** the 40 Calibration Round 1 units (A3 and A4 separately), plus the 40 pilot units if you authorise the
  item-to-record mapping through the private key.
- **Method:** a short plan, frozen first; Spearman, confusion tables, and exact agreement after the documented
  descriptive scale mapping; every unit listed; nothing pooled across codebooks.
- **Why first:**
  - it is the only no-annotation analysis that speaks to the central limitation of Phases 3–6 (unknown human meaning
    of the AI labels);
  - it uses data already in the repository;
  - it takes about 4 hours.

Not started. Awaiting approval, and a decision on whether the private key may be used for the pilot mapping.

---

### Sources (web, consulted 2026-11-24)
- Upworthy Research Archive: https://www.nature.com/articles/s41597-021-00934-7 ; https://osf.io/jd64p/wiki ; https://upworthy.natematias.com/about-the-archive
- BuzzFeed-Webis Fake News Corpus 2016: https://zenodo.org/records/1239675 ; BuzzFace: https://ojs.aaai.org/index.php/ICWSM/article/view/14985
- GVFC: https://aclanthology.org/K19-1047/ ; https://arxiv.org/pdf/2406.17213
- SemEval-2023 Task 3: https://aclanthology.org/2023.semeval-1.317 ; https://propaganda.math.unipd.it/semeval2023task3
- IBM-ArgQ-Rank-30k: https://huggingface.co/datasets/ibm/argument_quality_ranking_30k ; https://ojs.aaai.org/index.php/AAAI/article/view/6285
- UCI News Popularity: https://archive.ics.uci.edu/dataset/432/news+popularity+in+multiple+social+media+platforms ; https://huggingface.co/datasets/newspop
- XSum faithfulness: https://aclanthology.org/2020.acl-main.173 ; https://huggingface.co/datasets/xsum_factuality
- Webis-Editorials-16: https://webis.de/data/webis-editorials-16 ; https://aclanthology.org/C16-1324/
- Earlier investigation sources: `reports/final_submission_20261124/EXTERNAL_HUMAN_ANNOTATED_DATASET_INVESTIGATION_2026-11-24.md`
