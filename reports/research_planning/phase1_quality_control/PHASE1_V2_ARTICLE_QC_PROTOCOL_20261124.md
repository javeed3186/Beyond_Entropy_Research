# Phase 1 (V2) — Article Quality-Control Protocol (design, 2026-11-24)

> **PLANNING / DESIGN — NOT VALIDATED, NOT IMPLEMENTED, NOT APPROVED FOR EXECUTION.**
> - No data, API call, collection, annotation or code change was made.
> - The running GDELT audit was not touched.
> - Every threshold carries a category:
>   - **[A]** theoretically justified;
>   - **[B]** provisional pending the pilot;
>   - **[C]** requires an empirical audit before any value is set.
> - The protocol counts as validated only after the pilot in §22.

**Aligned with:**
- `dataset_architecture/V2_DATASET_ARCHITECTURE_AND_PROVENANCE_DESIGN_2026-11-24.md` (tables, append-only decisions);
- `source_feasibility/…` (discovery sources);
- codebook draft-0.5 Part A §6–7 (insufficient-evidence codes and edge cases);
- plans v1.0/v1.1.

## 0. Principles
1. **Article quality ≠ publisher credibility.**
   - QC judges whether a record is a usable, correctly identified, event-relevant article text.
   - It never judges whether the outlet is reputable or the content true.
   - Prestige does not grant eligibility, and outlet type is not a reason to exclude.
2. **No veracity information** enters any QC decision, and **no S/F/D/RS construct judgement** is made at QC.
   Screeners record no construct impressions.
3. **Nothing is deleted.**
   - Every record keeps its raw response, raw HTML and every extracted snapshot.
   - Exclusion is a decision row with a reason code.
   - Decisions are reversible by superseding rows.
4. **Rules over judgement where possible.** Where human judgement is needed, it is double-screened on a subset to
   measure QC agreement.
5. **Leakage:** QC runs before any annotation sample or split is drawn. QC screeners are never Phase 2 annotators for
   the same units, and they never see model outputs.

## 1. Article–event relevance
| Code | Criterion | Category |
|---|---|---|
| REL-1 | The article's **main subject** is the event as defined in the event register (who, what, where, when); a passing mention is not enough | [A] (main-subject rule; the V1 relevance problems: off-event items, multi-story pages) |
| REL-2 | Operational test: the event (or its defining actor and action) appears in the headline **or** the first 3 paragraphs, **and** ≥ 1 further body paragraph concerns it | [B] (paragraph counts provisional) |
| REL-3 | Follow-up and consequence pieces count if the event is their main subject | [A] |
| REL-4 | Round-ups and "what you need to know" pieces count only if a single main story dominates, otherwise MULTI_STORY (codebook §7) | [A] |
| REL-5 | Keyword match alone (discovery) is never sufficient | [A] |

**Procedure:**
- An automated pre-screen flags candidates (keyword-in-lead, entity match). It **never excludes**.
- A human relevance screen decides, with double screening on ≥ 20 % for an agreement estimate [B].

