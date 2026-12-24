# V2-P1-T3 — Acquisition workflow validation (2026-11-24)

**Readiness: READY WITH DOCUMENTED LIMITATIONS.** The next task is full Phase 1 collection.

The tests here were small: 8 archived URLs, 1 event's queries, and synthetic dedup cases. Rates are indicative only.
No GDELT requests were made. `v2_dedup.py` is unchanged (SHA-256 re-verified).

**Correction to T2:** T2 reported 8/20 (40%) publisher retrieval failures. The CSV shows **7/20 (35%; Wilson 95% CI
18–57%)**: 403 ×4, robots.txt ×1, 429 ×1, 406 ×1. 13 URLs returned HTTP 200, not 12. The 8th *text* failure is
afr.com: HTTP 200, but a 67-word paywalled teaser. Task 1 therefore tests those 7 URLs plus afr.com. The T2 files are
left unchanged.

## 1. Archived-copy recovery (Internet Archive Wayback; `ARCHIVE_RECOVERY_RESULTS.csv`)
**Rule applied:**
- archived content is fetched only when the publisher failure was a **technical block of automated clients** (403,
  406, 429);
- for **explicit restrictions** (robots.txt disallow, paywall), the archived copy is only located, never fetched.

| Publisher | T2 failure | Copy exists (snapshot) | Recovery | Words | Usable / complete |
|---|---|---|---|---|---|
| eurweb.com | 403 | yes (2026-03-21) | RECOVERED | 546 | complete text; **off-event** (salary story) |
| afr.com | paywall teaser | yes (2026-03-16) | RESTRICTED_NOT_FETCHED | — | — (paywall respected) |
| aljazeera.com | robots.txt | yes (2026-03-19) | RESTRICTED_NOT_FETCHED | — | — (robots respected; a video page) |
| thenassauguardian.com | 429 | yes (2026-03-21) | RECOVERED | 689 | complete; on-event |
| newsweek.com | 406 | yes (2026-03-20) | RECOVERED | 595 | complete; **off-event**: the keyword appears only in a "Read more" link |
| thestar.com | 403 | yes (2026-07-29) | RECOVERED | 298 | complete; on-event |
| upi.com (07/29) | 403 | yes (2026-07-29) | RECOVERED | 167 | complete short wire story; on-event |
| upi.com (07/28) | 403 | yes (2026-07-28) | RECOVERED | 148 | complete short wire story; on-event |

**Findings:**
- **Copies exist for all 8 URLs.** Every snapshot was taken within about 1 day of publication.
- **Recovery worked for all 6 permitted fetches.** Start-to-end checks show complete article bodies.
- **Combined result:** publisher retrieval + archive fallback = **17/20** sample URLs with full article text (11 from
  the publisher, 6 from the archive). The other 3 are the afr.com paywall teaser, the aljazeera.com video page
  (robots.txt), and the yahoo.com short non-article page.
- **Limits:**
  - snapshots are a version near publication, not necessarily the first version;
  - paywall markers in archived HTML were noisy (2 false flags on complete texts);
  - Internet Archive content stays under the publisher's copyright; store it for research, never redistribute it.
- **Unexpected finding:** the two UPI URLs share one article number but contain **different updates** (Category 4,
  then Category 2). Treat them as separate versions; never deduplicate by a publisher's article number.

## 2. Query precision — E009 (window 2026-03-15 → 03-21; Global English + US National)
The relevance labels were assigned by Claude from titles only: **provisional, not human labels**. They are in
`E009_QUERY_SAMPLE_RELEVANCE_PROVISIONAL.csv` for the researcher to verify.

| Query | Matches | Sample (20): on-event / peripheral / off-event |
|---|---|---|
| Q0 original `"One Battle After Another" AND (Oscar OR Oscars)` | 1,775 | 4 / 9 / 7 |
| Q1 `title:"One Battle After Another"` | 0 (not a supported field) | — |
| Q2 `"One Battle After Another" AND ("Best Picture" OR "Academy Awards" OR "Paul Thomas Anderson")` | 1,663 | 3 / 8 / 9 |
| **Q3 `article_title:"One Battle After Another"`** | **282** | **15 / 4 / 1** |

