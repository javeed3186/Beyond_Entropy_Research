# Paper A: Week 1 Claims Sheet (2026-11-27)

**Purpose:** list every candidate claim for Paper A with its exact provenance and status. Paper A targets ICWSM 2027
(15 Jan 2027 round) as a working target (AM1 r6 §I.1).

**How this sheet was made:**
- **Read-only** analysis of existing saved outputs: no recomputation, no new analysis, no network access.
- Counts marked "(count verified)" were checked by **counting rows** of the named saved file. No statistic was
  recalculated.

**Status legend:**
- **READY:** traceable to its saved source; statistic identified; unit and denominator clear; interpretation
  supported as worded. **READY does not mean inferentially supported or publication-ready.**
- **NEEDS CI:** no saved interval supports the claim.
- **NEEDS SENSITIVITY:** depends on one arbitrary choice (for example a single random draw) with no saved
  sensitivity check.
- **NEEDS RESOLUTION:** the sources disagree, or the comparison is not like-for-like.
- **UNVERIFIABLE:** the provenance cannot be checked directly.
- **UNSUPPORTED:** no saved evidence for the wording.

**Effect-size statistic:** **η²_H = (H − k + 1)/(n − k)**, k = number of events (AM1 C-9). Where a file labels it
`epsilon_squared`, the label is a misnomer; see discrepancy D1.

**Direction words:** a change is called an increase or decrease only if a saved CI supports it. Otherwise this sheet
uses "changes little" or "does not decline", and the claim is marked NEEDS CI.

---

## Key source files (SHA-256)

