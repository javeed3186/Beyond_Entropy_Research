"""V2-P1-T3 — bounded acquisition-workflow validation (2026-11-24).

Subcommands (repository root):
  archive <T2_DIR> <OUT_DIR>   (.venv-v2) Internet Archive Wayback fallback for the 8 T2 text failures
  query   <T2_DIR> <OUT_DIR>   (.venv, official mediacloud client) E009 query-precision comparison

archive: Wayback availability API for all 8 URLs (closest snapshot to the Media Cloud publish date).
  The archived page is fetched ONLY where the publisher failure was a technical block of automated clients
  (HTTP 403 / 406 / 429). Where the publisher restricts access explicitly (robots.txt disallow, paywall) the copy is
  only located, NOT fetched (status RESTRICTED_NOT_FETCHED), so no restriction is circumvented. >= 5 s between calls.
query: two revised E009 queries; story_count + one story_list page (100) each; >= 35 s between calls; a seeded random
  sample of 20 titles per query (the original from the stored T2 list) for a relevance check. Same event window.
"""
import csv
import json
import random
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

UA = "Mozilla/5.0 (compatible; research-feasibility-test/1.0)"
FETCH_OK_FAILURES = {"BLOCKED_HTTP", "RATE_LIMITED", "HTTP_ERROR"}      # 403 / 429 / 406 in T2
RESTRICTED_FAILURES = {"BLOCKED_ROBOTS", "SHORT_OR_PARTIAL_PAYWALL_MARKER"}
KW = {"E009": ["one battle after another"], "E006": ["genevieve"]}
PAYWALL_MARKERS = ["subscribe to continue", "subscribe to read", "subscribers only", "already a subscriber",
                   "to continue reading", "paywall", "create a free account to continue", "sign in to continue"]
