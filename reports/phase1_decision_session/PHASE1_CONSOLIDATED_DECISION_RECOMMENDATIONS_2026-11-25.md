# Phase 1 Consolidated Decision Recommendations (V2, 2026-11-25)

**What this document is:** decision support only.
- **Nothing in it is approved or implemented.** No data, code, table, codebook, screening file or frame was changed.
  Nothing was frozen, sampled or screened.
- **No new analysis:** no collection, retrieval or similarity analysis was run.
- **V1 vs V2:** V1 results are cited only as evidence about method (syndication magnitude, annotation time). They are
  not V2 results.

**Evidence base (existing documents only):**

| Short name | File |
|---|---|
| Decision audit | `reports/screening_criteria_decision_audit_20261124/SCREENING_CRITERIA_DECISION_AUDIT_2026-11-24.md` |
| Workload report | `reports/screening_workload_feasibility_20261124/SCREENING_WORKLOAD_FEASIBILITY_2026-11-24.md` |
| Post-fallback QC | `reports/post_fallback_qc_20261124/POST_FALLBACK_VERIFICATION_AND_QC_2026-11-24.md` |
| Closure plan | `reports/post_fallback_qc_20261124/PHASE1_CLOSURE_ACTION_PLAN_2026-11-24.md` |
| Soft-block report | `reports/post_fallback_qc_20261124/SOFT_BLOCK_FALLBACK_EXECUTION_REPORT.md` |
| QC protocol | `reports/research_planning/phase1_quality_control/PHASE1_V2_ARTICLE_QC_PROTOCOL_20261124.md` (§11–15) |
| Master protocol | `reports/research_planning/V2_REMAINING_PHASES_MASTER_EXECUTION_PROTOCOL.md` (§1.3, §1.4) |
| T2 / T3 reports | Media Cloud feasibility (T2) and acquisition validation (T3) |
| Dedup module | `scripts/v2_data/v2_dedup.py` (docstring) |

**Labels:**
- **[FACT]** = verified in an existing report;
- **[PROV]** = documented, but provisional or unapproved;
- **[ASSUME]** = an assumption, labelled as such;
- **[REC]** = recommendation;
- **[APPROVE]** = needs the researcher's approval.

**Current state after checkpoint B32 [FACT]:**
- 5,653 unique articles; 4,079 RELEVANCE_PENDING; 566 INELIGIBLE; 979 TEXT_FAILED; 29 TEXT_PARTIAL.
- 108 exact-body clusters containing 339 articles; 3 clusters span more than one event.
- RELEVANCE_PENDING by event: E001 198, E002 1,746, E003 1,175, E004 14, E005 155, E006 71, E007 183, E008 253,
  E009 178, E010 106.

**Where this document departs from the earlier audits (it does not reopen them):**
1. **D-A:** the earlier recommendation required the anchor to be explicitly referenced *in the headline or lead*.
   That reintroduces the headline/lead gate that D-B rejects. Here the explicit reference may be anywhere in the text.
2. **D-E:** the "about half of the body" threshold is replaced by a plurality ("largest single topic") rule, because
   the 50 % figure had no methodological basis.
3. **W-4:** sequential screening and the approved "per event-day" sampling are reconciled with one interleaving rule.

---

## PART A — Relevance-screening criteria

### D-A — Event scope
**The issue.** Discovery queries were episode-level (for example "Hurricane Genevieve"), while each event is one
occurrence. The criterion has to decide how far beyond the occurrence itself an article may go and still count.

| Option | Assessment |
|---|---|
| Anchor only | **Rejected.** It excludes the consequences of, and responses to, the occurrence. For announcements, very little coverage is pure occurrence-reporting, so event sizes would collapse unevenly. |
| Broad news episode | **Rejected.** It contradicts the register's own narrowing notes (E001, E003, E006–E009: "rather than the full …"). Episode breadth also differs by event type: an epidemic or conference episode is open-ended, a vote is not. |
| Hybrid: anchor + direct developments, linked anywhere in the text | **Recommended.** |
| Hybrid with the link required in the headline or lead (earlier audit) | **Rejected.** It excludes substantive articles with an anecdotal lede: the selection-on-structure risk already identified under D-B. |

**Operational rule:**
> An article is ON-EVENT if its main subject is (a) the anchor occurrence on the event's scope card, or (b) a direct
> development of it: a consequence, response, reaction, investigation or impact that the text **explicitly connects to
> the anchor occurrence** (anywhere in the text). It must also be published within the register window (anchor date
> to anchor + 6 days, inclusive; QC protocol DT-2).
>
> Background, earlier phases, and parallel developments that the text does not connect to the anchor are OFF-EVENT
> (`REL_OFF_EVENT`).

