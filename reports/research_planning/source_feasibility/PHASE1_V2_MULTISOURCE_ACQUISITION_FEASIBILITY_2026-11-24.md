# Phase 1 (V2) — Multi-Source News Acquisition Feasibility Study (2026-11-24)

> **PLANNING / FEASIBILITY — NOT DATA COLLECTION.**
> - No article, dataset or corpus API call was made for this study.
> - The running GDELT completeness audit (V2-P1-T1) was not touched, and no conclusion here depends on its results.
> - Version 1 is preserved.

Tags:
- **[V]** verified in repository files or code;
- **[Doc]** documented by the provider or a cited source (not tested here);
- **[A]** assumption;
- **[Rec]** recommendation.

## A. Executive recommendation
**Keep GDELT as the primary discovery source, but not as the only one, and never through a single capped request.**

Recommended architecture:
1. **Discovery frame = GDELT DOC 2.0 + Media Cloud**, unioned per event and window, with source-of-discovery flags.
   - GDELT is retrieved in **time-sliced** requests (day, or hour if needed) so no slice hits the per-request cap.
   - Media Cloud is retrieved by its random-sample endpoint, up to the quota.
   - The two complement each other: V1 showed small domain and URL overlap.
2. **Text by direct publisher retrieval at collection time** (as V1, with Trafilatura), with **Internet Archive Wayback**
   as the documented recovery source. **Common Crawl CC-NEWS** is a second recovery source and a reproducibility
   snapshot.
3. **Benchmarks** (Phase 6: FakeNewsNet, BuzzFeed-Webis) stay separate datasets and are never merged into the corpus.
4. **Reject** for corpus construction:
   - NewsAPI.org free tier;
   - Bing News API (retired);
   - scraping Google News or search-engine results;
   - commercial databases (Factiva, Nexis), unless an institutional text-and-data-mining (TDM) licence exists;
   - single-outlet APIs (Guardian) as primary sources.
5. **Consider prospective collection** for some or all V2 events: events occurring after collection starts, with
   real-time GDELT plus publisher feed capture. This controls completeness, link rot and timestamps better than any
   retrospective source.

This recommendation is to be **revisited after V2-P1-T1** (see I): if day-sliced GDELT retrieval still saturates, use
hour slicing or the GDELT GKG/BigQuery route.

