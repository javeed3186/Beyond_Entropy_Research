# V2-P1-T2 — Media Cloud feasibility test (2026-11-24)

**Decision: CONDITIONAL GO.** Media Cloud is usable as the primary V2 *discovery* source, under the conditions in
§10. Publisher-level text retrieval is the gap: it needs one defined supplementary source (an archived copy of the page).

All evidence is in this folder. The test was small: 2 events, 8 Media Cloud calls, 20 URLs fetched. Every rate below
comes from that sample and is **indicative only**.

## 1. Purpose
To decide on evidence whether Media Cloud can be the primary article-discovery source for V2, after GDELT was dropped
because of persistent rate limiting. No GDELT requests were made.

## 2. Events (from `event_list.csv`, unchanged)
| Event | Name | Window (inclusive) | Why selected |
|---|---|---|---|
| E009 | One Battle After Another wins Best Picture at the 2026 Academy Awards | 2026-03-15 → 2026-03-21 | **High volume:** 2,732 English GDELT matches (T1); V1 hit its 200 cap |
| E006 | Hurricane Genevieve reaches Category 5 | 2026-07-27 → 2026-08-02 | **Lower volume:** 132 English GDELT matches; V1 not capped (135), so it is a reference point |

The window is the anchor date plus 6 days, both ends inclusive: the same 7 days as the T1 audit. Returned
publish dates fell inside both windows.