- **Why it is defensible:** one two-part test applied identically to all ten events, consistent with the register.
  The only extension, direct developments, is bounded by an explicit-connection requirement the screener can check in
  the text.
- **[APPROVE]**

### D-B — Role of REL-2 (prominence in the headline or lead)

| Option | Assessment |
|---|---|
| Necessary condition | **Rejected.** It selects on article structure and length, both covariates of the constructs, and can exclude articles whose main subject is the event. |
| Sufficient condition | **Rejected.** A headline teaser plus one paragraph would admit articles whose main subject is something else. |
| Screening aid | **Recommended.** |

**Operational rule (hierarchy):**
> REL-1 (main subject per D-A) is the only criterion that decides relevance. REL-2 evidence (the event in the
> headline or lead) may speed up an INCLUDE. Its absence means "read the full text", never "exclude". REL-5 holds
> throughout: keyword hits, query matches and the automated pre-screen never decide relevance.

- **[APPROVE]**: confirms the earlier recommendation.

### D-C — Short articles and paragraph requirements
**The issue.** Paragraph boundaries in extracted text are unstable: extraction merges and splits blocks, and captions
and "Read more" lines appear as separate blocks. Length is also a planned covariate (V1 report: length correlates with
RS features up to ρ 0.28). Any length or paragraph rule therefore biases the frame. The real problem is not short
articles; it is **non-article pages**. 62 of these had passed automated QC; 65 soft blocks have since been treated, and
some junk remains among the 52 short texts.

| Option | Assessment |
|---|---|
| Minimum paragraphs or words | **Rejected.** It excludes complete news briefs and alerts, and selects on length. |
| No rule at all | **Rejected.** The screener then has only relevance codes for a script wall or caption, so the exclusion is miscoded. |
| No length criterion + an explicit article / non-article test with its own code | **Recommended.** |

**Operational rule:**
> **Length is never a reason to include or exclude.** First ask: *Does the text contain at least one complete
> sentence that reports news, i.e. states that something happened, is happening or was said, attributed to an actor
> or place?*
> - **Yes:** it is an article, however short (a brief or alert counts). Judge it by REL-1 alone.
> - **No:** it is not an article. Examples:
>   - navigation menus;
>   - script, cookie or bot walls;
>   - sign-up forms;
>   - "contact us for the full story" teasers;
>   - photo captions or video-player text with no reporting sentence;
>   - lists of links or headlines.
>
>   Code it `NOT_AN_ARTICLE`, an existing QC code.
>
> A caption or video description that *does* contain a reporting sentence is treated as a short article. Teasers
> whose body is withheld go to the existing `TEXT_PARTIAL_TEASER` rule at QC, not at screening.

- **Implementation consequence:** the screening tool currently offers only `REL_*` codes for NOT_RELEVANT. It must
  also accept `NOT_AN_ARTICLE`, recorded as a non-relevance exclusion.
- **[APPROVE]**: the rule and adding `NOT_AN_ARTICLE` to the screening tool.

### D-D — Pre-event reporting
**The issue.** The window starts on the anchor day, so previews published that day before the occurrence (an evening
ceremony, a scheduled vote) and forecasts can enter. Publication dates are day-level, so **content**, not timestamps,
decides.

| Case | Treatment |
|---|---|
| Prediction, preview, "what to expect", how-to-watch, about an occurrence that has not yet happened | **Exclude** → `REL_PRE_EVENT` |
| Report of the occurrence as having happened or as happening (including live or in-progress coverage) | Include under D-A |
| An occurred event discussed with its future implications ("what the declaration means for travel") | Include (a direct development) |
| Retrospective or analysis piece about the occurrence, within the window | Include if the occurrence is its main subject |
| Preparations responding to an already existing hazard (evacuations because of the storm) | Include if explicitly linked (D-A b); generic preparedness → `REL_OFF_EVENT` |

**Options for the reason code:**
- **A new code `REL_PRE_EVENT`:** recommended. It keeps the excluded share reportable as its own category. The cost is
  one enum addition (QC protocol §16 list and `v2_schema.REASON_CODES`) plus the screening tool's code list.
- **`REL_OFF_EVENT` with a "PRE-EVENT:" note prefix:** rejected. It depends on free text and is easy to forget.

**Operational rule:**
> If the article's main subject is an outcome of the anchor occurrence that, according to the text itself, has **not
> yet happened**, code `REL_PRE_EVENT`. If the tense or content is genuinely unclear, code UNCERTAIN.

- **[APPROVE]**: the rule and the new code.

