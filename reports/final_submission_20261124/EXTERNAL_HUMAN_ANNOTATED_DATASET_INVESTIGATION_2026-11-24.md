# External Human-Annotated Dataset Investigation (2026-11-24)

**Question.** Can a public dataset with individual human judgments replace or supplement the planned human annotation,
or provide external validation, without changing the research question?

**Short answer.** No dataset can replace the planned annotation: none uses the project's constructs or codebook.

One dataset, **Webis-Clickbait-17**, was downloaded and audited at annotation level. It provides a small, legitimate
external criterion check of the ABS headline component. That check was run and found negligible association. The
research question does not need modification.

## 1. Search
**Repository.** The repository references no external human-annotated dataset; a search for Kaggle, Hugging Face,
Zenodo, clickbait, FNC-1, CREDBANK, PHEME, LIAR, NELA and the Media Frames Corpus found nothing.

**Web (24 November 2026).** Searches covered:
- clickbait corpora;
- credibility and veracity datasets with crowd ratings;
- framing corpora;
- headline–body incongruity and stance datasets;
- sensationalism headline datasets;
- misinformation datasets with multiple annotators.

Properties below are marked **verified** only where they were checked in the downloaded files or the official record.
Everything else is as reported in the cited sources.

## 2. Candidates (ranked by methodological compatibility, not size)
| Rank | Dataset | Purpose | Size | Individual annotator labels | Annotators / item | Construct match to S / F / D | Access | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **Webis-Clickbait-17** (Potthast et al., COLING 2018; Zenodo 10.5281/zenodo.5530410) | clickbait strength of news-publisher tweets | 38,517 posts (record); the **2,459-post** labelled release was downloaded | **yes, verified**: `truthJudgments`, 5 values per post; **no annotator IDs** | **5, verified** | partial: related to S_head (curiosity gap, teasing), but the rated unit is the **tweet**, not the article headline; no D or F | CC BY 4.0, **verified**; downloaded | **selected for an external criterion check only** |
| 2 | Media Frames Corpus (Card et al., 2015) | issue framing (15 dimensions) in US news | about 20k articles (later versions; as reported) | yes, as reported (independent annotations kept) | ≥ 2 on a subset, as reported | partial to F, but frame *content* categories, not Entman functions or one-sidedness | annotations on GitHub; article text needs separate retrieval (as reported) | not used: F is secondary and expected to be dropped; text retrieval not feasible now |
| 3 | Credibility Coalition indicators (Zhang et al., 2018) | credibility indicators of news articles | 40 articles | possibly ("View data" link; not verified) | 6 trained annotators, as reported | weak: credibility and reasoning indicators; perhaps relevant to RS | unclear | not used: tiny, not verified, and RS is deferred |
| 4 | FNC-1 / Emergent | headline–body stance | 75,385 pairs, as reported | **no**, a single stance label | not reported per pair | weak to D: stance ≠ misalignment; 72.8 % "unrelated", as reported | public | rejected: aggregated labels only |
| 5 | CREDBANK (Mitra & Gilbert, 2015) | credibility of Twitter events | about 1,049–1,377 events, as reported | yes, a 30-rating vector, as reported | 30, as reported | none: event-level credibility of tweet streams, not article presentation | GitHub, as reported | rejected: unit and construct mismatch |
| 6 | MultiDis; MALINT | article-level disinformation | about 2,000 articles; — | per-round annotations "released" (MultiDis), not verified as per-annotator | 2 + supervisor | veracity, not presentation | not verified | not used: veracity labels belong to Stage 2 |
| 7 | Yoon et al. (2019) incongruity corpus; MediaSpin; SENS-HEAD | headline incongruity; headline-edit bias; sensational headlines | large | **no**: automatically generated or LLM-assisted labels with limited human checks, as reported | — | related to D / S | various | rejected: not individual human judgments |

## 3. Annotation-level audit of Webis-Clickbait-17 (verified)
**Files.**
- `clickbait17-train-170331.zip`, SHA-256 `aea6a8d0…`, downloaded unchanged to
  `data/external/webis_clickbait17/raw_download_20261124/`.
- Only `instances.jsonl` and `truth.jsonl` were extracted (unchanged) to `extracted_jsonl_20261124/`. The 1,623 images
  were not extracted.

**Structure.**
- 2,459 posts.
- Every post has exactly **5** judgments, in {0, 1/3, 2/3, 1}.
- `truthMean` and `truthMedian` reproduce exactly from the judgments (0 mismatches).
- `truthClass`: 762 clickbait, 1,697 not.
- Post IDs match between the two files.
- 2,343 posts have article paragraphs (mean 18.8 paragraphs), and all have `targetTitle`.