**Findings:**
- **The cause:** the film title is also a common idiom ("one battle after another"), and a full-text match picks up a
  week of Oscar-adjacent celebrity coverage. Adding more context terms (Q2) does not help.
- **The improvement is meaningful.** A title field restriction (Q3) raises the on-event share from about 20% to 75%.
  The one off-event item is the idiom used in a politics headline.
- **The cost is recall.** Ceremony stories that don't name the film in the headline are missed. Size unknown.
- **Sampling caveat:** the Q0 sample came from the T2 list (Global English only); the Q2/Q3 samples came from page 1
  of a combined query.

Calls: 6 Media Cloud calls at ≥ 35 s spacing, with no errors and no rate limiting. Logs: `QUERY_PRECISION_*.json`.

## 3. Deduplication issue — `v2_dedup.classify_pair`
**Cause:**
- The `if short: return "REVIEW_SHORT_TEXT"` check comes **before** `if j < tau_low: return "DISTINCT"`, so every
  candidate pair involving a short body goes to review, whatever its similarity.
- In exhaustive mode every pair is a candidate: in T2, one 67-word teaser produced 12 of the 13 pairs.
- The docstring's intent ("REVIEW_SHORT_TEXT *if they collide*") was flagging similar short texts.

**Verdict:**
- **It is a genuine defect:** a review flood that carries no information.
- **The conservative motive is valid, however.** A teaser contained in a full article has low Jaccard (synthetic case:
  J = 0.17) only because of the length difference. So the obvious fix, swapping the checks, would **wrongly mark the
  teaser–full pair DISTINCT**. Verified on a synthetic case.

**Proposed minimal fix** (`proposed_dedup_fix/proposed_v2_dedup_short_text_fix.patch`; not applied):
- `classify_pair` gains an optional `containment` argument (default None, so callers that don't pass it see
  unchanged behaviour).
- For short pairs, `containment = |A∩B| / min(|A|,|B|)` (over the shingle sets). DISTINCT only if
  containment < τ_low; otherwise REVIEW_SHORT_TEXT.
- `find_near_duplicates` computes containment for short pairs.
- No new constants: it reuses the caller's τ_low, which is still unfrozen.

**Tests** (patched *copy* in the scratchpad; harness saved as `proposed_dedup_fix/run_patched_tests.py`):
**50/50 pass**, made up of the 43 existing Phase 1A tests and 7 new synthetic ones:
- unrelated short text → DISTINCT;
- teaser inside full article → REVIEW, where the naive swap gives DISTINCT;
- short near-copy → REVIEW;
- identical short texts → EXACT;
- two unrelated short texts → DISTINCT;
- shared-vocabulary short text → REVIEW (conservative);
- long-text paths unchanged, and the API backward compatible.

**A first run had 1 failure.** My "unrelated" fixture shared vocabulary with the long fixture (containment 0.264 ≥
0.25). That is conservative behaviour, not a defect. The fixture was replaced and the shared-vocabulary case kept as
its own test. The original harness is preserved in the scratchpad.

**Effect on the real T2 sample (information only):** 13 pairs → 3. The 3 left are the CNN/Scripps near-duplicate and
2 same-topic Oscars pairs with the teaser (containment 0.31–0.33).

**Status:** awaiting approval to apply.

## 4. Acquisition workflow (operational)
1. **Discovery.** Media Cloud `onlinenews-mediacloud`.
   - **Collections:** a fixed set, 9272347 (Global English) + 34412234 (US National), queried together. Record the IDs.
   - **Windows:** each event's window is anchor date → anchor + 6 days, inclusive, from `event_list.csv` as is.
2. **Query, per event.** Before collection, run the full-text query and the `article_title:` phrase variant: one
   count each plus a 20-title sample.
   - Use the variant with the higher on-event share.
   - Title restriction is the default when the key phrase is a common expression.
   - Record both queries, the counts, the sample and the choice.
3. **Capture.** Page through all results (token pagination, page size 100, ≥ 35 s between calls).
   - Save every raw response with its request and response times.
   - Store `id, url, title, media_name, media_url, publish_date, language, indexed_date` → `discovery_hits`.
   - Canonicalise the URL → `article_id`.