## 2. Identity and source verification
| Check | Rule | Category |
|---|---|---|
| ID-1 | final URL after redirects is recorded; `<link rel=canonical>` used if on the same registrable domain | [A] |
| ID-2 | outlet resolved to `outlet_id` via the domain alias table; unknown domain → OUTLET_UNRESOLVED (flag, not exclusion) | [A] |
| ID-3 | aggregator or mirror pages (republishing others' content without attribution) are flagged AGGREGATOR. The original is sought via a syndication match. Kept if the original is unavailable, with the flag | [B] |
| ID-4 | press releases (wire PR services, corporate or government releases) are identified by domain list + text cues → type PRESS_RELEASE | [B] |

## 3. Date and time window
| Rule | Category |
|---|---|
| DT-1 `pubdate_best` from page metadata (JSON-LD `datePublished`, `article:published_time`), falling back to the discovery date, then the archive capture date; `pubdate_basis` recorded | [A] |
| DT-2 eligible if `window_start ≤ pubdate_best < window_end` (window from the event register) | [A] |
| DT-3 updated articles: the publication date governs eligibility; the modification date is recorded | [A] |
| DT-4 date conflicts > 24 h between sources → DATE_CONFLICT (HOLD for review) | [B] |
| DT-5 timezone: convert to UTC; date-only values are treated as 00:00 local → UTC with a flag | [A] |

## 4. Article types
Types are recorded (`article_type`), stratified and flagged. They are excluded only where the type cannot carry the
constructs.

| Type | Policy | Reason / category |
|---|---|---|
| News report | INCLUDE | [A] |
| Analysis / explainer | INCLUDE, type flag | [A] |
| Opinion / editorial / column | INCLUDE, type flag OPINION (codebook §7 annotates normally) | [A]; stratified reporting |
| Live blog / rolling updates | INCLUDE if a single main story exists in the captured snapshot (codebook §7); snapshot timestamp recorded; else MULTI_STORY | [A] |
| Wire copy / syndicated | INCLUDE, linked to its syndication group (§13) | [A] |
| Press release | EXCLUDE from the main frame (not journalistic presentation) → reason TYPE_PRESS_RELEASE; kept in the registry | [A] |
| Blog (non-journalistic personal) | EXCLUDE (TYPE_NON_NEWS) unless the outlet is a news organisation's blog section | [B] |
| Video / podcast page with a short caption | NOT_AN_ARTICLE unless the text forms an article (codebook §7) | [A] |
| Photo gallery | NOT_AN_ARTICLE unless the captions form the article | [A] |
| Index / tag / search / homepage | NOT_AN_ARTICLE | [A] |
| Sponsored / advertorial | EXCLUDE (TYPE_SPONSORED) | [A] |
| Transcript (TV/radio) | separate type; excluded from the main frame (different medium); kept for the H-CM study | [A] |

## 5–6. Usable text, completeness and extraction quality
| Check | Rule | Category |
|---|---|---|
| TX-1 | the headline is present and not a site name or tagline | [A] (V1 record 487 problem) |
| TX-2 | body word count ≥ N_min, with N_min = **[C]** set from the pilot length distribution. Short items are **not** excluded automatically; the codebook allows very short texts | [C] |
| TX-3 | truncation: body ends mid-sentence or with "Read more / subscribe" cues → TRUNCATED flag; HOLD for recovery | [B] |
| TX-4 | extraction success = body text present and boilerplate share below τ_bp **[C]** | [C] |
| TX-5 | headline–body mismatch (the body is a different story; V1 example: extracted body unrelated to the headline) → BODY_MISMATCH (human check) | [A] |
| TX-6 | corrupted or encoding text (mojibake rate above τ_enc **[C]**) → UNREADABLE | [C] |

## 7. Paywalls, missing text, inaccessible pages, partial extraction
**Recovery order:**
1. publisher;
2. Wayback (closest capture **on or before** pubdate + 2 days [B]);
3. CC-NEWS.

Every attempt is logged (`retrieval_attempts`).

**Outcomes:**
- **TEXT_OK.**
- **TEXT_PARTIAL (teaser only):** the headline is usable, the body is not. It is kept in a **teaser stratum**, outside the
  main frame (D, S_body and RS need the body). This is recorded for the missingness diagnostics.
- **TEXT_FAILED:** reason code PAYWALL | HTTP_ERROR | BLOCKED_ROBOTS | NO_ARCHIVE.

**Paywall circumvention:** none, beyond public archive captures. Robots and terms are recorded.

## 8. Boilerplate and contamination
- **Removal:** extractor (Trafilatura, versioned) plus a rule list for residue:
  - newsletter prompts;
  - "related stories";
  - cookie and subscription text;
  - author bios;
  - agency footers.
- **Original kept:** raw HTML and the raw extract are stored. The cleaned text is a **derived snapshot**, recorded with
  its rule-list version and character offsets removed.
- **Contamination flags:**
  - CONTAM_ADS (promotional blocks; V1 example: embedded newsletter adverts);
  - CONTAM_OTHER_STORY;
  - CONTAM_COMMENTS.

  Severe contamination → re-extraction or HOLD.

## 9. Language policy
| Rule | Category |
|---|---|
| LG-1 Main frame: English original text | [A] (codebook and annotators work in English) |
| LG-2 Language identification on the cleaned body (tool **to be chosen**; none installed); confidence below τ_lang [C] → HOLD | [C] |
| LG-3 Publisher-provided English editions of foreign outlets: INCLUDE, flag TRANSLATION_PUBLISHER (codebook §7 TRANSLATION) | [A] |
| LG-4 Machine translation by the project: **not used** for the main frame; non-English articles → reason LANG_NON_ENGLISH (kept in the registry) | [A] |
| LG-5 Mixed-language bodies: majority-English with quoted non-English passages → INCLUDE, flag | [B] |

## 10. URL canonicalisation
As specified in the architecture §F.1:
- lower-case the host;
- strip `www.`, fragments and tracking parameters (versioned list);
- normalise the trailing slash;
- resolve redirects;
- AMP → canonical.

Tests in §24. Two canonical URLs with an identical body are handled by §11, not by URL rules.

## 11. Exact duplicates
`content_cluster_id` = sha256(normalise(body)) (the V1 rule); `input_group_id` = headline + body.

Same canonical URL discovered by two sources → one article with both discovery flags. Same body under different URLs
→ a cluster, with members kept.

## 12. Near-duplicates
- **Method:** MinHash over character 5-gram shingles of the cleaned body, after wire-boilerplate stripping.
- **Thresholds:** τ_high and τ_low are **[C]**, fixed on the pilot gold pairs (§22) **before** frame construction.
- **Minimum length:** below the minimum body length for matching [B], exact matching only.
- **Outputs:** candidate pairs with similarity values.

## 13. Syndication detection and human review
| Signal | Use |
|---|---|
| near-duplicate J ≥ τ_high + shared wire byline (AP, Reuters, AFP, PTI, ANI …) | automatic MERGE_SYNDICATION candidate (rule basis) |
| τ_low ≤ J < τ_high, or J ≥ τ_high without a byline | **human review** (two reviewers on ≥ 20 % for agreement) |
| headline-only differences on an identical body | same content cluster; different input groups (D and S_head vary) |
| edited syndication (localised leads, trimmed endings) | review; MERGE if the core body is the same story from the same originator |

- **False-positive safeguards:** no cross-event merges unless the bodies are identical (architecture §F.4). Every
  decision gets a `dedup_decisions` row with evidence.
- **Use:** syndication groups are the independence unit (frame caps, splits, bootstraps).

## 14–15. Multi-event articles and article–event linkage
- **Linkage:** an article is linked to an event if REL-1/REL-2 hold for that event. **Multi-linkage is allowed** in the
  registry (`articles.event_ids` list).
- **Main frame:** each unit is assigned to **one primary event** by a deterministic rule:
  1. the event named in the headline;
  2. else the event with the most body paragraphs;
  3. a tie → HOLD for review.

  The other links are kept (flag MULTI_EVENT).
- **Sensitivity:** exclude MULTI_EVENT units.
- **Splits:** a unit's event-disjoint split key is its primary event, and multi-event units are kept out of
  event-held-out test sets unless all their events are in the test fold [A].

## 16. QC states and reason codes
**State machine** (stored as append-only `qc_state` rows; `articles.status` is derived):
```
DISCOVERED → URL_CANONICAL → FETCH_PENDING → {TEXT_OK | TEXT_PARTIAL | RECOVERY_PENDING → TEXT_OK/TEXT_FAILED}
TEXT_OK → AUTO_QC (flags) → RELEVANCE_PENDING → {ELIGIBLE | INELIGIBLE | HOLD}
ELIGIBLE → DEDUP_ASSIGNED → FRAME_ELIGIBLE | FRAME_EXCLUDED
HOLD → (review) → ELIGIBLE | INELIGIBLE      (any state may be superseded with a reason)
```
**Exclusion reason codes:**

| Group | Codes |
|---|---|
| Relevance | REL_OFF_EVENT, REL_PASSING_MENTION, REL_MULTI_STORY |
| Type | TYPE_PRESS_RELEASE, TYPE_NON_NEWS, TYPE_SPONSORED, TYPE_TRANSCRIPT, NOT_AN_ARTICLE |
| Date | DATE_OUT_OF_WINDOW, DATE_UNRESOLVED |
| Text | TEXT_FAILED_PAYWALL, TEXT_FAILED_HTTP, TEXT_FAILED_ROBOTS, TEXT_FAILED_NO_ARCHIVE, TEXT_PARTIAL_TEASER, BODY_MISMATCH, UNREADABLE, CONTAM_SEVERE |
| Language | LANG_NON_ENGLISH, LANG_UNCERTAIN |
| Identity | DUPLICATE_URL (merged, not excluded) |

**Flags (not exclusions):** OPINION, LIVE_BLOG, AGGREGATOR, OUTLET_UNRESOLVED, TRANSLATION_PUBLISHER, MULTI_EVENT,
TRUNCATED, CONTAM_ADS, DATE_CONFLICT, SHORT_TEXT.

## 17. Reviewer decision logging and adjudication
- **Each human decision records:** reviewer role ID (pseudonymous), rule IDs applied, evidence (span or offsets),
  decision, timestamp, and the time spent.
- **Double screening:** ≥ 20 % of RELEVANCE and syndication decisions [B]. Agreement is reported as Krippendorff's α
  (nominal) or percentage agreement with a CI.
- **Disagreements:** resolved by a third reviewer or by documented discussion. The original decisions are retained.
- **QC reviewers** must not have seen V1 AI labels for the same items (not applicable to new V2 articles), and are not
  Phase 2 annotators of the same units.

## 18. Sampling-frame eligibility
FRAME_ELIGIBLE = ELIGIBLE ∧ in window ∧ English ∧ main-frame type ∧ TEXT_OK (not teaser) ∧ dedup-assigned. The frame
unit is the input group or content cluster, as in V1 (per construct).

**Two-stage design to keep human screening feasible:**
1. Stage 1: automated QC on **all** discovered records.
2. Stage 2: human relevance screening on a **random order** of Stage-1-passing units per event-day, continued until the
   target frame size per stratum is reached **or** the pool is exhausted.

Screening order and stopping are recorded, so inclusion probabilities can be computed.

## 19. Source-specific problems (to check per source)
| Source | Known or expected problem | Check |
|---|---|---|
| GDELT DOC | caps; machine language tags; mixed site types (aggregators, local mirrors); multilingual noise (V1: Bengali, Hindi, Spanish items) | slice-cap flags; our own language ID; aggregator flag |
| Media Cloud | US-heavy collections; dominance of particular domains (V1: inquirer.com); metadata only | outlet concentration diagnostics; per-source strata |
| Wayback | capture timing (later edits); missing captures | capture-to-pubdate lag recorded; method stratum |
| CC-NEWS | crawl coverage gaps; HTML variants | method stratum |
| Publisher fetch | paywalls, consent walls, JavaScript-rendered bodies | recovery logged; failure codes |

## 20. Missingness and source-bias diagnostics (reported per event, source and outlet type)
- the funnel: discovered → canonical → text OK → eligible → frame (counts, with reason-code breakdown);
- text-failure rate by outlet type, source and language; paywall share;
- recovery-method share, and construct-relevant comparisons by method (length, article type);
- discovery-source overlap (A-only, B-only, A∧B);
- outlet concentration (top-k share, effective number of outlets), compared with the matched volume where available;
- the teaser stratum's size and its outlet distribution (who is missing because of paywalls).

## 21. Sensitivity analyses for QC decisions (pre-registered)
- exclude vs include OPINION, LIVE_BLOG and AGGREGATOR flags;
- exclude MULTI_EVENT units;
- alternative N_min (± one pilot-derived step);
- near-duplicate τ ± one step (cluster counts and downstream estimates);
- recovered texts excluded;
- primary-event assignment alternative (all links vs primary only);
- for each, the Phase 3 and Phase 6 primary estimates are recomputed and the differences reported.

## 22. QC pilot (design)
- **Scope:** the 2-event collection pilot (V2-P1-T3), after approval.
- **Gold set:** a random sample of about 200 discovered records [B] plus all near-duplicate candidate pairs above
  τ_low, up to about 150 pairs [B].
- **Two independent screeners:** relevance, type, text usability and syndication.
- **Measures:**
  - QC agreement (α) per decision type;
  - the automated pre-screen's sensitivity and specificity against the human relevance judgement;
  - extraction quality against manual inspection;
  - time per item.
- **Used to set the [C] values:** N_min, τ_bp, τ_enc, τ_lang, τ_low, τ_high.
- **Output:** the QC pilot report. The protocol is labelled "pilot-tested" only after it.

## 23. Operational checklist (per record)
1. URL canonicalised; outlet resolved, or flagged.
2. Publication date resolved; in window; basis recorded.
3. Text fetched; if failed, recovery chain attempted and logged; final state TEXT_OK / PARTIAL / FAILED with a code.
4. Headline valid; body not mismatched; truncation and contamination checked; cleaned snapshot stored with the
   rule-list version.
5. Language identified; English or publisher translation; otherwise coded.
6. Article type assigned; type policy applied.
7. Relevance judged (REL-1, REL-2); primary event assigned; multi-event flag.
8. Exact and near-duplicate status assigned; syndication decision logged if reviewed.
9. Frame eligibility derived; every exclusion has a reason code.
10. No construct impressions, veracity information or model outputs consulted.

## 24. Implementation plan and test cases (not implemented)
| Step | Component | Tests (synthetic fixtures only) |
|---|---|---|
| Q1 | reason-code and state tables + transition validator | illegal transitions rejected; every exclusion has a code |
| Q2 | URL canonicaliser | `HTTPS://WWW.Example.org/a/?utm_source=x#top` → `https://example.org/a`; AMP → canonical; redirect chain kept |
| Q3 | date resolver | JSON-LD vs meta conflict → DATE_CONFLICT; timezone conversion; out-of-window boundary at the exact end time |
| Q4 | text-quality checks | site-name headline → TX-1 fail; truncated "Subscribe to read" → TRUNCATED; mojibake fixture → UNREADABLE |
| Q5 | type classifier (rules) | press-release fixture; gallery fixture; live-blog single vs multi-story |
| Q6 | language identification wrapper | English, Spanish, mixed fixtures; low-confidence → HOLD |
| Q7 | exact and near-duplicate | identical body → same cluster; trimmed wire copy → candidate; different stories with a shared boilerplate → not merged after stripping |
| Q8 | multi-event assignment | headline-named event wins; tie → HOLD |
| Q9 | funnel and diagnostics report | counts reconcile across states |

## Contradictions and alignment notes with existing V2 plans
1. **Architecture `articles.status` enum is too coarse** for this state machine. Proposed: add a `qc_states` table
   (append-only) and derive `status`. This is an extension, not a conflict.
2. **The teaser rule.** The codebook allows S_head scoring on teaser-only items, but the QC main frame excludes them,
   because D, S_body and RS need the body. Resolution: keep teasers in a separate stratum (not sampled for the main
   study) and report them in the missingness diagnostics.
3. **Sampling (v1.0 C1: "a fixed random sample per event-day from the complete pool")** needs the eligible pool, but
   human relevance screening of the full pool may be infeasible. The two-stage design in §18 keeps inclusion
   probabilities computable. This needs explicit adoption in the pre-registration.
4. **Language-identification tool:** unresolved in the architecture (§J) and here. A decision is required before the
   pilot.
5. **No contradiction** with v1.1 R1 (E1 sampling of one item per content cluster applies to the benchmark), or with
   the leakage controls.