## B. Comparison matrix
| Source | Access / cost | Restrictions | Historical coverage | Full text | Retrieval limits | Metadata | Reproducibility | Verdict |
|---|---|---|---|---|---|---|---|---|
| **GDELT DOC 2.0 API** | free, no key [Doc] | requests "one every 5 seconds" (GDELT server message observed in V1 collection) [V]; heavy users directed to other datasets | **since 1 Jan 2017**; non-timeline modes consider only the last 3 months of the requested window [Doc: GDELT blog] | **no** (URL, title, domain, language, date) | **artlist capped per request** (V1 hit 20 / 200 [V]; API maximum 250 [Doc]); ranking under a cap not documented [A] | moderate; machine language tags; mixed source quality | high, if every query, slice and timestamp is logged; GDELT may reprocess [A] | **PRIMARY discovery (time-sliced)** |
| GDELT GKG / BigQuery | free tier, then paid queries [A] | Google Cloud terms | 2015+ [A] | no | none per query (SQL) | URL-level | high (SQL logged) | **fallback** if DOC slicing fails |
| **Media Cloud** (Search API) | free account + API key [V: collector uses a key] | terms bar resale or sublicensing of keys [Doc]; quota ~4,000 requests/week (FAQ) vs older v2 docs 1,000 calls / 20,000 stories per week — conflict [Doc] | 2008+, "> 1.7 billion stories" [Doc] | **no**: metadata only; cannot share full text because of copyright [Doc] | `story_sample` returns a **random sample**, limit used 200 [V] | curated collections; US-heavy in V1 (inquirer.com top domain in 6 events) [V] | moderate (collections change over time) | **SECONDARY discovery** |
| Common Crawl CC-NEWS | free [Doc] | Common Crawl Terms of Use (licence status of bodies not confirmed) [Doc] | Aug 2016+ [Doc] | **raw HTML** (WARC) | very large files; index-based lookup needed | crawl metadata | **very high** (immutable WARC snapshots) | **recovery + reproducibility snapshot** |
| Internet Archive Wayback (CDX / availability) | free [Doc] | informal ~1 request/s; client libraries cap at 24/min; HTTP 429 back-off [Doc]; Sept 2026 access-policy update (content not verified) | broad, uneven by site | archived HTML | rate-limited | capture timestamp | high (capture IDs) | **recovery / verification** |
| Publisher websites (direct fetch) | free | site terms, robots.txt, paywalls | at collection time only | yes (extraction) | per-site | best (canonical URL, author, date) | low over time (link rot), so archive at fetch | **text acquisition** |
| Publisher RSS feeds | free | site terms | **no history** (current items only) | partial (teasers) | — | good | prospective only | **prospective collection only** |
| Media / academic databases (Factiva, Nexis Uni) | institutional subscription | **TDM often prohibited or separately licensed**; per-institution limits [Doc] | deep | yes | contractual | excellent (curated) | high under licence | **reject unless an institutional TDM licence exists** |
| Event Registry / newsapi.ai | free 2,000 searches; paid plans; academic discount on request [Doc] | vendor terms; text licensing unclear [Doc] | 2014+ archive (tier-dependent; sources conflict) [Doc] | unclear | token-based | rich (event clustering) | vendor-dependent | **optional, if an academic licence covers text** |
| NewsAPI.org | free developer plan: 24 h delay, development only, ~1 month search, 100 requests/day [Doc]; paid ≈ $449/month (secondary source) | dev-only licence on free tier | ~1 month free; longer paid | not established | strict | basic | low | **reject** |
| Bing News Search API | — | **retired 11 Aug 2025** [Doc: Microsoft] | — | — | — | — | — | **reject** |
| Google News / search-engine scraping | free | terms prohibit automated scraping [A]; ranking personalised and non-reproducible | — | — | — | — | very low | **reject** |
| Guardian Open Platform | free developer key, non-commercial [Doc] | a reported clause prohibits ML/TDM use (forum report; verify) [Doc]; full text possibly paid tiers only (sources conflict) | 1999+ | uncertain | key quota | excellent | high | **reject as corpus source**; single-outlet use only if the terms allow |
| Open datasets (NELA-GT, CC-News derivatives, FakeNewsNet) | free | dataset licences | fixed periods (e.g. CC-News derivative 2016–Jun 2024 [Doc]) | yes | — | varies | high | **benchmarks or comparison only**: they do not cover V1/V2 event windows reliably |

## C. Access, legal, licensing and reproducibility
1. **Text rights.** Neither GDELT nor Media Cloud provides article text [Doc]. Text comes from publishers, so the
   copyright of the bodies remains with them.
   - [Rec] Store the extracted text locally for research only.
   - Share only URLs, hashes and annotations (as V1 already intends).
   - Record the terms and robots status at fetch time.
2. **Rate limits are binding.** Respect them:
   - GDELT ≥ 5 s between requests (the V1 collector already uses 30 s [V]);
   - Wayback ≤ 24 requests/min;
   - the Media Cloud weekly quota.
3. **Reproducibility.** Discovery APIs can change: indexes are reprocessed and Media Cloud collections evolve.
   - [Rec] Freeze each response as raw JSON with its request parameters and timestamp (as T1 does).
   - Archive fetched HTML, or record a Wayback or CC-NEWS capture ID, so text can be re-derived.
4. **Commercial databases** need institutional TDM permission. Library guides show TDM is often prohibited or
   separately licensed [Doc]. Not assumed available.
5. **Ethics.** Public news articles; no personal data beyond bylines; no user-level social data planned in Phase 1.