4. **Publisher retrieval** (robots.txt checked first; ≥ 3 s per request; one attempt; HTML saved with its SHA-256).
5. **Archive fallback.**
   - **Only** after a publisher 403/406/429/5xx/network error, or a soft block (HTTP 200 but no article text, without
     a paywall).
   - Use the Wayback snapshot closest to `publish_date`; fetch it with `id_` (the original archived page, without the
     Wayback toolbar).
   - **Never** after a robots.txt disallow or a paywall. Those are recorded TEXT_FAILED_ROBOTS / TEXT_PARTIAL_TEASER.
6. **Text source labels.** `retrieval_attempts.method` = PUBLISHER | WAYBACK, with `capture_id` = the snapshot
   timestamp. Each text snapshot carries `extractor = trafilatura 2.2.0` and the source method, so archived text is
   always distinguishable.
7. **QC (v2_lang + QC states).**
   - **Language:** a flag only, never an exclusion.
   - **Inclusion:** an English article body ≥ 150 words and on-event in the relevance screening.
   - **Exclusion reason codes (QC protocol §16):** REL_OFF_EVENT, TYPE_PRESS_RELEASE, NOT_AN_ARTICLE (e.g. video
     pages), TEXT_PARTIAL_TEASER, TEXT_FAILED_*, LANG_NON_ENGLISH.
   - **Event-keyword check:** body only. Keywords appearing only in link boilerplate don't count.
8. **Failed retrievals.** Every attempt gets a row, including failures, with the HTTP status, the outcome and the
   reason code. No failed URL is dropped from the registry.
9. **Duplicates.**
   - **Exact duplicates:** canonical URL (same article) and content cluster (identical text).
   - **Near-duplicates:** MinHash/LSH over all articles, not exhaustive mode.
   - **Thresholds:** τ is set from the first collected events, then frozen in a dated, hashed protocol file before
     sampling.
   - **Merges:** only via `dedup_decisions`. Cross-event and short-text pairs go to review.
   - **Versions:** different updates of one story (the UPI case) stay separate.
10. **Syndication.** Wire copies (AP/Reuters) are grouped into syndication groups from merge decisions. The group is
    the independence unit for sampling, splits and bootstraps.
11. **Provenance and freezes.**
    - **Saved:** raw API responses, HTML and Wayback HTML, every table in the Phase 1A schema, the validator report,
      and a freeze manifest (SHA-256 per file, code git hash) per collection batch.
    - **Kept internal:** text from publishers or the archive is not redistributed. Releases contain IDs and URLs only.

## 5. Readiness: READY WITH DOCUMENTED LIMITATIONS
**Limitations, all documentable; none undermines the design:**
1. **Paywalled and robots-disallowed outlets lose text** (2/20 in the sample). This may under-represent some outlets.
   It is recorded per URL and reported in the missingness diagnostics.
2. **Title-restricted queries trade recall for precision.** The choice is recorded per event and reported.
3. **Media Cloud's index changes over time.** Reproducibility comes from the stored snapshots, not from re-running
   queries.
4. **Archived text is a near-publication version** and is labelled by its source.
5. **Dedup fix pending approval.** Collection does not need it, because dedup runs after acquisition; it should be
   applied before the dedup stage.
6. **Day-0 check:** read the Media Cloud and Internet Archive terms of use once before the first batch, and record the
   outcome. This is a check, not a known blocker.

## 6. Files
- **Created:**
  - `scripts/v2_phase1/acquisition_validation_t3_20261124.py`;
  - in this folder:
    - `ARCHIVE_RECOVERY_RESULTS.csv`, `ARCHIVE_RECOVERED_TEXT.jsonl` (archived publisher text: internal use only);
    - `QUERY_PRECISION_LOG.json`, `QUERY_PRECISION_SAMPLES.json`, `QUERY_PRECISION_Q3_ARTICLE_TITLE.json`;
    - `E009_QUERY_SAMPLE_RELEVANCE_PROVISIONAL.csv`;
    - `proposed_dedup_fix/` (patch and test harness);
    - this report.
- **Modified:** none. `v2_dedup.py`, the T2 outputs, V1, the event list and the codebook are unchanged.
