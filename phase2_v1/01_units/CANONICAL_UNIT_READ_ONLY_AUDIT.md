# Canonical Unit Read-Only Audit — Phase 2 v1, Step 3

**Date:** 2026-11-21
**Type:** Read-only audit and recommendation. No existing file was modified. No canonical-unit
dataset has been created. The rule under audit is **provisional and not validated**.

**Evidence labels used throughout**

- **[V]** Directly verified from file contents.
- **[H]** Based on the 59-pair human review (round 2, single researcher).
- **[A]** Algorithmic finding (computed in this audit).
- **[I]** Interpretation by the auditor.
- **[U]** Remaining uncertainty.

---

## 1. Input verification [V]

All inputs were found and hashed at the start of the audit. They were re-hashed at the end; all were
unchanged. The Step 1 v0 manifest (`--verify`) passed before and after.

| Input | SHA-256 (first 16) | Verified content |
|---|---|---|
| `canonical_unit_table.csv` | `c665db8ed1a0f20a` | 759 rows; 733 included; 542 exact clusters (517 among included) |
| `near_duplicate_candidate_pairs.csv` | `09804f60366e5e78` | 191 pairs (186 same-event, 5 cross-event) |
| `candidate_group_diagnostics.csv` | `51baeb89e43a6ac9` | present |
| `threshold_consequences.csv` | `3c9fb1ba4bfe842f` | present |
| `THRESHOLD_CONSEQUENCES_REPORT.md` | `75074a9bbef90d5f` | present |
| `pair_review_sheet_1.xlsx` (round 2, primary) | `71aea1cdba52b287` | 59 items; IDs/texts identical to blind sheet; all judgements valid |
| `pair_review_sheet_BLIND.xlsx` | `cd4df2da152c9dd4` | 59 items (source of round 2) |
| `pair_review_key.csv` | `8c95ff9b3f4e6681` | 59 items |
| `PAIR_REVIEW_PROVENANCE.md` | `c3ba41f8798e5972` | present |
| Phase 2 source dataset (`Phase2_Final/…_759_2026-10-25.csv`) | `3f9c81f001a689dc` | 759 records |

- Every stored containment and Jaccard value (191/191) was **reproduced exactly** by recomputing
  5-token shingles from the raw source text.
- **Key access:** the pair-review key was opened for post-blind reconciliation at
  **2026-11-21T07:49:14Z**, after round 2 was completed and saved (round 2 last saved 07:41Z).
- An Excel lock file `~$pair_review_sheet_BLIND.xlsx` is present: the blind sheet was open in Excel
  during the audit. It was not touched.

**Method notes.** Analysis code is a temporary script outside the repository
(scratchpad `step3_audit.py`, SHA-256 `765e86ae2c773763…`). Two additional quantities were computed:

- **Boilerplate line** [A]: a text line of ≥ 30 characters that appears in exact clusters from
  ≥ 2 different events, or in ≥ 3 exact clusters from the same domain. 158 such lines were found
  (subscription blocks, paywall prompts, site furniture). Wire paragraphs are event-specific and are
  therefore not removed by the first criterion.
- **Content containment** [A]: containment recomputed after removing boilerplate lines.
- **Short-content flag** [A]: fewer than 150 tokens after boilerplate removal. **Boilerplate-heavy
  flag**: ≥ 50% of tokens are boilerplate lines. These two cut-offs are provisional working choices,
  not validated rules. 26 clusters are flagged: 23 short, 3 boilerplate-heavy (laist 459/460/461).

---

## 2. Reconciliation of the 59 reviewed pairs

### 2.1 Human judgements [H]

| Judgement | Pairs |
|---|---:|
| SAME_TEXT_EDITED | 42 |
| SAME_EVENT_INDEPENDENT | 10 |
| DIFFERENT | 7 |

54 pairs are same-event, 5 cross-event [V].

### 2.2 Provisional rule (raw containment ≥ 0.50, same event) vs human [H+A]

| Human judgement | Rule merges | Rule keeps separate |
|---|---:|---:|
| SAME_TEXT_EDITED (42) | 38 | **4 potential missed duplicates** |
| SAME_EVENT_INDEPENDENT (10) | 0 | 10 |
| DIFFERENT (7) | **2 potential false merges** | 5 |

**Potential false merges (2):** R047 and R059, both laist.com pairs at raw containment 0.88.
After boilerplate removal, content containment is **0.077 and 0.075** [A]. The shared text is site
furniture, not the articles. The human judgement (DIFFERENT) is supported [I].

**Potential missed duplicates (4)**, all with raw containment 0.40–0.47:

| Item | Records | Raw / content containment | Human note (summary) | Assessment [I] |
|---|---|---|---|---|
| R026 | 3 / 258 | 0.405 / 0.405 | Different main story; copies ANI paragraphs. "Borderline." | Partial embedding; separate is defensible |
| R022 | 114 / 226 | 0.462 / 0.462 | Explainer copies one wire paragraph and quote. "Borderline." | Partial embedding; separate is defensible |
| R037 | 82 / 78 | 0.433 / 0.463 | Same Reuters story, before/after enthronement versions | Likely true copy (updated version) |
| R028 | 18 / 14 | 0.447 / 0.447 | Same AP Ebola story, updated death toll | Likely true copy (updated version) |

The human reviewer flagged two of these four as borderline themselves. These are not errors in a
simple sense: they are cases where **one article embeds part of another**, or where **a wire story was
substantially updated**. Whether such pairs share a unit is a definitional decision, not a threshold
question [I].

### 2.3 Cross-event pairs [V+H]

All 5 cross-event pairs are below 0.50 raw containment; the 3 reviewed were judged DIFFERENT.
**R001** (records 683 E009 / 396 E006, both manilatimes.net): raw containment 0.485, content
containment **0.19**. Both bodies are 1–2 sentence teasers followed by the identical Manila Times
"Ad-free access … Subscribe today" block [V]. The similarity is entirely boilerplate. At a cut-off
of 0.45 this pair would be falsely linked if cross-event links were allowed [A].

### 2.4 Disagreements and human-review limitations

- **R003** (409 / 36, Winnipeg Free Press): round 2 = SAME_EVENT_INDEPENDENT, round 1 =
  SAME_TEXT_EDITED. Raw containment 0.447, **content containment 0.106** [A]: most shared text is
  the subscription block. Round 2 is supported; round 1 was likely wrong [I].
- **Inaccurate human notes [V]:** for R003 and R018 the reviewer wrote that the Winnipeg pages show
  "only the headline … because of the paywall". This is not correct. Records 36 and 409 contain a
  different AP headline, a subscription block, and then roughly 300 tokens of real story text.
  For R018 the reviewer "went by the headline"; the judgement (SAME) is nevertheless supported by
  content containment 0.73 [A]. The reasoning, not the outcome, is flawed.
- Round 1 vs round 2 agreement (57/59) is not a reliability estimate: the reviewer had seen round 1.

---

## 3. Audit of all candidate groups under raw containment ≥ 0.50, same event (connected components)

**[A]** 93 links produce 31 multi-cluster groups (463 units from 733 included records).
40 links were reviewed; **53 links were never reviewed**.

### 3.1 Chaining

Two groups are chained (some member pair below 0.50):

**E006 hurricane group (6 clusters, 6 records).** Members: nypost 34, nbcnews 43, hawaiipublicradio
417, krcgtv 418, Winnipeg 409, Manila Times 396. Lowest internal containment **0.23**. Record 409 is an
**articulation member**: removing it disconnects the Manila teaser (396), which links to nothing else
at raw ≥ 0.50. Four member pairs fall below 0.50. The members are versions of the same AP story at
different update times; the teaser is the first two sentences of one version [V].

**E002 Red Fort group (3 clusters, 4 records).** rediff 279 (short PTI toll report, 133 tokens) —
moneycontrol 269 (PTI DNA-test story, copies the toll paragraphs) — thehindubusinessline 4 (live blog,
3,668 content tokens, 2 records). 269 is the articulation member; 279 vs 4 is 0.37. **A live blog
embedding many wire dispatches acts as a hub** and can pull unrelated wire stories into one group [I].

### 3.2 Contamination inside groups

- **laist 459/460/461** form a 3-cluster group [V]. Each body has a different short lead story
  (festival tickets, OC ballot measure, cheap dates) followed by the same ~25,000 characters of
  unrelated site content. Content containment 0.07–0.08. This is a **false group caused by an
  extraction failure**. Under connected components all three would become one unit [A].
  The third laist link (459–460) is among the 53 unreviewed links; it is the **only unreviewed link
  whose content containment is below 0.50** [A].
- These records are also questionable for **event relevance**: their titles are unrelated to E006
  (Hurricane Genevieve). They are marked eligible in Phase 2 v0 [V]. Phase 4 already excluded 459
  and 461 for contamination [V]. This is an eligibility problem, outside the duplicate decision.
- **Short members inside groups:** 396 (E006 chain), 279 (E002 chain), 280 and 375 (E002 CCTV pair,
  both short, raw containment 0.87; human R038 = SAME).