### D-E — Round-ups and multi-event articles
**The issue.** "Dominates" is undefined. The earlier "about half of the body" threshold is arbitrary: no evidence
supports 50 % over 40 % or 60 %, and a single screener can only estimate it. A plurality judgement is the natural
reading of "main subject" and needs no ratio.

| Option | Assessment |
|---|---|
| Unquantified "central focus" | **Rejected.** Undefined, so it drifts between sessions. |
| A percentage threshold (≥ 50 %) | **Rejected.** No justification for the cut-off; not reliably estimable by eye. |
| Any material coverage counts | **Rejected.** It admits digests, contradicting REL-1. |
| Single-story test + plurality | **Recommended.** |

**Operational rule:**
> 1. **Digest test:** if the item is a set of separate, self-contained stories (a news-in-brief, briefing, newsletter
>    or "today's live updates" across unrelated topics), it is `REL_MULTI_STORY`. This applies even if one item is
>    the target event.
> 2. **Plurality test:** otherwise, the event (per D-A) must receive **more text than any other single topic**, judged
>    by reading, not counting. If it does not, and the event is only mentioned → `REL_PASSING_MENTION`. If it is
>    discussed but secondary → `REL_PASSING_MENTION` as well, with a note.
> 3. **Live blogs on one story** are judged on the captured snapshot by the same test.
> 4. **Two register events:** an article whose main subject covers two register events follows QC protocol §14–15
>    (primary-event rule). None exist at present [FACT: 0 multi-event articles].
> 5. **Can't decide:** UNCERTAIN → second look with the full text (≥ 24 h later) → HOLD if still unresolved.

- **[APPROVE]**

### D-F — Event scope cards
**[REC] One card per event, one page at most**, filled by the researcher from `event_list.csv` and cited public facts.
The template in the decision audit §5 is adopted with these rules:

| Field | Content |
|---|---|
| Header | event ID, version, approval date, SHA-256 |
| Anchor occurrence | one sentence: who did what, where, when (verbatim register note attached) |
| Window | anchor date to anchor + 6 days, inclusive |
| Included direct developments | 3–6 development types *specific to this event* (for example, for a declaration: travel advisories, funding or emergency measures issued because of it) |
| Common exclusions | earlier phases; parallel developments; pre-event items (`REL_PRE_EVENT`) |
| Defining actors and terms | REL-2 evidence only |
| Boundary examples | 2–4 generic UNCERTAIN cases with the intended decision |
| Sources | citations for every factual statement |

**Prohibited on cards:**
- outlet names;
- URLs;
- example headlines from the collection;
- any reference to tone, sensationalism, credibility, framing or presentation;
- any count or yield information.

These would leak presentation or outlet identity into screening, contaminating the constructs.

- **[APPROVE]**: the template and rules now. The ten filled cards are approved later in one batch, as part of the
  D-G freeze.

### D-G — Criteria version freeze
**Frozen together as the "Screening Protocol v1" bundle:**
1. the operational REL table (REL-1 to REL-5, with D-A to D-E wording);
2. the 10 scope cards;
3. the reason-code list (existing codes + `REL_PRE_EVENT` + `NOT_AN_ARTICLE` usable at screening);
4. `SCREENING_INSTRUCTIONS.md`, updated to the blinded tool and these rules;
5. a reference to the codebook version in force (`PHASE2_ANNOTATION_CODEBOOK_draft-0.5`). This is recorded only; the
   codebook governs Phase 2, not screening, so freezing the screening protocol does not freeze or change it;
6. the decision-ledger entry listing every decision in this document with its approval date.

**Procedure:**
1. Draft the bundle.
2. The researcher reads and approves it.
3. Record a ledger entry: version `SP-v1`, date, approver role "R1-researcher".
4. Write a manifest of SHA-256 hashes for every file.
5. Commit to git (with the researcher's explicit permission at that time). The manifest hash is cited by every
   screening decision.

**Rules after the freeze:**
- **No change** to any bundle file during screening without a documented amendment.
- **An amendment** (`SP-v1.1` …) records:
  - the reason;
  - the exact change;
  - the date;
  - the number of decisions already made under the old version;
  - whether those are re-screened. The default is not to re-screen; they are reported by version.
- **Typo-level clarifications** that cannot change any decision are still logged as amendments, marked
  "non-substantive".
- **Legitimate trigger for a substantive amendment:** a recurring case the rules do not cover (a growing HOLD or
  UNCERTAIN pattern). It is never triggered by yield or by the re-screen result alone.

- **[APPROVE]**: the procedure.

---

## PART B — Syndication and near-duplicate grouping

**Evidence [FACT]:**
- **V1:** 733 records formed 517 content clusters (−29 %); E001 had 169 records but 50 bodies. The V1 S event effect
  fell by more than 80 % after deduplication. Syndication changes conclusions.
- **V2 exact clusters:** 108 clusters, 339 articles, 3 spanning events (after the soft-block cluster was removed).
- **T2:** the CNN/Scripps pair has Jaccard 0.90 and was flagged under *exploratory* τ 0.30/0.80, explicitly **not
  frozen**.
- **T3:**
  - the short-text containment fix reduced the T2 sample's review pairs from 13 to 3 (CNN/Scripps plus 2 same-topic
    Oscars teaser pairs at containment 0.31–0.33);
  - the UPI case shows different *updates* of one story, which must not be merged.
