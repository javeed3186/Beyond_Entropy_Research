"""V2-P1-T2 — bounded Media Cloud feasibility test on two existing events (2026-11-24).

Two stages, one file (repository root):
  1. discover  (needs the official `mediacloud` client; run with .venv, which already has mediacloud 5.1.0)
       .venv/Scripts/python.exe -I -B scripts/v2_phase1/mediacloud_feasibility_test_20261124.py discover <OUT_DIR>
  2. extract   (run with .venv-v2: requests + trafilatura 2.2.0 + scripts/v2_data, used read-only)
       .venv-v2/Scripts/python.exe -I -B scripts/v2_phase1/mediacloud_feasibility_test_20261124.py extract <OUT_DIR>

Bounds: 2 events; story counts on 2 collections; story_list pages of 100, at most 2 pages per event (pagination
test) + 1 repeat of page 1 for E009 (reproducibility test); >= 35 s between Media Cloud calls (client limit 2/min).
Extraction: a seeded random sample of 10 URLs per event; robots.txt checked first (disallowed -> not fetched);
>= 3 s between page fetches. No other source is queried. Event definitions are read from event_list.csv, unchanged.
Thresholds used below are EXPLORATORY for this feasibility sample only; nothing is frozen.
"""
import csv
import json
import os
import random
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

EVENTS = {
    # event_id: (Media Cloud query, translation note, relevance keywords for the sample check)
    "E009": ('"One Battle After Another" AND (Oscar OR Oscars)',
             'V1 GDELT query "One Battle After Another" Oscar; plural added because Media Cloud matches whole terms',
             ["one battle after another"]),
    "E006": ('"Hurricane Genevieve"', 'identical to the V1 GDELT query', ["genevieve"]),
}
COLLECTION_MAIN = 9272347      # Global English Language Sources (featured, public; 1,602 sources at lookup)
COLLECTION_COMPARE = 34412234  # United States - National (featured, public; 246 sources at lookup)
PLATFORM = "onlinenews-mediacloud"
PAGE_SIZE, MAX_PAGES, MC_GAP = 100, 2, 35
SAMPLE_PER_EVENT, SEED, FETCH_GAP = 10, 20261124, 3
UA = "Mozilla/5.0 (compatible; research-feasibility-test/1.0)"


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def event_window(eid):
    row = next(r for r in csv.DictReader(open("event_list.csv", encoding="utf-8-sig")) if r["event_id"] == eid)
    a = datetime.strptime(row["anchor_date"], "%d-%m-%Y").date()
    return row, a, a + timedelta(days=6)  # 7 calendar days, both ends inclusive (Media Cloud date semantics)


