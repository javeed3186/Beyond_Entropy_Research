# V2-P1-T1 — GDELT completeness audit: summary notes (2026-11-24)

**Inputs (read only, unchanged; SHA-256 per file in `T1_INPUT_HASHES.json`):**
- `data/raw/v2_phase1_gdelt_audit_20261124/` — 28 files (20 TimelineVolRaw, 7 E002 day-sliced artlist, REQUEST_LOG.json);
- V1 `data/raw/online/*_gdelt.json` and `event_list.csv`.

**Producer:** `scripts/v2_phase1/gdelt_completeness_summary_20261124.py`, run with no network access and no new API
requests. All 28 input hashes were identical before and after the run.

## Audit run status
- **Exit:** the audit finished with exit code 0 after 71 HTTP requests (27 queries; up to 3 attempts each).
- **Returned data:** 12 queries.
- **Rate-limited:** 15 queries returned HTTP 429 on every attempt. Their saved files hold GDELT's rate-limit message,
  not data.
- **Status of the 15:** missing. They are **not** zero counts.

| Query | Returned data | Rate-limited (missing) |
|---|---|---|
| A, V1 query (all languages) | E002, E004, E006, E008 | E001, E003, E005, E007, E009, E010 |
| A, English variant | E003, E004, E005, E006, E009, E010 | E001, E002, E007, E008 |
| B, E002 day-sliced artlist | day 0, day 1 | days 2–6 |

**Fully missing events:** E001 and E007 (both A queries rate-limited).

## A. GDELT matched volume vs V1 retrieved records

| Event | V1 retrieved | V1 at cap | GDELT matched, all languages | GDELT matched, English | V1 / English matched |
|---|---|---|---|---|---|
| E001 | 200 | yes | missing | missing | — |
| E002 | 200 | yes | 3,417 | missing | — |
| E003 | 20 | yes | missing | 2,322 | 0.009 |
| E004 | no V1 GDELT file | — | 19 | 17 | — |
| E005 | 30 | no | missing | 26 | 1.154 |
| E006 | 135 | no | 135 | 132 | 1.023 |
| E007 | 20 | yes | missing | missing | — |
| E008 | 200 | yes | 211 | missing | — |
| E009 | 200 | yes | missing | 2,732 | 0.073 |
| E010 | 20 | yes | missing | 317 | 0.063 |

## B. E002 day-sliced retrieval pilot (maxrecords 250)
- **Days with data:** day 0 and day 1 each returned 250 records, i.e. **both hit the 250 cap**. Days 2–6 are missing
  (rate-limited).
- **Overlap with V1:** the two days give 500 unique URLs. 110 of these overlap V1's 200; 390 are new; 90 V1 URLs were
  not found in days 0–1.

## What the evidence supports (indicative only)
- **Capped events:** where both numbers exist, V1 retrieved a small fraction of GDELT's matched volume:
  - E003: about 0.9% of English matches;
  - E009: about 7.3%;
  - E010: about 6.3%;
  - E002: 200 of 3,417 all-language matches.

  This is consistent with the V1 truncation finding (S-8).
- **Day slicing:** it recovers many URLs V1 missed. However, single days of a high-volume event still hit the
  250-record cap, so finer slicing (e.g. by hour) would be needed for complete retrieval.
- **E005 and E006:** V1 retrieved about as many records as GDELT's English matches, or slightly more (ratios 1.154 and
  1.023). The ratio is not a clean recall measure. Possible reasons, not verified:
  - V1 records include non-English items;
  - the windows differ from the audit windows;
  - TimelineVolRaw counts match differently from artlist results.

## Limitations
1. **Missing data:** 15/27 queries are missing because of rate limiting. No completeness figure exists for E001 or
   E007, and E002's day-sliced picture covers 2 of 7 days.
2. **Raw counts:** TimelineVolRaw gives GDELT match counts, which are not deduplicated and not checked for relevance.
   They bound the discoverable pool and do not estimate eligible articles.
3. **Comparability:** the V1 counts come from the V1 collection run. Differences in query windows or parameters
   between V1 and this audit have not been reconciled here.
4. **Next step needs approval:** completing the evidence needs a slower, approved re-query of the 15 missing items (GDELT asks for at
   most one request every 5 seconds; this audit spaced requests 30 s apart and was still rate-limited).