- **Documented procedure** (master protocol §1.4; QC protocol §12–13):
  - set τ once from a decile review;
  - automatic merges only for exact duplicates, or for J ≥ τ_high with a shared wire byline;
  - no cross-event merge unless the bodies are identical.

**Assessment of the 0.30/0.80 bands:** **not supported** as cutoffs. They rest on one reviewed pair and were labelled
exploratory. The defect is the evidence behind them, not the method. Use them only to bracket the calibration review,
never as the final τ.

**[REC] Treatment:**
1. **Exact duplicates** (identical normalised body, `content_cluster_id`): grouped automatically.
   - The **3 cross-event exact clusters** are reviewed manually once: they are either non-article pages or genuine
     multi-event items.
2. **Near-duplicates:** grouped **only by a logged human decision** (`dedup_decisions`, MERGE_SYNDICATION), **or** by
   rule when J ≥ τ_high *and* a shared wire byline is present.
   - Never merged: different updates of one story, or same-event articles with different text.
   - Never merged across events unless the bodies are identical.
3. **Thresholds by minimum calibration** (to be run in the implementation step, not now):
   - **Candidate pairs:** run LSH on the frozen text pool, with banding set to capture pairs from J ≈ 0.2 upwards.
   - **Review sample:** sample about 10 pairs per 0.1-wide J band from 0.2 to 1.0 (about 80 pairs [PROV, master
     protocol "e.g. 10 per decile"]). The researcher labels each pair: same story from the same originator, or not.
   - **τ_high** = the lowest band in which all reviewed pairs are the same story.
   - **τ_low** = the highest band with no same-story pairs. Pairs in τ_low ≤ J < τ_high go to review.
   - **Short texts:** use the approved containment rule.
   - **Record:** write τ to a dated, hashed file before any merge. It is never tuned per event.
   - **Single reviewer:** the QC protocol's "two reviewers on ≥ 20 %" is impossible. Record this as a limitation; do
     not substitute AI agreement.
   - **Workload estimate:** about 80 pairs at about 1 min [ASSUME], so about 1.5 h, plus the review band, which is
     unknown until the run.
4. **Order:** grouping happens **before** the frame freeze and sampling, because the sampling unit is the group.
5. **Independent sampling unit:** the **syndication group**, i.e. exact clusters joined by accepted near-duplicate
   merges. A singleton article is a group of size 1.
6. **Propagation:**
   - only one seeded-random representative per drawn group is screened (and later annotated);
   - for **exact** clusters, the decision propagates to the identical copies as logged rows (rule
     "PROPAGATED-EXACT-v1", citing the source screening ID); they are never presented as separate human decisions;
   - for **near-duplicate** members, it does **not** propagate as an article-level decision: those members are
     reported at group level only, because headlines and leads may differ.
7. **Logging:**
   - a `dedup_decisions` row per human merge or no-merge (evidence, J, containment, byline);
   - a group table at layer L3 with `group_id`, members, and the rule or decision IDs;
   - propagation rows in `qc_states` (decided_by RULE, with the source ID).