# ----------------------------------------------------------------------------------------------- discover
def discover(out: Path):
    import mediacloud.api
    import mediacloud.error
    from importlib import metadata
    out.mkdir(parents=True, exist_ok=False)
    mc = mediacloud.api.SearchApi(os.environ["MEDIACLOUD_API_KEY"])
    log, last = [], [0.0]

    def call(label, fn, **params):
        wait = MC_GAP - (time.time() - last[0])
        if wait > 0:
            time.sleep(wait)
        rec = {"label": label, "request_utc": utc(),
               "params": {k: (v.isoformat() if isinstance(v, date) else v) for k, v in params.items()}}
        try:
            res = fn(**params)
            rec.update(status="OK", response_utc=utc())
        except mediacloud.error.APIResponseError as e:
            resp = getattr(e, "response", None)
            rec.update(status="API_ERROR", http_status=getattr(resp, "status_code", None), error=str(e)[:300],
                       response_utc=utc())
            res = None
        except Exception as e:  # recorded, not hidden
            rec.update(status="EXCEPTION", error=repr(e)[:300], response_utc=utc())
            res = None
        last[0] = time.time()
        log.append(rec)
        print(label, rec["status"], flush=True)
        return res, rec

    summary = {"client": "mediacloud " + metadata.version("mediacloud"), "base_url": mc.BASE_API_URL,
               "platform": PLATFORM, "collections": {"main": COLLECTION_MAIN, "compare": COLLECTION_COMPARE},
               "events": {}}
    for eid, (query, note, _) in EVENTS.items():
        row, start, end = event_window(eid)
        ev = {"event_name": row["event_name"], "query": query, "query_note": note,
              "start_date": start.isoformat(), "end_date_inclusive": end.isoformat()}
        for tag, coll in (("main", COLLECTION_MAIN), ("compare", COLLECTION_COMPARE)):
            res, rec = call(f"{eid}_count_{tag}", mc.story_count, query=query, start_date=start, end_date=end,
                            collection_ids=[coll], platform=PLATFORM)
            ev[f"count_{tag}"] = res
            rec["result"] = res
        stories, token, pages = [], None, []
        for p in range(MAX_PAGES):
            res, rec = call(f"{eid}_list_page{p + 1}", mc.story_list, query=query, start_date=start, end_date=end,
                            collection_ids=[COLLECTION_MAIN], platform=PLATFORM, page_size=PAGE_SIZE,
                            pagination_token=token)
            if res is None:
                break
            page, token = res
            rec.update(n_returned=len(page), next_token_present=bool(token))
            pages.append({"page": p + 1, "n": len(page), "next_token_present": bool(token)})
            stories.extend(page)
            if not token:
                break
        ev["pages"] = pages
        ev["more_pages_available_after_bound"] = bool(token)
        if eid == "E009":  # reproducibility: identical request for page 1
            res, rec = call(f"{eid}_list_page1_repeat", mc.story_list, query=query, start_date=start, end_date=end,
                            collection_ids=[COLLECTION_MAIN], platform=PLATFORM, page_size=PAGE_SIZE)
            if res is not None:
                first_ids = [s["id"] for s in stories[:PAGE_SIZE]]
                rep_ids = [s["id"] for s in res[0]]
                ev["repeat_page1"] = {"n": len(rep_ids), "same_ids": set(first_ids) == set(rep_ids),
                                      "same_order": first_ids == rep_ids}
        (out / f"{eid}_stories.json").write_text(json.dumps(stories, indent=1, default=str, ensure_ascii=False),
                                                 encoding="utf-8")
        ev["n_stories_retrieved"] = len(stories)
        summary["events"][eid] = ev
    (out / "DISCOVERY_REQUEST_LOG.json").write_text(json.dumps(log, indent=1, default=str), encoding="utf-8")
    (out / "DISCOVERY_SUMMARY.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    print(json.dumps(summary, default=str)[:1500])


# ----------------------------------------------------------------------------------------------- extract
PAYWALL_MARKERS = ["subscribe to continue", "subscribe to read", "subscribers only", "already a subscriber",
                   "to continue reading", "paywall", "create a free account to continue", "sign in to continue"]


def extract(out: Path):
    import requests
    import trafilatura
    from urllib import robotparser
    from urllib.parse import urlsplit
    sys.path.insert(0, str(Path("scripts/v2_data").resolve()))
    import v2_dedup
    import v2_ids
    import v2_lang

    rng = random.Random(SEED)
    robots_cache, results, report = {}, [], {"events": {}}
    for eid, (query, _, kws) in EVENTS.items():
        stories = json.loads((out / f"{eid}_stories.json").read_text(encoding="utf-8"))
        # --- full-list QC (all retrieved stories)
        canon = []
        for s in stories:
            try:
                canon.append(v2_ids.canonicalize_url(s["url"]))
            except ValueError:
                canon.append(None)
        domains = Counter((s.get("media_name") or "?") for s in stories)
        titles = Counter(v2_ids.normalize(s.get("title") or "") for s in stories if s.get("title"))
        n = len(stories)
        top = domains.most_common(5)
        report["events"][eid] = {
            "n_stories": n, "unique_raw_urls": len({s["url"] for s in stories}),
            "unique_canonical_urls": len({c for c in canon if c}), "uncanonicalisable_urls": canon.count(None),
            "n_outlets": len(domains), "top5_outlets": top,
            "top5_share": round(sum(c for _, c in top) / n, 3) if n else None,
            "hhi": round(sum((c / n) ** 2 for c in domains.values()), 4) if n else None,
            "single_story_outlets": sum(1 for c in domains.values() if c == 1),
            "repeated_titles_groups": sum(1 for c in titles.values() if c > 1),
            "stories_in_repeated_title_groups": sum(c for c in titles.values() if c > 1),
            "languages": Counter(s.get("language") for s in stories).most_common(),
            "publish_date_min": min((str(s.get("publish_date")) for s in stories), default=None),
            "publish_date_max": max((str(s.get("publish_date")) for s in stories), default=None),
            "title_keyword_hits": sum(1 for s in stories if any(k in (s.get("title") or "").lower() for k in kws)),
        }
        # --- extraction sample
        uniq = {}
        for s, c in zip(stories, canon):
            if c and c not in uniq:
                uniq[c] = s
        sample = rng.sample(sorted(uniq), min(SAMPLE_PER_EVENT, len(uniq)))
        for c in sample:
            s = uniq[c]
            url = s["url"]
            rec = {"event_id": eid, "story_id": s.get("id"), "outlet": s.get("media_name"), "url": url,
                   "url_canonical": c, "article_id": v2_ids.article_id(url), "title": s.get("title"),
                   "fetch_utc": utc()}
            host = urlsplit(url).scheme + "://" + urlsplit(url).netloc
            if host not in robots_cache:
                rp = robotparser.RobotFileParser()
                try:
                    r = requests.get(host + "/robots.txt", headers={"User-Agent": UA}, timeout=20)
                    rp.parse(r.text.splitlines()) if r.status_code == 200 else rp.parse([])
                    robots_cache[host] = rp
                except requests.RequestException:
                    robots_cache[host] = None
            rp = robots_cache[host]
            rec["robots_allowed"] = True if rp is None else rp.can_fetch(UA, url)
            if not rec["robots_allowed"]:
                rec.update(outcome="BLOCKED_ROBOTS")
                results.append(rec)
                continue
            time.sleep(FETCH_GAP)
            try:
                r = requests.get(url, headers={"User-Agent": UA}, timeout=30, allow_redirects=True)
                rec.update(http_status=r.status_code, final_url=r.url, html_bytes=len(r.content))
                html = r.text
            except requests.RequestException as e:
                rec.update(outcome="FETCH_ERROR", error=repr(e)[:200])
                results.append(rec)
                continue
            if r.status_code in (404, 410):
                rec["outcome"] = "REMOVED"
            elif r.status_code in (401, 403, 451):
                rec["outcome"] = "BLOCKED_HTTP"
            elif r.status_code == 429:
                rec["outcome"] = "RATE_LIMITED"
            elif r.status_code >= 400:
                rec["outcome"] = "HTTP_ERROR"
            if "outcome" in rec:
                results.append(rec)
                continue
            body = trafilatura.extract(html, url=url, include_comments=False, include_tables=False) or ""
            words = len(body.split())
            low = html.lower()
            rec.update(text_chars=len(body), text_words=words,
                       paywall_marker=any(m in low for m in PAYWALL_MARKERS),
                       keyword_in_text=any(k in body.lower() for k in kws),
                       content_cluster_id=v2_ids.content_cluster_id(body) if body else "")
            rec.update({k: v for k, v in v2_lang.detect_language(body, min_prob=0.90, min_chars=200).items()
                        if k in ("lang_detected", "lang_prob", "lang_qc_status")})
            if not body:
                rec["outcome"] = "EXTRACTION_EMPTY"
            elif words < 150:
                rec["outcome"] = "SHORT_OR_PARTIAL" + ("_PAYWALL_MARKER" if rec["paywall_marker"] else "")
            else:
                rec["outcome"] = "EXTRACTED"
            # exploratory usability flag for this feasibility sample only (not a frozen rule)
            rec["usable_provisional"] = rec["outcome"] == "EXTRACTED" and rec["keyword_in_text"] \
                and rec["lang_qc_status"] == "LANG_OK"
            rec["_body"] = body
            results.append(rec)
            print(eid, rec["outcome"], rec.get("text_words"), (s.get("media_name") or "")[:30], flush=True)
    # --- near-duplicates within the extracted sample (exploratory thresholds, exhaustive pairs)
    items = [{"item_id": r["article_id"], "event_ids": [r["event_id"]], "body": r["_body"]}
             for r in results if r.get("_body")]
    pairs = v2_dedup.find_near_duplicates(items, tau_low=0.30, tau_high=0.80, min_chars=500, exhaustive=True)
    report["sample_near_dup_pairs"] = [{k: p[k] for k in ("item_a", "item_b", "similarity", "pair_class")}
                                       for p in pairs]
    report["sample_exact_text_groups"] = {k: v for k, v in v2_dedup.exact_groups(items).items() if len(v) > 1}
    report["sample_outcomes"] = Counter(r["outcome"] for r in results).most_common()
    report["sample_usable_provisional"] = sum(1 for r in results if r.get("usable_provisional"))
    report["sample_size"] = len(results)
    report["exploratory_parameters"] = {"usable": ">=150 words, event keyword in text, LANG_OK (min_prob 0.90)",
                                        "near_dup": "tau_low 0.30, tau_high 0.80, min_chars 500 — not frozen"}
    cols = ["event_id", "story_id", "outlet", "url", "url_canonical", "article_id", "title", "fetch_utc",
            "robots_allowed", "http_status", "final_url", "html_bytes", "outcome", "text_chars", "text_words",
            "paywall_marker", "keyword_in_text", "lang_detected", "lang_prob", "lang_qc_status",
            "usable_provisional", "content_cluster_id", "error"]
    with open(out / "EXTRACTION_SAMPLE_RESULTS.csv", "x", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(results)
    with open(out / "EXTRACTED_TEXT_SAMPLE.jsonl", "x", encoding="utf-8") as fh:
        for r in results:
            if r.get("_body"):
                fh.write(json.dumps({"article_id": r["article_id"], "url": r["url"], "body": r["_body"]},
                                    ensure_ascii=False) + "\n")
    (out / "QC_REPORT.json").write_text(json.dumps(report, indent=1, default=str, ensure_ascii=False),
                                        encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "events"}, default=str))
    for eid, e in report["events"].items():
        print(eid, json.dumps(e, default=str, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("discover", "extract"):
        sys.exit(__doc__)
    (discover if sys.argv[1] == "discover" else extract)(Path(sys.argv[2]))