SEED = 20261124


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def archive(t2: Path, out: Path):
    import requests
    import trafilatura
    out.mkdir(parents=True, exist_ok=False)
    rows = list(csv.DictReader(open(t2 / "EXTRACTION_SAMPLE_RESULTS.csv", encoding="utf-8")))
    targets = [r for r in rows if r["outcome"] in FETCH_OK_FAILURES | RESTRICTED_FAILURES]
    if len(targets) != 8:
        raise SystemExit(f"STOP: expected 8 T2 text failures, found {len(targets)}")
    pub = {}
    for eid in ("E009", "E006"):
        for s in json.load(open(t2 / f"{eid}_stories.json", encoding="utf-8")):
            pub[s["url"]] = str(s.get("publish_date") or "")[:10]
    res = []
    for r in targets:
        url, ts = r["url"], pub.get(r["url"], "").replace("-", "")
        rec = {"event_id": r["event_id"], "outlet": r["outlet"], "url": url, "title": r["title"],
               "t2_failure": r["outcome"], "t2_http_status": r["http_status"], "publish_date": pub.get(url, ""),
               "archive_source": "Internet Archive Wayback Machine", "availability_utc": utc()}
        time.sleep(5)
        try:
            a = requests.get("https://archive.org/wayback/available", params={"url": url, "timestamp": ts},
                             headers={"User-Agent": UA}, timeout=60)
            snap = (a.json().get("archived_snapshots") or {}).get("closest") or {}
            rec.update(availability_http=a.status_code, archived_copy_exists=bool(snap.get("available")),
                       snapshot_timestamp=snap.get("timestamp", ""), snapshot_status=snap.get("status", ""),
                       snapshot_url=snap.get("url", ""))
        except (requests.RequestException, ValueError) as e:
            rec.update(archived_copy_exists=None, outcome="AVAILABILITY_ERROR", error=repr(e)[:200])
            res.append(rec)
            continue
        if not rec["archived_copy_exists"]:
            rec["outcome"] = "NO_ARCHIVED_COPY"
        elif r["outcome"] in RESTRICTED_FAILURES:
            rec["outcome"] = "RESTRICTED_NOT_FETCHED"
            rec["note"] = "publisher restriction (robots.txt disallow or paywall); copy located, content not fetched"
        else:
            raw_url = f"https://web.archive.org/web/{rec['snapshot_timestamp']}id_/{url}"
            time.sleep(5)
            rec["fetch_utc"] = utc()
            try:
                f = requests.get(raw_url, headers={"User-Agent": UA}, timeout=60)
                rec.update(archive_fetch_http=f.status_code, archive_bytes=len(f.content), archive_raw_url=raw_url)
                if f.status_code != 200:
                    rec["outcome"] = "ARCHIVE_FETCH_FAILED"
                else:
                    body = trafilatura.extract(f.text, url=url, include_comments=False, include_tables=False) or ""
                    words = len(body.split())
                    rec.update(text_chars=len(body), text_words=words,
                               keyword_in_text=any(k in body.lower() for k in KW[r["event_id"]]),
                               paywall_marker=any(m in f.text.lower() for m in PAYWALL_MARKERS),
                               _body=body)
                    rec["outcome"] = "RECOVERED" if words >= 150 else ("RECOVERED_SHORT" if body else "EMPTY")
            except requests.RequestException as e:
                rec.update(outcome="ARCHIVE_FETCH_FAILED", error=repr(e)[:200])
        print(rec["event_id"], rec["outlet"], rec["t2_failure"], "->", rec["outcome"], rec.get("text_words", ""),
              flush=True)
        res.append(rec)
    cols = ["event_id", "outlet", "url", "title", "t2_failure", "t2_http_status", "publish_date", "archive_source",
            "availability_utc", "archived_copy_exists", "snapshot_timestamp", "snapshot_status", "snapshot_url",
            "fetch_utc", "archive_fetch_http", "archive_bytes", "outcome", "text_chars", "text_words",
            "keyword_in_text", "paywall_marker", "note", "error"]
    with open(out / "ARCHIVE_RECOVERY_RESULTS.csv", "x", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(res)
    with open(out / "ARCHIVE_RECOVERED_TEXT.jsonl", "x", encoding="utf-8") as fh:
        for r in res:
            if r.get("_body"):
                fh.write(json.dumps({"url": r["url"], "snapshot": r["snapshot_timestamp"], "body": r["_body"]},
                                    ensure_ascii=False) + "\n")


QUERIES = {
    "Q0_original": '"One Battle After Another" AND (Oscar OR Oscars)',
    "Q1_title_phrase": 'title:"One Battle After Another"',
    "Q2_award_context": '"One Battle After Another" AND ("Best Picture" OR "Academy Awards" OR "Paul Thomas Anderson")',
}


def query(t2: Path, out: Path):
    import mediacloud.api
    import mediacloud.error
    import os
    from datetime import date
    out.mkdir(parents=True, exist_ok=True)  # may share the T3 output dir created by `archive`
    if (out / "QUERY_PRECISION_LOG.json").exists():
        raise SystemExit("STOP: query test already run")
    mc = mediacloud.api.SearchApi(os.environ["MEDIACLOUD_API_KEY"])
    start, end = date(2026, 3, 15), date(2026, 3, 21)  # identical to T2 (anchor 15-03-2026 + 6 days, inclusive)
    coll, platform = [9272347, 34412234], "onlinenews-mediacloud"  # both T2 collections, queried together
    log, samples, last = [], {}, [0.0]
    rng = random.Random(SEED)

    def call(label, fn, **kw):
        wait = 35 - (time.time() - last[0])
        if wait > 0:
            time.sleep(wait)
        rec = {"label": label, "request_utc": utc(),
               "params": {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in kw.items()}}
        try:
            r = fn(**kw)
            rec["status"] = "OK"
        except mediacloud.error.APIResponseError as e:
            rec.update(status="API_ERROR", error=str(e)[:300])
            r = None
        last[0] = time.time()
        rec["response_utc"] = utc()
        log.append(rec)
        print(label, rec["status"], flush=True)
        return r, rec

    for qid, q in QUERIES.items():
        c, rec = call(f"{qid}_count", mc.story_count, query=q, start_date=start, end_date=end, collection_ids=coll,
                      platform=platform)
        rec["result"] = c
        if qid == "Q0_original":
            pool = json.load(open(t2 / "E009_stories.json", encoding="utf-8"))  # T2 list (Global English only)
            src = "T2 stored list (collection 9272347, 200 stories)"
        else:
            r, rec = call(f"{qid}_list_page1", mc.story_list, query=q, start_date=start, end_date=end,
                          collection_ids=coll, platform=platform, page_size=100)
            pool = r[0] if r else []
            rec["n_returned"] = len(pool)
            src = "story_list page 1 (100), collections 9272347 + 34412234"
        sample = rng.sample(pool, min(20, len(pool)))
        samples[qid] = {"query": q, "count": c, "sample_source": src,
                        "sample": [{"id": s["id"], "media_name": s.get("media_name"), "title": s.get("title"),
                                    "url": s.get("url"), "publish_date": str(s.get("publish_date"))}
                                   for s in sample]}
    (out / "QUERY_PRECISION_LOG.json").write_text(json.dumps(log, indent=1, default=str), encoding="utf-8")
    (out / "QUERY_PRECISION_SAMPLES.json").write_text(json.dumps(samples, indent=1, default=str,
                                                                 ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("archive", "query"):
        sys.exit(__doc__)
    (archive if sys.argv[1] == "archive" else query)(Path(sys.argv[2]), Path(sys.argv[3]))