### 3.3 Groups verified as coherent [V+A]

- **E008 Google I/O group:** 6 clusters, 20 records (denverpost cluster alone has 15). Minimum internal
  containment 0.88; all members ≥ 0.90 to the medoid. Same AP story. Not chained.
- **E001 NPR/WGLT group:** 4 clusters, 14 records. Minimum internal containment 0.98. Not chained.
- The remaining 27 groups are 2–5 clusters with no chaining at raw ≥ 0.50.

### 3.4 The E001 80-record cluster [V]

Cluster `C_de865dc6a9bbe409`: 80 records, 80 distinct iHeart radio-station domains, one identical
1,679-character body, 17 headline variants differing only by station branding, all published within
about five hours. It links to **no** other cluster at any stored similarity. It is one unit under
every strategy. It is the same cluster that Phase 4 excluded in
`PHASE4_F_CLUSTER_EXCLUSION_DECISION.md`.

---

## 4. Strategy comparison (733 included records) [A]

Strategies were compared on structural properties only. **No downstream statistic or S/F/D score was
used.**

| Strategy | Units | Records collapsed | vs exact | Largest | Multi-cluster groups | Chained | Min. internal containment |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A** Exact body only | 517 | 216 | 0 | 80 | 0 | 0 | — |
| **B** Raw cont. ≥ 0.50, same event, connected components | 463 | 270 | −54 | 80 | 31 | **2** | 0.23 |
| **C** As B, then complete-linkage verification | 465 | 268 | −52 | 80 | 31 | 0 | 0.505 |
| **D** As B, quality-flagged clusters never auto-merged | 468 | 265 | −49 | 80 | 29 | 0 | 0.505 |
| **F** *(additional)* Content cont. ≥ 0.50, same event, complete linkage | 467 | 266 | −50 | 80 | 30 | 0 | 0.505 |

(A fifth variant, C+D combined, is identical to D: once flagged clusters are removed, no chaining remains.)

**Units per event**

| Strategy | E001 | E002 | E003 | E005 | E006 | E007 | E008 | E009 | E010 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 50 | 138 | 6 | 24 | 59 | 11 | 128 | 87 | 14 |
| B | 40 | 127 | 6 | 24 | 42 | 11 | 118 | 81 | 14 |
| C | 40 | 128 | 6 | 24 | 43 | 11 | 118 | 81 | 14 |
| D | 40 | 129 | 6 | 24 | 45 | 11 | 118 | 81 | 14 |
| F | 40 | 128 | 6 | 24 | 45 | 11 | 118 | 81 | 14 |

**Unit-size distribution:** A has 487 singletons, 20 units of 2–5, 9 of 6–19, 1 of 20+. B–F have
418–425 singletons, 30–32 of 2–5, 11–12 of 6–19, 2 of 20+. The two 20+ units in B–F are the 80-record
iHeart cluster and the 20-record E008 AP group. Top five unit sizes in B–F: 80, 20, 19, 18, 15.

**Agreement with the 59 human judgements** [H+A]

| Strategy | False merges | Missed duplicates |
|---|---:|---:|
| B | 2 (laist) | 4 |
| D | 0 | 7 (adds R018, R024, R038: genuine copies involving short texts) |
| F | 0 | 6 (the 4 above, plus R018 and R024 split by complete linkage) |

Strategy D removes the laist false merges, but only by blocking **all** short texts, including
genuine short copies (R038 is an identical short report). It trades false merges for missed
duplicates. F removes the laist problem by removing the boilerplate itself, and keeps the short
identical pair (280/375) together [A].

---

## 5. Known problematic records — verified status

| Item | Verified finding [V] | Status under B | Status under F [A] |
|---|---|---|---|
| E006 chain | AP versions linked via Winnipeg 409; Manila teaser 396 attached only through 409 | Chained group of 6 | Split by complete linkage; no chaining |
| Manila Times 396, 683 | 1–2 sentence teasers + identical subscription block | 396 in E006 chain; 683 alone | 396 grouped only where all members ≥ 0.50; flagged short |
| Winnipeg 36, 409 (+666, 744) | Mismatched AP headline + subscription block + ~300 tokens of story text. **Not headline-only.** | 409 is chain hub | Boilerplate removed; R003 correctly separate (0.11) |
| laist 459–461 | Different short leads + same ~25k chars of site content; off-topic for E006 | **False 3-record group** | Separate (0.07–0.08) |
| R001 cross-event | Shared Manila subscription block only | Not linked (cross-event) | Not linked (0.19) |
| E001 80-record cluster | Identical iHeart body on 80 station sites | 1 unit | 1 unit |
| E008 group | Same AP Google I/O story, 20 records, min. 0.88 | Coherent group | Coherent group |