## D. Multi-source architecture (proposed)
```
Event register (pre-registered: events, anchors, windows, queries per source)
   │
   ├─ Discovery A: GDELT DOC artlist, time-sliced (day → hour if a slice returns the cap), + TimelineVolRaw totals
   ├─ Discovery B: Media Cloud story_sample (random), collections fixed per event, quota-aware
   │      (optional C: Event Registry, only under a licence that covers research text)
   ▼
Frame builder: URL canonicalisation → union → dedup (canonical URL, then content hash after text) → discovery flags {A, B, A∧B}
   ▼
Sampling: random sample per event-day from the frame (known inclusion probability per item), outlet caps, language filter
   ▼
Text acquisition: publisher fetch (Trafilatura) → if it fails: Wayback (closest capture to the publication date) → CC-NEWS
   ▼
QA: extraction quality, event relevance (rule-based + human screen), syndication clusters, near-duplicate rule
   ▼
Corpus v2 (versioned, hashed); V1 corpus kept separate (never merged)
```
**Complementarity** [V: V1 source comparison]:
- GDELT is diffuse (e.g. E001: 190 domains in 200 records).
- Media Cloud is concentrated (top-5 share 34–81 %) and US-heavy.
- Domain and URL overlap is small, so the union widens outlet coverage instead of duplicating it.
- CC-NEWS and Wayback are recovery and verification layers, not independent frames.

## E. Collection and provenance schema (one row per discovery event; one row per article)
**discovery_log** (append-only):
- `discovery_id`, `event_id`, `source` (GDELT_DOC | MEDIACLOUD | …), `endpoint`, `query_string`;
- `window_start_utc`, `window_end_utc`, `slice_start_utc`, `slice_end_utc`;
- `params_json`, `request_utc`, `http_status`, `n_returned`, `hit_cap` (bool), `raw_response_path`, `raw_sha256`,
  `collector_version` (git hash).

**article_registry:**
- `article_id` (stable hash of the canonical URL), `canonical_url`, `original_urls[]`, `discovery_ids[]`,
  `discovery_sources` (set), `first_seen_utc`;
- `publisher_domain`, `outlet_id`, `title_discovered`, `language_discovered`, `pub_date_discovered`.

**text_acquisition:**
- `article_id`, `method` (PUBLISHER | WAYBACK | CCNEWS), `fetch_utc`, `http_status`, `final_url`, `capture_id`
  (Wayback timestamp or WARC record), `html_sha256`;
- `extractor` + version, `text_sha256`, `text_length`, `qa_flags[]`;
- `recovery_reason` (if not PUBLISHER), `robots_allowed`, `terms_note`.

**sampling:**
- `article_id`, `event_id`, `stratum` (event-day / outlet type), `frame_size`, `inclusion_probability`, `sample_seed`,
  `selected` (bool).

**Every downstream file references `article_id`.** Raw responses and HTML are immutable. Corrections are new rows.

## F. Bias and methodological risks of multiple sources
| Risk | Effect | Mitigation |
|---|---|---|
| Source-composition differences (Media Cloud US-heavy; GDELT global, multilingual) | outlet mix varies by event depending on which source dominates | record discovery flags; **sample from the union with known inclusion probabilities**; stratify by outlet type; sensitivity analyses by discovery source |
| Unknown ranking under caps | non-random samples (the V1 problem) | slice until no slice hits the cap; use only random-sample endpoints when sampling within a source |
| Different language tagging | inconsistent filtering | one language-identification pass on the extracted text, applied to all |
| Syndication across sources | inflated n | content clustering after text acquisition (V1 method) and a pre-fixed near-duplicate rule |
| Recovery bias (failed fetches recovered via Wayback differ systematically) | text-quality differences | record the method; compare constructs by method; report recovery rates |
| Over-complication | pipeline errors | two discovery sources only; recovery layers are deterministic fallbacks |
| Temporal instability of APIs | non-reproducible frames | freeze raw responses; collection completed within a fixed period per event |

**A multi-source design does not damage the research if the sampling frame is defined explicitly as "union of logged
discovery results"** and inclusion probabilities are kept. It does if sources are silently pooled.