| Short name | Path | SHA-256 |
|---|---|---|
| **T06** | `reports/project_report_20261124/tables/T06_v1_event_effects_dedup.csv` | `a30e476b533a3107e639e8fa5c8e71d8f4f24bcc87d511f2a3861942a64d7e85` |
| **MAIN** | `reports/final_evidence/task3_phase3_dedup_sensitivity/MAIN_TABLE_dedup_sensitivity.csv` | `63d90ff0db3f3fccd1b90c8493af8f0ea87b376cef516cdbdd63e8e687d9df36` |
| **DMETA** | `reports/final_evidence/task3_phase3_dedup_sensitivity/RUN_METADATA.json` | `a54776667b3d5913d84a8e6778b2f7789027f24582adcb791c76ebbf92b0f605` |
| **R1R2** | `reports/final_evidence/phase3_audit_20261123/R1_R2_omnibus_effect_sizes_and_CIs.csv` | `1137d4cc2596f79814a6138a71badb827ac4e08492d0cd818ad95a7d05dfd5dd` |
| **T15** (= report Table 19) | `reports/project_report_20261124/tables/T15_v1_rs_event_tests.csv` | `e74a9c33bfbdf629c0684b4bc244559892a443fdd22799efdb7a877a81d14134` |
| **RSF** | `models/phase5_rs_v1/run_20261123/rs_features.csv` | `ab698f4f1be9c97c10603e7d7a816749c969a29e7d1e8f69554a95476e09cd53` |
| **AMAN** | `reports/project_report_20261124/ASSET_MANIFEST.json` (facts) | `3ec3475f50c47293713cf9c470c1bbc75436a94d338e2d7fa135afb65c380e7c` |
| **V1DS** | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` | `3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7` |
| **GREQ** | `data/raw/v2_phase1_gdelt_audit_20261124/REQUEST_LOG.json` | `efaa9966b98aab1d4fb523707ff37ebb502d46e9f9b4087164513b4433e675ff` |
| **GSUM** | `reports/v2_execution/gdelt_completeness_summary_20261124/T1_SUMMARY_NOTES.md` | `a08f8c04750b415e5efe3f882ed3e22037210ef41d8961d71e75f7f65bdfaed5` |
| **GREC** | `reports/v2_execution/gdelt_rate_limit_recovery_20261124/RECOVERY_SUMMARY.json` | `8634391babb7d45baaa522af95983d64728e45ee3e4e0935cd5a560481f7d9c3` |
| **GRLOG** | `reports/v2_execution/gdelt_rate_limit_recovery_20261124/RECOVERY_LOG.csv` | `2304aac0d05057076e1252c5a89c6cc3044e602f89c4f9ab92cfa546fc78b6b1` |
| **T20** (= report Table 7) | `reports/project_report_20261124/tables/T20_v2_source_volume_comparison.csv` | `d748e98c9d8b8aaa4347d8ab6e778a07235039f3c8219b38d38d7b37c42a14dc` |
| **T23** | `reports/project_report_20261124/tables/T23_v2_interim_discovery_by_event.csv` | `4ebd03f6009e3846eba9a6eff171e8b8e7d5f48d52ff7cfdb425fe1d771c81de` |
| **T2R** | `reports/v2_execution/mediacloud_feasibility_20261124/V2_P1_T2_MEDIACLOUD_FEASIBILITY_REPORT_20261124.md` | `8f46891192f3237db7f91abddf5004043052039074b237d6f02b51a0257fb08a` |
| **T3R** | `reports/v2_execution/acquisition_validation_t3_20261124/V2_P1_T3_ACQUISITION_WORKFLOW_VALIDATION_REPORT_20261124.md` | `f3b0a4548dbf09354402d7ddcffd2a1c36b7a3037fbcaffd7f2ebeea0f651436` |
| **B33** | `reports/post_fallback_qc_20261124/FULL_REGISTRY_QC_after_corrections_B33.json` | `43d568dc91ae1994859053be62bc56f1e7f10a13851a2fc75d66cdcda5d92fc7` |

## Producing scripts (SHA-256)

| Script | SHA-256 | Relevant lines |
|---|---|---|
| `scripts/phase3_dedup_sensitivity_20261122.py` | `821ed95380d333db0e93ce3eb4144b35b15c7c8eb40bb6ad372214c715ac62f1` | line 64: η²_H (column `epsilon_squared`); 77: analysis A (records); 79–86: analysis B (one record per (event, cluster), `default_rng(20261122)`); 88–89: analysis C (cluster means); 113: MAIN written |
| `scripts/reconcile_phase4_labels.py` | `2c70a537ecdb0d3133c196dc9cfa2d4a5f8177632232c868c765782ed48256ba` | line 19: `normalize` (lowercase + collapse whitespace); 23: `digest` (SHA-256); 151–153: `content_cluster_id` = "C_" + sha256(normalised body)[:16]; 155–160: `input_group_id` = "I_" + sha256(normalised title + "\n" + normalised body)[:16] |
| `scripts/phase5_rs/run_phase5_rs.py` | `7cd37ffec38cfa003dc0c71a36ff0ceff533cec4835fbc40fbf5d727eee3cfd7` | lines 28–33: one RS unit per `input_group_id`; features from the representative record's body; RSF written |
| `scripts/report_20261124/build_report_assets.py` | `478fa4cf63a54d051c0619053f73bcb91b94f1c5d4a9ca008f29e3db028902c3` | line 73: `eta2_h`; 313: events with ≥ 20 input groups; 317–326: event tests; Holm over the 10 features per unit set (column named `p_holm_11`, see D2); 330: one per content cluster = `rs.sample(frac=1, random_state=20261124).drop_duplicates(["event_id","content_cluster_id"])`; 157: T06; 333: T15 |
| `scripts/phase3_verification_and_robustness_20261123.py` | `7a55f5ace698e1fc57ea6edc6eb7bccdc6e8b73331a5650b7565075b04da5a7b` | lines 11–14: R2 event-stratified cluster bootstrap, B = 2000, seed 20261122, resampling (a) content clusters, (b) media domains; 52–57: η²_H and ε²_H |
| `scripts/v2_phase1/gdelt_completeness_audit_20261124.py` | `b8cfc4ebe9e1e9fea0b680ef44e0b028a509ac6851eef8ac979ffb714e105903` | line 28: `SPACING, RETRIES = 30, 2`; 41–42: wait 2 × 30 s after an HTTP 429, up to 2 retries; 47: 30 s between queries |
| `scripts/v2_phase1/gdelt_rate_limit_recovery_20261124.py` | `8a50fc8b64d5c429890f79ebc10a3ad72a0ba9795ea959506c896ceec1f99ad7` | lines 10–11, 29–31: strictly sequential; `GAP_SECONDS = 65`; one attempt per query; no automatic retry; Retry-After honoured up to 900 s; timeout 60 s |

---

## A. Deduplication contrast (V1; 6 events: E001, E002, E005, E006, E008, E009)

**Units:**
- **S/F/D:** "all records" = eligible V1 records. "One record per cluster" = analysis B (one seeded-random record per
  (event, content cluster)). "Cluster means" = analysis C.
- **RS:** "input groups" = unique normalised headline + body. "One per content cluster" = one seeded-random input
  group per (event, content cluster).
- **Content cluster** = identical normalised body (B.1).

**Labels:** S, F, D are **AI-assisted labels**; the RS features are **automatic, label-free text features** (§D).

| # | Claim | Exact numbers | Source + SHA-256 | Script + line | Statistic | n, unit, denominator | Events | CI in saved output? | Correct resampling unit (if a CI is needed) | What it does NOT show | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | The S (sensationalism) event effect is much smaller after counting each identical body once | records 0.2319 (n 702; 9/15 pairs Holm-significant) → one per cluster 0.0435 (n 486; 2/15); cluster means 0.0430 | T06 / MAIN (rows S A, B, C) | dedup script lines 64, 77–89 | η²_H | 702 eligible records → 486 (event, cluster) units | 6 | **Partly.** All-records only: η²_H 95% CI (content-cluster bootstrap) 0.0459–0.4592; (domain bootstrap) 0.1756–0.3068 (R1R2). **No CI for analysis B or C, and none for the change** | **Unresolved:** a paired bootstrap of the change, resampling **content clusters within events** (and/or **media domains**); whether to also resample the analysis-B representative draw; events fixed (6), not resampled | not a causal effect of syndication; not human-label evidence (AI-assisted S); not a test that the change exceeds sampling noise; a different event set may differ | **NEEDS CI** |
| A2 | The F (framing) event effect does not decline after deduplication | 0.1539 (n 702; 8/15) → 0.1740 (n 486; 8/15); cluster means 0.1755 | T06 / MAIN (rows F A, B, C) | as A1 | η²_H | as A1 | 6 | all-records only: 0.1019–0.2617 (cluster), 0.1090–0.2210 (domain) (R1R2); none for B, C or the change | as A1 | not "increases" (no CI); AI-assisted F | **NEEDS CI** |
| A3 | The D (misalignment) event effect is small, before and after | 0.0452 (n 701; 4/15) → 0.0272 (n 485; 0/15); cluster means 0.0233 | T06 / MAIN (rows D A, B, C) | as A1 | η²_H | 701 records (one D value missing) → 485 units | 6 | all-records only: 0.0187–0.0937 (cluster), 0.0199–0.0810 (domain) (R1R2) | as A1 | not "decreases" (no CI); AI-assisted D | **NEEDS CI** |
| A4 | The label-free attribution features change little after deduplication | attribution verbs /1k: 0.2730 → 0.2743; attributed-sentence share: 0.2437 → 0.2430 | T15 (rows R1 attribution_verbs_per_1k_words, attributed_sentence_share) | build_report_assets lines 313–330 | η²_H | 517 input groups → 486 (event, cluster) units | 6 (`rs_events_compared`, AMAN) | **No** | as A1, on input groups; plus the RS representative draw | not that the features are valid measures of attribution (RS is a feature-only prototype); not stable under other draws (single random draw, seed 20261124; no cluster-means analysis for RS) | **NEEDS CI; NEEDS SENSITIVITY** |
| A5a | named-attribution share | 0.2159 → 0.2130 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | as A4 | **NEEDS CI; NEEDS SENSITIVITY** |
| A5b | "according to" /1k (changes) | 0.1083 → 0.0665 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | not "decreases" (no CI) | **NEEDS CI; NEEDS SENSITIVITY** |
| A5c | quoted spans /1k | 0.0658 → 0.0580 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | as A4 | **NEEDS CI; NEEDS SENSITIVITY** |
| A5d | numeric sentence share (R2 proxy) | 0.0140 (p_Holm 0.047) → 0.0092 (p_Holm 0.094) | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | crossing p = 0.05 is not evidence of a change | **NEEDS CI; NEEDS SENSITIVITY** |
| A5e | hedged sentence share (R3) (changes) | 0.0922 → 0.1184 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | not "increases" (no CI) | **NEEDS CI; NEEDS SENSITIVITY** |
| A5f | causal connectives /1k (R4) (changes) | 0.1289 → 0.0667 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | not "decreases" (no CI) | **NEEDS CI; NEEDS SENSITIVITY** |
| A5g | contrastive connectives /1k (R4) (changes) | 0.0904 → 0.1379 | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | not "increases" (no CI) | **NEEDS CI; NEEDS SENSITIVITY** |
| A5h | inferential connectives /1k (R4) | 0.0157 (p_Holm 0.047) → 0.0144 (p_Holm 0.072) | T15 | as A4 | η²_H | as A4 | 6 | No | as A4 | crossing p = 0.05 is not evidence of a change; the feature is 97% zero (completion report) | **NEEDS CI; NEEDS SENSITIVITY** |
| A6 | **The headline contrast:** deduplication changes event effects **by measure** (S collapses; F and attribution do not) | rows A1–A5 | T06 + T15 | as above | η²_H | **S/F/D start from records (702); RS starts from input groups (517), which already merge identical headline + body copies.** The two use different random draws (seeds 20261122 vs 20261124) | 6 | No CI for any change, nor for differences between measures | to be decided: one common unit and one common draw for all measures, then a bootstrap of the between-measure differences | the "before" states are not comparable across measures; S's "before" includes headline-identical copies that RS's "before" already merged | **NEEDS RESOLUTION; NEEDS CI** |
| A7 | Reconciliation of the n's | **overall:** 759 records → 733 eligible → 548 input groups → 517 content clusters. **Six events:** 702 eligible records → 517 input groups → 486 content clusters | V1DS (count verified: 726 eligible + 7 eligible_with_quality_caveat + 26 excluded); RSF (count verified: 548 rows, Σ n_records = 733, 517 unique clusters; 6 events: 517 rows, Σ n_records = 702, 486 (event, cluster) pairs); DMETA (`eligible_records_in_six_events` 702, `content_clusters_in_six_events` 486, `cross_event_clusters` 0); AMAN (`v1_records` 759) | reconcile lines 151–160; run_phase5_rs lines 28–33 | counts | **The same number 517 appears twice with different meanings:** content clusters across all 9 events with RS units, and input groups in the 6 compared events | 9 / 6 | n/a | n/a | — | **READY** |

**Every RS feature in Table 19 is listed (A4, A5a–h): 10 features, none omitted.**
- **Point estimates that move little:** attribution verbs, attributed share, named share, quoted spans.
- **Point estimates that move:** "according to", hedged share, causal connectives, contrastive connectives.

None of these movements has a CI.

## B. How syndication is defined and detected in V1

| # | Claim | Exact numbers / rule | Source + SHA-256 | Script + line | Statistic | n, unit, denominator | Events | CI? | Resampling unit | What it does NOT show | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | **The rule.** V1 "syndication" = **exact identity of the normalised article body**: lowercase, then whitespace collapsed (`re.sub(r"\s+", " ", …).strip()`), then SHA-256. `content_cluster_id` = "C_" + first 16 hex characters. **No near-duplicate threshold** (exact match only). The input group additionally requires an identical normalised headline | the rule as stated | reconcile script (hash above); dedup script docstring lines 9–17 | reconcile lines 19, 23, 151–153, 155–160 | n/a | records | all | n/a | n/a | does not detect edited or near-duplicate copies (under-detection); does not identify the originator (wire vs outlet); deduplication is within events, with 0 cross-event clusters in the 6 events (DMETA) | **READY** |
| B2 | Text-source sensitivity of the cluster rule | 1 record (E002) would receive a different cluster ID if `full_article_text` were used instead of the url-matched `text` | DMETA (`records_with_different_cluster_id_if_full_article_text_were_used`) | dedup script lines 50–52, 119, 125 | count | records | 6 | n/a | n/a | the effect of this 1 record on A1–A3 is not computed | **READY** |
| B3 | V1 counts: 759 records, 733 eligible, 548 input groups, 517 content clusters | as A7 | as A7 | as A7 | counts | as A7 | 9 | n/a | n/a | — | **READY** |
| B4 | The duplicates are "agency" or "wire" copy (report wording: "duplicated agency copy", "mostly wire copy") | no saved originator, byline or source analysis | — | — | — | — | — | — | — | — | **UNSUPPORTED** (say "identical article bodies") |

## C. Collection-reliability evidence

| # | Claim | Exact numbers | Source + SHA-256 | Script + line | Statistic | n, unit, denominator | Events | CI? | Resampling unit | What it does NOT show | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | **Under our access pattern,** 15 of 27 GDELT DOC audit queries returned HTTP 429 on every attempt. **Access pattern:** strictly sequential; 30 s between queries; after a 429, wait 60 s and retry, up to 2 retries (3 attempts); 71 requests, 2026-11-24 06:35:09–07:48:22 UTC | 15 / 27 queries; 12 / 27 returned data; 71 requests | GREQ (count verified: 71 requests, 27 queries, 15 all-429, 12 with a 200); GSUM | audit script lines 28, 41–42, 47 | counts | queries | 10 (E001 and E007 fully missing) | n/a | n/a | **not** "GDELT is unreliable" in general; one day and one client pattern; the cause of the 429s is not established; missing ≠ zero coverage | **READY** |
| C2 | A controlled single-attempt recovery recovered **1 of 15** | 1 RECOVERED (`A_E010_v1query_timelinevolraw`, HTTP 200); 12 RATE_LIMITED_FINAL; 2 FAILED (network errors, E007). **Pattern:** sequential, 65 s gap, one attempt, no automatic retry; 2026-11-24 08:36:45–08:54 UTC | GREC; GRLOG (count verified) | recovery script lines 10–11, 29–31 | counts | queries | — | n/a | n/a | the 2 FAILED were connection errors, not 429s; the result is for one session | **READY** |
| C3 | V1 retrieval was capped far below the volume GDELT matched for large events | Table 7 / T20. **Matched vs V1 retrieved:** E002 3,417 all-language vs V1 200; E003 2,322 English vs 20; E009 2,732 English vs 200; E010 317 vs 20. **E005 and E006:** V1 ≥ matched (ratios 1.154, 1.023; GSUM) | T20; GSUM | `gdelt_completeness_summary_20261124.py` (producer named in GSUM; line not checked) | counts and ratios | V1 records vs GDELT TimelineVolRaw match counts | 10 | n/a | n/a | "matched" is a **count of matches, not retrievable records**; the ratios are **not recall** (GSUM caveats: languages, windows, count vs list) | **READY** (descriptive) |
| C4 | Media Cloud token pagination worked, and **page 1 was identical on a repeat within minutes** | E009, 2 pages; 1 identical repeat of page 1; calls ≥ 35 s apart; no 429 observed | T2R §3 (Calls), §8 (Reproducibility: "page 1 identical within minutes. **Not tested:** stability across days") | `mediacloud_feasibility_test_20261124.py` (line not checked) | n/a | 1 repeat | E006, E009 | n/a | n/a | **not** determinism across days (the index keeps growing; the report's "repeated requests returned identical pages" overstates the scope, see D7); a single repeat | **READY** (narrow wording only) |
| C5 | Publisher retrieval + bounded archive fallback gave full article text for 17 of 20 sample URLs | 17/20 (11 publisher + 6 archive); 3 failures: paywall teaser, robots-disallowed video page, short non-article page | T3R §3 "Combined result" | `acquisition_validation_t3_20261124.py` (line not checked) | count | 20 sample URLs | E006, E009 sample | n/a | n/a | not a population rate; "full text" includes 1 recovered page that is **off-event** (newsweek, keyword only in a "Read more" link); not the final collection rate (C6) | **READY** |
| C6 | Final V2 collection: text available for 4,675 of 5,653 unique articles | 4,675 / 5,653 (publisher 4,192 + archive 483 by latest source); 4,071 relevance-pending | B33 | `phase1_verification_20261124.py registry` | counts | unique articles | 10 | n/a | n/a | text availability ≠ relevance; the archive fallback was bounded (technical failures only) | **READY** |
| C7 | **V2 interim** syndication signal: share of stories in repeated-headline groups. 32–45% in E001, E003, E006, E009, E010; range 2.5% (E005) to 45.1% (E006) | E001 0.322, E003 0.389, E006 0.451, E009 0.365, E010 0.354; E005 0.025; E002 0.173 **(E002 "in progress": 400 of 2,353 hits at snapshot)** | T23 (snapshot 2026-11-24T11:24:59Z, AMAN `v2_snapshot_utc`) | build_report_assets (T23 block; line not checked) | proportion | stories (headline level) | 10 | No | n/a | **headline identity only, not body identity;** interim, not the frozen frame; not syndication groups (those are pending the τ calibration) | **READY** (marked interim) |
| C8 | The figure for C7 | report "Figure 8" (`figures/figure_08_v2_repeated_headline_share.png`); asset manifest name `fig16_v2_interim_syndication_signal.png`; the command calls it "fig16" | report line 609; AMAN | — | — | — | — | — | — | — | **NEEDS RESOLUTION** (D3) |

## D. Which numbers rest on AI-assisted labels

| Rests on **AI-assisted, researcher-approved labels** (V1; not independent human annotation; report L1) | **Label-free** (automatic text features or collection logs) |
|---|---|
| A1 (S), A2 (F), A3 (D); the S/F/D parts of A6; all S/F/D η²_H CIs in R1R2 | A4, A5a–h (RS features: automatic counts from the text; RS is a feature-only prototype, not a validated measure); A7, B1–B3 (counts, hashing rule); C1–C7 (logs, counts, proportions) |

---

## Discrepancy table (none silently resolved)

| # | Reported number / text | Source-file number / text | Location | Nature | Resolution status |
|---|---|---|---|---|---|
| D1 | Report Table 6 and T06/MAIN column `epsilon_squared` | values computed as η²_H = (H − k + 1)/(n − k) | T06, MAIN, dedup script line 64 | statistic misnamed | **Resolved as naming** (AM1 r6 C-9; files unchanged): papers must say η²_H |
| D2 | Report §8.3(b) Table 19: "Holm across 10 features" | T15 column `p_holm_11`; Holm is computed over the 10 feature rows of each unit set | T15; build_report_assets line 326 | column name suggests 11 | **Open:** the code applies Holm over the 10 rows passed; the name is a misnomer. Confirm with the researcher before citing "10" |
| D3 | The command and AMAN: "fig16 … interim syndication signal" | report: "Figure 8 … repeated headline share"; report "Figure 16" is the RS effects figure | report lines 609, 1079; AMAN | figure naming / identity | **NEEDS RESOLUTION:** confirm that the asset and Figure 8 show the same T23 data |
| D4 | Report: "duplicated agency copy"; "mostly wire copy" | no originator analysis saved; the clusters are exact normalised-body identity | report Ch. summary / Figure 8 caption | interpretation beyond evidence | **Open:** do not use in Paper A (B4) |
| D5 | Report §10.1: syndication "affects 32–45% of discovered V2 stories in several events" | T23 range 2.5–45.1% across events; 32–45% holds for 5 named events; E002 interim | report §10.1; T23 | selective range | **Open:** cite per event, with "interim" |
| D6 | Report Table 7: E010 GDELT all-languages 317 | GSUM: E010 all-languages "missing" | T20 vs GSUM | different time points (before and after the T1.1 recovery, GREC) | **Explained:** cite as "after the controlled recovery" |
| D7 | Report §4: "repeated requests returned identical pages" | T2R: "page 1 identical within minutes. Not tested: stability across days" | report line 477 vs T2R §8 | scope overstated | **Open:** use the T2R wording (C4) |
| D8 | Report §12.1: "reached 17/20 full-text availability" | T3R: 17/20 includes 1 off-event page; 20-URL sample | report §12.1 vs T3R | scope | **Open:** cite as a sample result (C5); give C6 for the collection |
| D9 | S/F/D dedup draw seed 20261122 vs RS dedup draw seed 20261124 | — | dedup script line 79 vs build_report_assets lines 33, 330 | non-comparable random draws across measures | **Open:** part of A6 (NEEDS RESOLUTION) |

## Unresolved choices for any future CI (listed, not calculated)
1. **Common unit across measures:** records, input groups or content clusters (A6).
2. **Resampling level:** content clusters within events, media domains within events, or both (two-way); events
   fixed.
3. **Representative draw:** fix it, resample it inside the bootstrap, or use cluster means. Analysis C exists for
   S/F/D only.
4. **Estimand:** the paired change in η²_H (before minus after) per measure, and/or between-measure differences in
   that change.
5. **Multiplicity** across the 13 measures (3 labels + 10 RS features).

---

**Integrity:**
- Read-only. Nothing was recomputed; row counts were checked on saved files only.
- No network, no git. V1 not modified (its hash is in the source list).
- Status words describe traceability, not publication readiness.