---

## 6. Methodological assessment

**Directly verified [V]:** inputs and hashes; reproduction of all similarity values; the content of
the problematic records; the 80-record cluster; group memberships.

**Human-review-based [H]:** raw containment ≥ 0.50 agrees with human judgements on all same-event
pairs except the laist extraction failures; four human-judged copies lie at 0.40–0.47. The reviewed
sample is 8 pairs per band. It does not estimate error rates over all 191 pairs.

**Algorithmic [A]:** connected components produce chaining in 2 groups, through a teaser and a live
blog. Boilerplate removal eliminates the laist false group and the R001 / R003 boilerplate
similarity. Complete linkage eliminates chaining with a cost of 2 extra units.

**Interpretation [I]:**

1. **Connected components alone are not safe.** A pairwise threshold lets hubs (live blogs) and
   teasers join texts that do not resemble each other (lowest internal containment 0.23).
2. **Boilerplate must be removed before measuring similarity.** Raw containment is driven by
   subscription blocks and page furniture for exactly the problem records.
3. **Blocking all short texts is too blunt.** Short texts can be genuine copies; they should be
   routed to manual review, not automatically separated.
4. **Partial embedding is a definitional question.** An explainer quoting one wire paragraph (R022,
   R026) and a live blog embedding many dispatches are not the same as a re-published copy. The
   current rule correctly keeps them apart, but this should be stated as a decision.

**Remaining uncertainty [U]:**

- Single reviewer; no second independent judgement; round 2 was not independent of round 1.
- 53 merge links and 17 unreviewed same-event pairs in the 0.40–0.50 range were never examined
  by a human. Given that 4 of 8 reviewed pairs in that range were judged copies, some of the 17 are
  likely copies too.
- The boilerplate definition, the 150-token short cut-off and the 50% boilerplate cut-off are
  provisional and were set during this audit; they are not validated.
- Exact hashing still ignores near-identical texts below 0.30 that differ only by boilerplate.
  F found no such link (all F links had raw containment ≥ 0.37), but this was not exhaustively
  reviewed.
- **No claim is made that any strategy has zero false merges across all candidate pairs.**

---

## 7. Conclusions

### 7.1 What was verified

All Step 2 inputs and the source dataset (hashes unchanged); 759 records, 733 included,
542 / 517 exact clusters, 191 candidate pairs; exact reproduction of all similarity values; the
59 human judgements and their alignment with the key; the actual text of every known problematic
record; group membership and chaining under the provisional rule.

### 7.2 What remains uncertain

Error rates over unreviewed pairs; the 17 unreviewed borderline pairs; the provisional boilerplate
and short-text parameters; single-reviewer reliability; how partial embedding should be treated.

### 7.3 Recommended canonical-unit rule (provisional)

1. Remove boilerplate lines (as defined above) before computing similarity.
2. Link two exact-body clusters only if they belong to the same event and their **content
   containment ≥ 0.50**.
3. Form units with **complete linkage**: every member pair in a unit must meet the threshold.
   No connected-component chaining.
4. Pairs involving a short-content text (< 150 tokens) or a live blog / multi-story page are
   **not decided automatically**: they go to a manual-review queue.
5. Records with extraction contamination (laist 459–461, and any similar) are handled as a
   **text-quality / eligibility** problem, not as duplicates.
6. Partial embedding (one article quoting part of another) does not by itself make a shared unit.

This rule is **provisional**. It is supported by the 59-pair review and by structural diagnostics,
not validated.

### 7.4 Are connected components safe?

**No.** They produced 2 chained groups among 31 (minimum internal containment 0.23) and one false
group from extraction contamination. Group-level verification (complete linkage) is necessary.

### 7.5 Is manual review still required?

**Yes**, for a bounded set:

- the 17 unreviewed same-event pairs with raw containment 0.40–0.50;
- the 5 content-containment links that involve a short text (396–409, 396–417, 396–418,
  279–269, 280–375);
- groups containing a live blog or multi-story page (at least the E002 group with record 4);
- an eligibility decision on laist 459–461.

### 7.6 Exact next action for the researcher

Decide whether to adopt the rule in 7.3, including the two definitional points: how partial
embedding is treated, and how short teasers are treated. The researcher's decision should be
recorded in writing **before** the canonical-unit dataset is built. If the rule is adopted, the next
task is a blind manual review of the bounded queue in 7.5. That review uses full texts, no AI,
and keeps the key hidden.