## 3. Access and authentication
| Check | Result |
|---|---|
| Credentials | `MEDIACLOUD_API_KEY` present in the environment (value not read into any file) |
| Authentication | **OK**; account group `api_access` |
| Quota (from profile) | 10,000 searches per week on `onlinenews-mediacloud` |
| Client | official `mediacloud` 5.1.0 (already installed in `.venv`; no install made); base `https://search.mediacloud.org/api/`; client-side limit 2 requests/min |
| Blockers | none. **Finding:** collection 1 (the V1 collector's default) does not exist (Directory HTTP 404) |

## 4. Queries and parameters
- **Platform:** `onlinenews-mediacloud`.
- **Collections:** main = 9272347 *Global English Language Sources* (featured, 1,602 sources); comparison = 34412234
  *United States – National* (featured, 246 sources).
- **Queries:**
  - E009: `"One Battle After Another" AND (Oscar OR Oscars)` (the V1 GDELT query, with the plural added);
  - E006: `"Hurricane Genevieve"` (identical to V1).
- **Calls:** `story_count` on both collections; `story_list` with page_size 100, at most 2 pages, then 1 identical
  repeat of E009 page 1. Calls were spaced ≥ 35 s.

Exact parameters and timestamps: `DISCOVERY_REQUEST_LOG.json`. Script:
`scripts/v2_phase1/mediacloud_feasibility_test_20261124.py`.

## 5. Discovery results
| | E009 | E006 |
|---|---|---|
| Matches, Global English | 1,485 | **24** |
| Matches, US National | 746 | **79** |
| Stories retrieved | 200 (2 pages; more pages available) | 24 (1 page; complete) |
| Pagination | token-based; worked | single page |
| Repeat of page 1 | same 100 IDs, same order | — |
| Unique URLs, raw / canonical | 200 / 199 (BBC tracking parameters collapsed) | 24 / 24 |
| Outlets | 83 (39 with one story) | 17 |
| Share of top-5 outlets; HHI | 0.21; 0.021 | 0.46; 0.069 |
| Language metadata | 174 en, 26 non-English (ro, zh, vi, sq, tl, de, fr) | 24 en |
| Film name in title | 17/200 | 11/24 have "Genevieve" in the title |

Metadata returned per story: `id, url, title, media_name, media_url, publish_date, language, indexed_date`. No text.

**Key findings:**
1. **Collections only partly overlap.** E006 has 3× more matches in US National than in Global English, so a single
   collection under-covers. Counts are matches, not a measure of coverage.
2. **The "Global English" collection is not English-only.** 13% of E009 stories carry non-English language metadata.
3. **The E009 query is imprecise.** Most retrieved stories do not name the film in the title. In the sample, several
   were off-event because the word "Oscar" also appears in unrelated stories (airline awards, a sports story, a press
   release).

## 6. Publisher-level retrieval and extraction (20 URLs: seeded random 10 per event; `.venv-v2`, Trafilatura 2.2.0)
| Outcome | n | Detail |
|---|---|---|
| Extracted, ≥ 150 words | 11 | 230–833 words |
| Short or partial | 2 | afr.com (paywall marker, 67 words); yahoo.com (69 words, Chinese) |
| Blocked, HTTP 403 | 4 | eurweb.com, thestar.com, upi.com ×2 |
| Disallowed by robots.txt (not fetched) | 1 | aljazeera.com |
| HTTP 429 from the publisher | 1 | thenassauguardian.com |
| HTTP 406 | 1 | newsweek.com |
| Removed (404/410) | 0 | — |

- **Retrieval failures:** 8/20 URLs (40%; Wilson 95% CI 22–61%) gave no text from the publisher.
- **Language flags among the 11 extracted:** 2 were non-English, dw.com (Romanian) and philstar.com (Tagalog), with
  LANG HOLD flags; nothing was excluded. The yahoo.com short page was also non-English (Chinese).
- **Usable on-event text:** 9/20 passed a lenient provisional check (≥ 150 words, event keyword in the text, LANG_OK).
  Judging by titles, though, only about **4/20 are clearly on-event, English, full text**: E006 cnn.com (Category 5),
  ctvnews.ca and thenews.com.pk; E009 indiatimes.com. Four more E006 items are heat-dome stories that mention
  Genevieve in passing. These relevance judgments are mine (Claude's), made from titles. **They are not human labels.**

## 7. QC and duplication (Phase 1A modules, read-only)
- **Exact duplicates:** 1 URL duplicate (BBC tracking parameters) and no exact duplicate texts in the sample.
- **Syndication across outlets in the story lists (identical titles):**
  - an AP Oscar-ratings story under 6 outlets;
  - an AP Genevieve story under 4 outlets;
  - a heat-dome story under 3 outlets.

  In the extracted sample, cnn.com and scrippsnews.com have near-identical bodies (Jaccard 0.90): a near-duplicate
  proposal under the exploratory τ 0.30/0.80, which are **not frozen**.
- **Phase 1A observation (not changed):** `v2_dedup.classify_pair` marks *every* pair involving a short text as
  REVIEW_SHORT_TEXT, even when the similarity is about 0. Here one short item produced 11 of the 13 review pairs. Fixing
  this needs approval.

## 8. Limitations
| Area | Status |
|---|---|
| Rate limits / quota | **Tested:** no Media Cloud 429 at ≥ 35 s spacing. **Documented:** 10,000 searches per week |
| Reproducibility | **Tested:** page 1 identical within minutes. **Not tested:** stability across days; the index keeps adding stories (`indexed_date`), so every query must be snapshotted with its date and the raw response |
| Coverage | depends on the collections chosen; querying several collections at once is documented in the API but **not tested** |
| Text | Media Cloud returns metadata and URLs only; text depends on publishers (40% failure in the sample) |
| Licensing / terms | **Not reviewed in this test:** Media Cloud terms of use, and publisher copyright for storing and redistributing text. Required before full collection |
| Sample size | 2 events and 20 fetched URLs: all rates have wide uncertainty |

## 9. Evaluation
| Metric | Evidence |
|---|---|
| API accessibility | works; no blocker |
| Authentication | API key (present); `api_access` group |
| Queries attempted | 8 calls (4 counts, 3 list pages, 1 repeat); 0 errors |
| Results returned | E009 1,485 / E006 24 (Global English); 746 / 79 (US National) |
| Unique URLs | 199 / 200 and 24 / 24 (canonical) |
| Pagination | token pagination worked (E009, 2 pages) |
| Publisher diversity | E009 83 outlets / 200; E006 17 / 24 |
| Outlet concentration | top-5 share 0.21 (E009), 0.46 (E006) |
| Article retrieval success | 12/20 HTTP 200; 8/20 blocked, robots-disallowed, rate-limited or errored |
| Usable extracted text | 11/20 ≥ 150 words; about 4/20 clearly on-event English full text (title judgment by Claude) |
| Extraction failure rate | 2 of the 12 fetched pages gave short or partial text |
| Duplicate observations | 1 URL duplicate; 0 exact text duplicates |
| Syndication observations | AP wire stories repeated across 3–6 outlets; 1 near-duplicate pair at Jaccard 0.90 |
| Event coverage | high-volume event well represented; the low-volume event depends strongly on the collection |
| Rate limits / quota | none hit; 10,000 per week |
| Reproducibility | short-term identical; long-term untested |
| Operational burden | low for discovery; moderate to high for text (blocks, paywalls, relevance screening) |
| Licensing / access | Media Cloud and publisher terms not yet reviewed |

## 10. Decision: CONDITIONAL GO
Media Cloud worked where GDELT failed: access, quota, pagination and short-term reproducibility, with broad outlet
diversity. It can be the primary **discovery** source, on these conditions:
1. **Collections:** query a fixed, documented set (at least Global English + US National), not one collection, and
   deduplicate URLs across them.
2. **Query precision:** each event's query must be precision-checked before collection. E009-style keyword queries
   need tighter terms (e.g. title-field or phrase constraints), with relevance screening recorded as QC decisions.
3. **Language:** keep using the language QC flag. The collection metadata alone is not enough.
4. **Snapshots:** store each query's raw responses with dates, because the index changes over time.
5. **Text retrieval — the one supplementary source required:** about 40% of the sampled URLs could not be fetched from
   the publisher (403, robots.txt, 429, paywall). The specific gap is **text for URLs that Media Cloud found but
   publishers block**. An archived-copy source (e.g. Internet Archive Wayback, already the `WAYBACK` method in the
   architecture) must fill it. That source has not been evaluated here.
6. **Terms:** the Media Cloud terms and the text-storage terms must be reviewed before full collection.

## 11. Recommended acquisition strategy
- **Discovery:** Media Cloud over a fixed multi-collection set, with per-event precision-checked queries and stored
  snapshots.
- **Text:** the publisher first, robots.txt respected; then an archived copy for failures.
- **QC:** QC and deduplication with the Phase 1A layer; syndication groups as the unit.

The next step needs your decision; nothing has been started.

## 12. Files
- **Created:**
  - `scripts/v2_phase1/mediacloud_feasibility_test_20261124.py`;
  - in this folder:
    - `DISCOVERY_REQUEST_LOG.json`, `DISCOVERY_SUMMARY.json`;
    - `E009_stories.json`, `E006_stories.json`;
    - `EXTRACTION_SAMPLE_RESULTS.csv`, `EXTRACTED_TEXT_SAMPLE.jsonl` (publisher text: do not redistribute or commit
      without a terms review);
    - `QC_REPORT.json`;
    - this report.
- **Modified:** none.