**Disagreement.**
- Reconstructable per post (no annotator identity is needed for Krippendorff's α).
- Unanimous posts: **6.0 %**.
- Mean within-post SD: 0.25.
- **α (ordinal, 0–3) = 0.29**; nominal 0.12.

**Limitations of the data.**
- **No annotator IDs:** per-annotator bias and annotator-specific reliability cannot be studied.
- **Crowd workers**, with training as described by the authors, not verified here.
- **Unit and population:** posts date from 2015 to 2017 and come from US publishers; the rated unit is the tweet text.

## 4. Analysis enabled and run (pre-specified; exploratory)
Script: `scripts/phase4_abs/external_clickbait17_check_20261124.py`. Output:
`models/phase4_abs_v1/external_clickbait17_20261124/EXTERNAL_CLICKBAIT17_RESULTS.json`. Sample: 2,343 posts, bootstrap
over posts (1,000 resamples).

| Pre-specified test | Spearman ρ vs human clickbait mean | 95 % CI |
|---|---:|---|
| E1 (primary): ABS C4 headline-device count on the post text | 0.04 | 0.00 – 0.08 |
| E2: C4 on the article headline | 0.01 | −0.03 – 0.05 |
| E3: ABS C1 sensationalism prediction (article headline + body) | 0.09 | 0.05 – 0.13 |
| Context: human–human α (ordinal) | 0.30 | — |

**Reading.**
- The ABS headline-device component shows essentially no association with five-rater human clickbait judgments.
- The sensationalism classifier shows a very small positive association, out of domain.
- Both results agree with the Phase 4 findings (C4 vs AI-assisted S: ρ = 0.007; C1 weak and event-bound).

The low human α (0.30) shows that clickbait-type judgments are hard for crowd raters too. It supports reading the
project's low calibration agreement as a property of the task, at least in part, rather than only of the annotators. It
does not show that the project's codebook is reliable.

## 5. Answers
| Question | Answer |
|---|---|
| Datasets investigated | the 7 groups in §2 (11 named datasets) |
| Downloaded and inspected | Webis-Clickbait-17, labelled release 170331 (2,459 posts) |
| Best candidate | Webis-Clickbait-17: verified individual judgments, 5 per item, open licence, includes article headline and body |
| Why selected | the only verified source of item-level, multi-rater human judgments on a construct adjacent to S_head, with article text available; it implements the project's own gate G4 idea (S_head vs an independent clickbait measure) for the computational proxy |
| Why the others were rejected | aggregated labels only (FNC-1, Yoon et al.); construct or unit mismatch (CREDBANK; MultiDis and MALINT are veracity); size or verification (Credibility Coalition); infeasible text retrieval and a construct mismatch for a secondary construct (Media Frames Corpus) |
| Additional analyses enabled | external criterion association of ABS C4 and C1 (done); in future, the same for any human S_head scores of the project (gate G4); a human-disagreement reference for clickbait-type judgments |
| Can it replace planned human annotation? | **No.** It measures a different construct (clickbait of tweets), on a different unit and population, with a different instrument. It provides no reliability evidence for codebook draft-0.5 and no human labels for the project corpus. It cannot substitute for the reliability round or for ABS validation on S_head, S_body or D |
| Can it test reliability-aware sample selection? | **No.** No sample-selection mechanism has been implemented in the repository (Stage 2 is not built). Its disagreement measures uncertainty about clickbait, not the correctness of veracity pseudo-labels, so it cannot test the entropy hypothesis without changing the research question |
| Methodological consequences of integrating it | it is used only as an external, exploratory criterion check, reported separately and never pooled with project labels; the construct difference (tweet clickbait ≠ headline sensationalism) is stated; no project label or model was changed |
| Does the research question need modification? | **No.** RQ1–RQ4 are unchanged; the result adds one external data point to RQ3 |

## 6. Provenance and attribution
- Potthast, M., et al. (2018). Crowdsourcing a large corpus of clickbait on Twitter. *Proceedings of COLING 2018*,
  1498–1507.
- Data: Webis Clickbait Corpus 2017, Zenodo, doi:10.5281/zenodo.5530410, CC BY 4.0.
- The original archive is preserved unchanged. The preprocessing is recorded in the results JSON.

**Note.** `data/external/` is not excluded by `.gitignore`, so the 148 MB archive will appear as untracked. Do not
commit it; cite the DOI instead.

## Sources consulted
- Zenodo record and API: https://zenodo.org/record/5530410 (title, CC BY 4.0, file list, description)
- https://webis.de/data/webis-clickbait-17
- https://aclanthology.org/C18-1127/
- https://ojs.aaai.org/index.php/ICWSM/article/view/14625 (CREDBANK)
- https://aclanthology.org/P15-2072/ (Media Frames Corpus)
- https://dl.acm.org/doi/fullHtml/10.1145/3184558.3188731 and https://credibilitycoalition.org/research (Credibility Coalition)
- https://arxiv.org/pdf/1806.05180 (FNC-1 retrospective)
- https://ojs.aaai.org/index.php/AAAI/article/view/3756 (Yoon et al., 2019)
- https://arxiv.org/pdf/2412.02271 (MediaSpin)
- https://eprints-gro.gold.ac.uk/38935/2/SENS-HEAD.pdf (SENS-HEAD)
- https://arxiv.org/pdf/2506.06842 (MultiDis, as described in PCoT)
- https://arxiv.org/html/2603.14525 (MALINT)