8. **Reporting, per event and in total:**
   - articles; exact clusters; syndication groups; the singleton share; the largest group; cross-event cases;
   - the number of human merge decisions;
   - a sensitivity check with τ moved by ±1 band (the QC protocol's planned "τ ± one step" sensitivity analysis) on group counts.

**[APPROVE]**: the treatment and the calibration procedure (the τ *values* are then set by that procedure, not
chosen freely).

---

## PART C — Sampling and workload

**The approach behind W-1 to W-5.** Draw one seeded random permutation of groups per stratum. Screen in that order
and stop when the stratum's target of relevant groups is reached, or when the stratum is exhausted.

The screened set is then a random prefix. The relevant groups found are a **simple random sample of the relevant
groups in that stratum**, because in a random order the first *m* relevant items are a simple random sample of all
relevant items. This removes the need to know the relevance yield in advance, which is unknown [FACT: no human yield
exists].

### W-1 — Screening scope

| Option | Assessment |
|---|---|
| Full screening of 4,079 | **Rejected as the default.** 62–71 h raw at 60 s per item [FACT, workload W1], and 73 % of the effort goes to E002 and E003, far beyond any annotation need. No approved document requires it, and the full-population relevance rate is not a research output. Fatigue late in the queue is a real risk. |
| A fixed-n probability sample screened completely | **Rejected.** n must be fixed through an unknown yield; it either under-delivers relevant units or wastes effort. |
| **Sequential probability sample** (random order, stop at the target), with a census of small events | **Recommended.** It is the approved v1.0 C1 "fixed random sample … from the complete pool", carried out sequentially. |

- **Rule:** for each event, screen in seeded random order until t_h relevant groups are reached or the stratum is
  exhausted. Events whose frame cannot meet t_h are screened completely (a census).
- **[APPROVE]**

### W-2 — Sampling unit
- **Article:** **rejected.** Syndicated copies would enter as independent units, which is the V1 failure.
- **Event-day:** **rejected as a unit.** Days are strata (W-4), not units.
- **Syndication group** (one seeded-random representative screened): **recommended.** It matches the independence
  unit in the QC protocol §13 and sampling design §2.
- **[APPROVE]** (consistent with Part B)

### W-3 — Event allocation of the relevant-group target T

| Option | Assessment |
|---|---|
| Proportional | **Rejected.** E004 would get about 0.3 % of T, so fewer than 2 units at T = 400. |
| Equal | **Rejected.** It cannot be met (E004 has 14 RELEVANCE_PENDING articles; E006 has 71), and it creates design weights differing about 17-fold [FACT, workload §6]. |
| **Proportional (by number of groups) with a minimum m_min, capped at what exists** | **Recommended.** This is the documented default. |

- **Rule:** t_h = max(m_min, round(T × G_h / G)), capped at the relevant groups that exist. G_h is the event's
  number of groups in the frozen frame.
- **Value of m_min:** **30 relevant groups** (or all that exist).
  - **Basis:** at n = 30, a per-event proportion has a worst-case 95 % Wilson half-width of about ±0.17 (arithmetic).
    That is the coarsest precision still usable for per-event description and leave-one-event-out folds.
  - **This is a precision judgement, not a power calculation.**
  - E004, and possibly E006, will fall below 30. They are labelled "limited events" and analysed descriptively.
- **Weights:** design weight w = G_h / n_h (groups in the frame / groups screened in the stratum).
  - Pooled population estimates are weighted; per-event estimates are unweighted within the event.
  - Unweighted pooled summaries are labelled as sample summaries.
- **[APPROVE]**: the rule and m_min = 30.

### W-4 — Stratification and randomisation
**Is there a conflict?** v1.0 C1 [approved framework] asks for "a fixed random sample per event-day". Explicit
fixed-size day strata give 70 cells, some with 0–3 groups, and over-represent quiet days. **[REC] Event =
explicit stratum; day = proportional sub-stratum through one interleaving rule.** This satisfies C1 without tiny-cell
targets.

1. **Strata:** event. Within the event, day d is the day of the group's earliest member `pubdate_best` (fixed rule).
2. **Order:**
   - within each event-day, take a seeded random permutation of groups (rank r = 1…N_hd);
   - give each group the key (r − U) / N_hd, with U a seeded uniform draw on [0, 1);
   - screen the event in ascending key order.

   At any stopping point, each day contributes in proportion to its size, and within a day the order is random.
   Selection is without replacement by construction.
3. **Seed:** fixed before the draw and not chosen: seed = the first 16 hex digits of
   SHA-256(frame-manifest hash + "PHASE1-DRAW-v1"). This rules out re-drawing until a sample "looks right".
4. **Reproducibility records:**
   - the frame manifest hash;
   - the seed derivation;
   - the code version hash;
   - the full order file per event;
   - the stopping point per event;
   - inclusion probabilities.
5. **Groups crossing strata:**
   - **across days:** handled by the earliest-member rule;
   - **across events:** only after the manual review of the 3 exact cross-event clusters; then one primary event per
     QC protocol §14–15, with the other links flagged MULTI_EVENT;
   - **near-duplicates** are never merged across events.
6. **Outlet cap k:** none at the screening stage (the simplest option). Report outlet concentration; any cap is a
   Phase 2/3 analysis decision.

- **[APPROVE]**: event/day design and seed rule.

### W-5 — Target and workload
**What cannot be determined now [FACT]:**
- no D-C power calculation exists, and none can be done before the pilot supplies prevalence, ICC and stability;
- the screening speed and the relevance yield are unmeasured.

**What follows:** **annotation is the binding constraint** (6–9 min per unit [PROV, A1]; V1 measured 5–7). The
screening target follows from the annotation target, never the reverse.

**Method:**
- T (relevant groups) = (H × 60 − n_rep × 7.5) / 7.5, where:
  - H = the annotation hours the researcher commits for Phase 2 D-C units;
  - n_rep = the repeat subset (≥ 80 [PROV, master protocol]);
  - 7.5 min = the midpoint of A1's 6–9 min [PROV].
- Screened groups ≈ T / yield. Yield is measured on the first 50–100 items, after which the workload estimate is
  recomputed.

**Arithmetic from documented per-unit times; H is the open input:**

| H (annotation hours) | T at 7.5 min (n_rep 80) | Screened at yield 0.60 / 0.90 [ASSUME yields] | Raw screening hours at 60 s [ASSUME speed] |
|---:|---:|---|---|
| 40 | 240 | 400 / 267 | 6.7 / 4.4 |
| 60 | 400 | 667 / 444 | 11.1 / 7.4 |
| 80 | 560 | 933 / 622 | 15.6 / 10.4 |

**[REC]**
- Take T from H.
- If no budget is fixed, use **T = 400 relevant groups** as the planning target. This is a feasibility choice
  matching about 60 h of annotation, not a scientific optimum.
- Pre-register a review of T after the Phase 2 pilot, because only the pilot supplies the inputs for a precision-based
  n.
- **The single decision needed:** H, or acceptance of T = 400.
- **[APPROVE]**

### W-6 — Intra-rater consistency re-screen
**Is it necessary?** Yes. It is the only consistency evidence available to a single screener, and it is cheap. It is
**intra-rater test–retest consistency**. It is not inter-rater reliability. It cannot detect a bias that repeats, and
it shows neither objectivity nor validity.

| Element | Recommendation |
|---|---|
| Size | 10 % of screened items, minimum 50 [PROV, master protocol]. At about 450–700 screened, that is 50–70 items. |
| Selection | simple random among items screened ≥ 7 days earlier; **not** stratified by first decision; stratified by event only if an event would otherwise get none |
| Delay | ≥ 7 days after the first decision |
| Blinding | new screening IDs; interleaved in random order into ongoing screening sessions (so screening must not finish before the re-screen starts); first decisions hidden; stored separately |
| Statistics | % agreement (Wilson 95 % CI); Cohen's κ labelled "intra-rater test–retest κ", noting its sensitivity to prevalence; positive- and negative-specific agreement; the full 3×3 table (RELEVANT / NOT_RELEVANT / UNCERTAIN); reason-code agreement among double exclusions |
| Disagreement | **the first decision stands** (fixed in advance). Disagreements are logged and never resolved afterwards. A systematic pattern is evidence for a D-G amendment, not grounds for silently recoding |
| Gate | none. Report descriptively. No documented basis exists for a screening-consistency cut-off, and inventing one would be fake precision |

- **Tooling:** the screening tool has no re-screen mode yet. It needs new IDs, a separate store, and hidden prior
  decisions.
- **[APPROVE]**

---

## PART D — Consolidated decision table

| Decision | Recommended choice | Alternatives rejected | Rationale | Operational rule | Approval |
|---|---|---|---|---|---|
| D-A Event scope | Anchor + direct developments explicitly connected anywhere in the text | Anchor only; episode; link required in headline/lead | Fits the register's narrowing; no structural selection | Main subject = anchor or an explicitly connected consequence/response, within the window; else REL_OFF_EVENT | Yes |
| D-B REL-2 role | Screening aid | Necessary; sufficient | REL-1 must govern; a gate selects on structure | REL-1 alone decides; no REL-2 evidence → read in full | Yes (confirm) |
| D-C Short items | No length criterion; reporting-sentence test for article vs non-article | Minimum paragraphs or words; no rule | Avoids length bias; gives junk a correct code | ≥ 1 reporting sentence → article (REL-1); none → NOT_AN_ARTICLE | Yes |
| D-D Pre-event | Conditional exclusion, new code REL_PRE_EVENT | Include all; exclude all; REL_OFF_EVENT + note | Keeps speculation out; reportable share | Main subject an outcome not yet happened → REL_PRE_EVENT; unclear → UNCERTAIN | Yes |
| D-E Round-ups | Digest test + plurality test | "Dominates"; ≥ 50 %; any material coverage | Operational without an arbitrary ratio | Digest → REL_MULTI_STORY; event not the largest single topic → REL_PASSING_MENTION | Yes |
| D-F Scope cards | One-page standard card, no outlet or presentation content | No cards; free-form notes | Prevents drift; auditable; no contamination | Template fields as in Part A; prohibited content list | Yes (template) |
| D-G Freeze | SP-v1 bundle, hashed, ledger entry, versioned amendments | Informal criteria; editing during screening | Decisions traceable to a fixed version | No change without an amendment record; decisions reported by version | Yes |
| Syndication | Exact = automatic; near-duplicates by human decision or τ_high + byline; τ by one calibration review | Adopting 0.30/0.80; article-level units; no grouping | V1: syndication reversed conclusions; τ unsupported by evidence | Group before the freeze; group = unit; propagate exact only | Yes (procedure) |
| W-1 Scope | Sequential random-order sample with stopping; census of small events | Full screening; fixed-n sample | Yields an SRS of relevant groups without knowing the yield; far less effort | Screen in seeded order until t_h relevant or exhausted | Yes |
| W-2 Unit | Syndication group | Article; event-day | Independence | One seeded-random representative per group | Yes |
| W-3 Allocation | Proportional by groups, m_min = 30, capped | Proportional; equal | Balances representativeness and per-event use | t_h = max(30, T·G_h/G), capped; weights G_h/n_h | Yes |
| W-4 Stratification | Event strata; day as proportional sub-stratum by interleaving; derived seed | 70 fixed-size cells; event-only random order | Meets v1.0 C1 without tiny cells; no seed shopping | Key (r − U)/N_hd; seed = SHA-256(frame hash + label) | Yes |
| W-5 Target | T from annotation hours; default T = 400 relevant groups; review after the pilot | Invented power calculation; screened-n target | Annotation is binding; no inputs for power exist | T = (60H − 7.5·n_rep)/7.5 | Yes (H or T) |
| W-6 Re-screen | 10 % (min 50), ≥ 7 days, blinded and interleaved, first decision stands, no gate | No re-screen; calling it reliability; an invented gate | The only consistency evidence possible | As in Part C | Yes |

---

## PART E — What actually blocks Phase 1 closure

### CRITICAL: before screening or the frame freeze
1. Approval of D-A to D-G, the syndication procedure and W-1 to W-6 (this document).
2. Ten filled scope cards, plus the SP-v1 bundle frozen.
3. Remaining record corrections:
   - 3 contact-for-full teasers → TEXT_PARTIAL_TEASER;
   - 4 body mismatches → BODY_MISMATCH after a manual check;
   - `Ae83a4393b3c45237` (archive copy is itself a script wall) → close as failed. **[APPROVE]** the code: UNREADABLE
     or TEXT_FAILED_NO_ARCHIVE;
   - the 3 cross-event exact clusters reviewed.
4. Syndication calibration (τ) and group building.
5. Frame freeze (manifest, hashes, final population table).
6. Screening tool changes:
   - accept the NOT_AN_ARTICLE and REL_PRE_EVENT codes;
   - order file;
   - instructions updated;
   - package rebuilt from the frozen frame.

### REQUIRED: for a defensible Phase 1 completion, not blocking the current technical work
7. The re-screen mode in the screening tool (needed only once the first items are ≥ 7 days old).
8. The intra-rater consistency report.
9. Recording the documented conflict between the event count (10) and v1.0 C1 (≥ 20) as a known design limitation in
   the Phase 1 report (master protocol D-1). This is not resolved by more collection here.
10. The final Phase 1 report and the closure ledger entry.

### NON-BLOCKING: documented as limitations
- 52 short texts: no separate pass is needed, because D-C gives the screener the NOT_AN_ARTICLE code.
- 151 headline / discovery-title differences.
- 225 paywall markers on texts of 150 words or more.
- 19 encoding artefacts.
- 1 capture dated a day before the recorded publication date.
- The `A54eba0abf46b223c` historical-snapshot warning.
- The 5 IndieWire texts that begin with form text.
- The disclosed overwrite of two audit files.
- Near-duplicate review by a single reviewer.
- No inter-rater screening reliability.
- No outlet cap at screening.

---

## PART F — Shortest defensible completion plan
Workload figures marked [ASSUME] are estimates; everything else is a known fact or a definition.

| # | Step | Output | Done when | Estimate |
|---|---|---|---|---|
| 1 | Researcher approvals | ledger entries for this document's decisions, H or T, the `Ae83…` code | every [APPROVE] item answered | — |
| 2 | Implement criteria and codes | REASON_CODES + QC §16 list + screening-tool code list updated; tests pass | tests green; validator valid on live tables | — |
| 3 | Draft the 10 scope cards + updated instructions; freeze SP-v1 | SP-v1 bundle + hash manifest | researcher approves cards; manifest written | cards about 3–5 h total [ASSUME] |
| 4 | Targeted corrections (3 teasers, 4 mismatches, `Ae83…`, 3 cross-event clusters) | one append-only batch of superseding rows; checkpoint | validator valid; checkpoint append-only | under 1 h [ASSUME] |
| 5 | Syndication: LSH run, calibration review, τ file, merges, groups | τ file (hashed), dedup_decisions, L3 group table, group report | τ recorded before any merge; every member in exactly one group | review about 1.5 h + review band [ASSUME] |
| 6 | Final QC and reconciliation; frame freeze | `L1_v1`/`L2_v1`/`L3_v1`/`L4_frame_v1` manifests; population table by event (articles → groups) | registry QC valid; counts reconcile | — |
| 7 | Finalise the sampling design from the frozen frame | t_h per event, per-day counts, weights formula, all recorded | design file hashed before the draw | — |
| 8 | Seeded order draw | order file per event, seed derivation, code hash | reproducible from the manifest + code | — |
| 9 | Rebuild and validate the blinded screening package | package from the frozen frame + SP-v1 | tool validation passes; blind fields only | — |
| 10 | Screening (sequential, stopping rule); measure speed and yield on the first 50–100 | decisions with version stamps; stopping points | every t_h met or stratum exhausted | at T = 400: 444–667 items, about 7–11 h raw at 60 s [ASSUME speed and yield] |
| 11 | Delayed intra-rater re-screen (interleaved, from day 7 onwards) | re-screen store; agreement report | 10 % (min 50) re-screened | about 1 h [ASSUME] |
| 12 | Final Phase 1 report | populations, groups, sample, weights, consistency, limitations (Part E) | report written and hashed | — |
| 13 | Formal closure | ledger entry "Phase 1 COMPLETE" by the researcher | researcher approval | — |

**Parallel work:** steps 3, 4 and 5 can run in parallel after step 2; step 11 overlaps step 10.

---

## PART G — Final recommendation

### MY RECOMMENDED DECISIONS
- **D-A:** anchor + direct developments explicitly connected to it *anywhere in the text*, within the window.
- **D-B:** REL-2 is a screening aid only; REL-1 alone decides.
- **D-C:** no length or paragraph criterion. Use the reporting-sentence test; non-articles → `NOT_AN_ARTICLE`.
- **D-D:** exclude items about outcomes not yet happened, under the new code `REL_PRE_EVENT`.
- **D-E:** digest test (→ `REL_MULTI_STORY`) plus plurality test (→ `REL_PASSING_MENTION`); no percentage threshold.
- **D-F:** a one-page standard scope card with no outlet or presentation content.
- **D-G:** an SP-v1 bundle frozen with hashes and a ledger entry; versioned amendments only.
- **Syndication:**
  - exact duplicates grouped automatically;
  - near-duplicates grouped by human decision, or by J ≥ τ_high plus a wire byline;
  - τ set by one ~80-pair band review;
  - groups built before the freeze;
  - only exact copies propagate decisions.
- **W-1:** sequential random-order sample with a stopping rule; small events as a census.
- **W-2:** the syndication group is the unit.
- **W-3:** proportional by groups with m_min = 30, capped; design weights G_h/n_h.
- **W-4:** event strata, day as an interleaved proportional sub-stratum, seed derived from the frame hash.
- **W-5:** T derived from annotation hours; default T = 400 relevant groups, reviewed after the pilot.
- **W-6:** a 10 % (min 50) blinded, interleaved re-screen after ≥ 7 days; the first decision stands; descriptive
  reporting only; called intra-rater consistency.

### RESEARCHER APPROVAL LIST
1. **The criteria package D-A to D-G as a whole.** This includes adding `REL_PRE_EVENT` and enabling
   `NOT_AN_ARTICLE` at screening.
2. **The syndication procedure** (the τ values then come from the review, not from a free choice).
3. **The sampling design W-1 to W-4 and W-6 as a whole**, including m_min = 30.
4. **W-5:** the annotation-hours budget H, or acceptance of T = 400.
5. **The code for `Ae83a4393b3c45237`:** UNREADABLE (recommended, as the archive copy is unreadable) or
   TEXT_FAILED_NO_ARCHIVE.

### NEXT EXECUTION COMMAND (scope only)
**"Implement approved Phase 1 decisions up to frame freeze." Its objective is to carry out steps 2–6 of Part F:**
- implement the approved reason codes and screening-tool code list, with tests;
- apply the targeted record corrections as one append-only batch with a checkpoint;
- run LSH, produce the calibration review sheet, and **stop for the researcher's pair labels**; then freeze τ and
  build the groups;
- draft the 10 scope cards and the updated instructions for approval.

It ends **before** the frame freeze, which requires approval of the cards and the τ file. It excludes the sampling
draw, the package rebuild and screening, which belong to the following command (steps 7–9).