## G. Rejected alternatives
- **Bing News Search API:** retired 11 Aug 2025.
- **NewsAPI.org free tier:** 24 h delay, development-only licence, about 1 month of history.
- **Google News or search-engine scraping:** terms, personalised ranking, non-reproducible.
- **Factiva and Nexis:** TDM rights depend on the institution and are often prohibited. Revisit only if the library
  confirms a TDM licence.
- **Guardian API as corpus source:** single outlet, and a reported TDM restriction.
- **Open news datasets as the corpus:** they do not cover the event windows. Used as benchmarks or comparisons only.
- **RSS for historical events:** it has no history. Prospective use only.

## H. Decision checklist for the final Phase 1 source selection
1. Does day-sliced GDELT artlist retrieval return fewer than the cap for every slice? (V2-P1-T1 B) If not, test hour
   slicing; if still capped, use GKG/BigQuery.
2. What share of GDELT TimelineVolRaw matched volume does time-sliced retrieval recover? (T1 A + T3 pilot)
3. Media Cloud: is the quota sufficient for the planned events (requests ≈ events × slices)? Are the collections fixed
   and recorded?
4. Text-acquisition success rate in the pilot (publisher fetch, then Wayback recovery). Target pre-set [U], for example
   ≥ 90 % usable text.
5. Overlap and complementarity: the A-only, B-only and A∧B proportions in the pilot.
6. Terms and robots compliance recorded for each source.
7. Retrospective vs prospective events: decide per event.
8. Institutional TDM access to commercial databases: ask the library (optional).

## I. Recommendation to revisit after V2-P1-T1
**Provisional:**
- GDELT DOC (time-sliced) + Media Cloud (random sample) as discovery;
- publisher fetch + Wayback + CC-NEWS for text;
- prospective capture for new events where the timeline allows.

**Triggers for revision:**
1. If T1 shows day slices still saturate, move GDELT discovery to hour slices, or to GKG/BigQuery.
2. If the matched volumes are orders of magnitude above what slicing can retrieve, sample *within* GDELT via slices
   with recorded inclusion probabilities.
3. If Media Cloud's quota or collections prove inadequate in the 2-event pilot (T3), keep it as a comparison source
   only.

## Sources consulted
- Media Cloud: https://www.mediacloud.org/legal/media-cloud-terms-of-use ; https://mediacloud.org/documentation/faqs ; https://mediacloud.readthedocs.io/en/latest/api_2_0_spec/api_2_0_spec.html ; https://arxiv.org/abs/2104.03702
- Common Crawl News: https://blog.commoncrawl.org/blog/news-dataset-available ; https://huggingface.co/datasets/stanford-oval/ccnews
- Bing retirement: https://learn.microsoft.com/en-us/lifecycle/announcements/bing-search-api-retirement
- NewsAPI.org: https://newsapi.org/pricing ; https://geekflare.com/guides/global-news-api/
- Guardian Open Platform: https://groups.google.com/g/guardian-api-talk/c/23KRpGToOBk ; https://www.inkl.com/news/terms-and-conditions-585d930a-46a2-4889-90d0-cf075865e192
- GDELT DOC 2.0: https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/ ; https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
- Wayback: https://archive.org/help/wayback_api.php ; https://wayback.readthedocs.io/en/latest/release-history.html ; https://blog.archive.org/2026/09/15/an-update-on-wayback-machine-access/
- Event Registry: https://research.eventregistry.org/plans ; https://newsapi.ai/plans
- TDM in commercial databases: https://libguides.hkust.edu.hk/tdm ; https://guides.lib.uchicago.edu/lexisnexis ; https://guides.lib.berkeley.edu/wsapi/about
- Coverage comparisons: https://arxiv.org/pdf/1603.01979 ; https://peacerep.org/wp-content/uploads/2022/07/GDELT-Report-Digital.pdf ; https://arxiv.org/pdf/1904.07536
- Repository: `README_source_composition.md`, `collect_gdelt.py`, `collect_mediacloud.py`
