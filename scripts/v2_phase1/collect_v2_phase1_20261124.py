"""V2 Phase 1 full collection — Media Cloud discovery -> publisher retrieval -> (Wayback fallback) -> QC (2026-11-24).

Approved workflow: reports/v2_execution/acquisition_validation_t3_20261124/V2_P1_T3_*.md §4 (approved 2026-11-24).
Uses the Phase 1A data layer (scripts/v2_data) for IDs, schema-validated append-only tables, language QC, dedup and
manifests. Event definitions and windows: event_list.csv, unchanged (window = anchor .. anchor+6 days, inclusive).

Stages (repository root). The Media Cloud stages need the official client (.venv); the others run in .venv-v2:
  plan      <eid|all>     (.venv)    per event: count + 20-story random sample for the two pre-specified query variants
  discover  <eid>         (.venv)    full pagination of the chosen query; raw pages saved; L1 discovery tables appended
Further stages are added below as the collection proceeds (retrieve, archive, qc, dedup, build).

Fixed parameters (T3 §4): platform onlinenews-mediacloud; collections 9272347 (Global English Language Sources) +
34412234 (United States - National), queried together; page_size 100; >= 35 s between Media Cloud calls.
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "v2_data"))
import v2_ids  # noqa: E402
import v2_schema  # noqa: E402

TAG = "20261124"
RAW = REPO / "data" / "raw" / f"v2_phase1_collection_{TAG}"
PROC = REPO / "data" / "processed" / f"v2_phase1_collection_{TAG}"
L1 = PROC / "tables"  # all schema tables in one dir so v2_schema.validate_dir checks keys and FKs across them
REP = REPO / "reports" / "v2_execution" / f"phase1_collection_{TAG}"
COLLECTIONS = [9272347, 34412234]
PLATFORM = "onlinenews-mediacloud"
PAGE_SIZE, MC_GAP = 100, 35

# Pre-specified query variants, derived mechanically from the V1 queries in event_list.csv (fixed before any
# collection result was seen). FT = the V1 components joined with AND (E009: the T2-tested plural form).
# TI = the first V1 component restricted to the title field (article_title:, verified in T3), other components as FT.
QUERY_VARIANTS = {
    "E001": ('"government shutdown" AND reopens', 'article_title:"government shutdown" AND reopens'),
    "E002": ('"Red Fort" AND blast', 'article_title:"Red Fort" AND blast'),
    "E003": ('"Ebola" AND "Bundibugyo"', 'article_title:"Ebola" AND "Bundibugyo"'),
    "E004": ('"Global Status Report on Cancer"', 'article_title:"Global Status Report on Cancer"'),
    "E005": ('"Cebu earthquake"', 'article_title:"Cebu earthquake"'),
    "E006": ('"Hurricane Genevieve"', 'article_title:"Hurricane Genevieve"'),
    "E007": ('"CES 2026" AND Nvidia', 'article_title:"CES 2026" AND Nvidia'),
    "E008": ('"Gemini 3.5"', 'article_title:"Gemini 3.5"'),
    "E009": ('"One Battle After Another" AND (Oscar OR Oscars)',
             'article_title:"One Battle After Another" AND (Oscar OR Oscars)'),
    "E010": ('"Sarah Mullally" AND Canterbury', 'article_title:"Sarah Mullally" AND Canterbury'),
}
# Pre-specified selection rule (fixed before results): FT by default (maximum recall); TI only if the FT sample's
# on-event share < 0.50 AND the TI share >= FT share + 0.20 AND the TI sample has >= 10 stories.


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_hash():
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, timeout=30).stdout.strip() + "+uncommitted"
    except Exception:
        return ""


def events():
    rows = list(csv.DictReader(open(REPO / "event_list.csv", encoding="utf-8-sig")))
    out = {}
    for r in rows:
        a = datetime.strptime(r["anchor_date"], "%d-%m-%Y").date()
        out[r["event_id"]] = {**r, "start": a, "end": a + timedelta(days=6)}
    return out


class MC:
    """Media Cloud calls with fixed spacing, 429 back-off (max 3 attempts) and a full request log."""

    def __init__(self, log_path):
        import mediacloud.api
        import mediacloud.error
        self.err = mediacloud.error
        self.api = mediacloud.api.SearchApi(os.environ["MEDIACLOUD_API_KEY"])
        self.last = 0.0
        self.log_path = log_path

    def call(self, label, fn_name, **kw):
        for attempt in range(1, 4):
            wait = MC_GAP - (time.time() - self.last)
            if wait > 0:
                time.sleep(wait)
            rec = {"label": label, "fn": fn_name, "attempt": attempt, "request_utc": utc(),
                   "params": {k: (v.isoformat() if isinstance(v, date) else v) for k, v in kw.items()}}
            try:
                res = getattr(self.api, fn_name)(**kw)
                rec.update(status="OK", http_status=200)
            except self.err.APIResponseError as e:
                code = getattr(getattr(e, "response", None), "status_code", None)
                rec.update(status="API_ERROR", http_status=code, error=str(e)[:300])
                res = None
            except Exception as e:
                rec.update(status="EXCEPTION", http_status=None, error=repr(e)[:300])
                res = None
            self.last = time.time()
            rec["response_utc"] = utc()
            with open(self.log_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, default=str) + "\n")
            if res is not None:
                return res, rec
            # retry rate limits and transient network failures (e.g. read timeouts), max 3 attempts, growing back-off
            if (rec["http_status"] == 429 or rec["status"] == "EXCEPTION") and attempt < 3:
                time.sleep(120 * attempt)
                continue
            return None, rec
        return None, rec


def plan(which):
    REP.mkdir(parents=True, exist_ok=True)
    out = REP / "QUERY_PLAN_SAMPLES.json"
    done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    mc = MC(REP / "MEDIACLOUD_REQUEST_LOG.jsonl")
    ev = events()
    for eid in (sorted(ev) if which == "all" else [which]):
        if eid in done:
            continue
        e = ev[eid]
        res = {"event_name": e["event_name"], "start": e["start"].isoformat(), "end_inclusive": e["end"].isoformat()}
        for vid, q in zip(("FT", "TI"), QUERY_VARIANTS[eid]):
            kw = dict(query=q, start_date=e["start"], end_date=e["end"], collection_ids=COLLECTIONS, platform=PLATFORM)
            c, _ = mc.call(f"plan_{eid}_{vid}_count", "story_count", **kw)
            s, _ = mc.call(f"plan_{eid}_{vid}_sample", "story_sample", limit=20, **kw)
            res[vid] = {"query": q, "count": c,
                        "sample": [{"id": x["id"], "media_name": x.get("media_name"), "title": x.get("title"),
                                    "url": x.get("url"), "publish_date": str(x.get("publish_date"))}
                                   for x in (s or [])]}
        done[eid] = res
        out.write_text(json.dumps(done, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
        print(eid, res["FT"]["count"], res["TI"]["count"], flush=True)


def discover(eid):
    choice = json.loads((REP / "QUERY_CHOICES.json").read_text(encoding="utf-8"))[eid]
    e = events()[eid]
    d = RAW / "discovery" / eid
    marker = d / "_COMPLETE.json"
    if marker.exists():
        print(eid, "already complete")
        return
    d.mkdir(parents=True, exist_ok=True)
    L1.mkdir(parents=True, exist_ok=True)
    qs_id = f"QS-{eid}-{choice['variant']}-v1"
    mc = MC(REP / "MEDIACLOUD_REQUEST_LOG.jsonl")
    # resume: continue from the last saved page
    pages = sorted(d.glob("page_*.json"))
    token, page_no = None, 0
    if pages:
        last = json.loads(pages[-1].read_text(encoding="utf-8"))
        token, page_no = last["response"]["pagination_token"], len(pages)
        if token is None:
            raise SystemExit(f"{eid}: last page has no token but no completion marker; inspect before resuming")
    gh = git_hash()
    kw = dict(query=choice["query"], start_date=e["start"], end_date=e["end"], collection_ids=COLLECTIONS,
              platform=PLATFORM, page_size=PAGE_SIZE)
    while True:
        page_no += 1
        res, rec = mc.call(f"discover_{eid}_p{page_no:04d}", "story_list", pagination_token=token, **kw)
        if res is None:
            raise SystemExit(f"STOP {eid} page {page_no}: {rec.get('status')} {rec.get('http_status')} "
                             f"{rec.get('error', '')[:200]}")
        stories, token = res
        raw_path = d / f"page_{page_no:04d}.json"
        with open(raw_path, "x", encoding="utf-8") as fh:
            json.dump({"request": rec, "response": {"stories": stories, "pagination_token": token}}, fh,
                      default=str, ensure_ascii=False)
        req_id = f"RQ-{eid}-p{page_no:04d}"
        S = e["start"].isoformat() + "T00:00:00Z"
        E = (e["end"] + timedelta(days=1)).isoformat() + "T00:00:00Z"
        v2_schema.append_rows(str(L1 / "discovery_requests.csv"), "discovery_requests", [dict(
            request_id=req_id, query_spec_id=qs_id, slice_start_utc=S, slice_end_utc=E,
            request_utc=rec["request_utc"], http_status=200, n_returned=len(stories), hit_cap=False,
            rate_limited=rec["attempt"] > 1, attempt_no=rec["attempt"],
            raw_path=str(raw_path.relative_to(REPO)).replace(os.sep, "/"), raw_sha256=sha_file(raw_path),
            collector_git_hash=gh)])
        hits = []
        for i, s in enumerate(stories, start=1):
            try:
                canon = v2_ids.canonicalize_url(s["url"])
                aid = v2_ids.article_id(s["url"])
            except ValueError:
                canon, aid = "", ""
            pdate = str(s.get("publish_date") or "")[:10]
            hits.append(dict(hit_id=f"H-{eid}-p{page_no:04d}-{i:03d}", request_id=req_id, rank_in_response=i,
                             url_raw=s["url"], url_canonical=canon or s["url"], title_discovered=s.get("title"),
                             domain_discovered=s.get("media_name"), lang_discovered=s.get("language"),
                             pubdate_discovered_utc=(pdate + "T00:00:00Z") if re.match(r"\d{4}-\d\d-\d\d$", pdate)
                             else "", article_id=aid or "UNCANONICALISABLE"))
        v2_schema.append_rows(str(L1 / "discovery_hits.csv"), "discovery_hits", hits)
        print(eid, "page", page_no, len(stories), "token" if token else "END", flush=True)
        if not token:
            break
    marker.write_text(json.dumps({"event_id": eid, "query_spec_id": qs_id, "pages": page_no,
                                  "completed_utc": utc()}), encoding="utf-8")


# ===================================================================================== register / registry (stdlib)
def read_csv(path):
    if not Path(path).exists():
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def register(_):
    """events.csv + query_specs.csv from event_list.csv (unchanged) and QUERY_CHOICES.json. Exclusive create."""
    L1.mkdir(parents=True, exist_ok=True)
    ev, choices = events(), json.loads((REP / "QUERY_CHOICES.json").read_text(encoding="utf-8"))
    el_sha = sha_file(REPO / "event_list.csv")
    if (L1 / "events.csv").exists():
        raise SystemExit("events.csv exists; register runs once")
    v2_schema.append_rows(str(L1 / "events.csv"), "events", [dict(
        event_id=k, name=e["event_name"], category=e["category"], anchor_utc=e["start"].isoformat() + "T00:00:00Z",
        window_start_utc=e["start"].isoformat() + "T00:00:00Z",
        window_end_utc=(e["end"] + timedelta(days=1)).isoformat() + "T00:00:00Z", collection_mode="RETROSPECTIVE",
        register_version="event_list.csv (unchanged)", preregistered_sha256=el_sha) for k, e in sorted(ev.items())])
    v2_schema.append_rows(str(L1 / "query_specs.csv"), "query_specs", [dict(
        query_spec_id=f"QS-{k}-{c['variant']}-v1", event_id=k, source="MEDIACLOUD", query_string=c["query"],
        params_json={"collections": COLLECTIONS, "platform": PLATFORM, "page_size": PAGE_SIZE,
                     "window_inclusive": [ev[k]["start"].isoformat(), ev[k]["end"].isoformat()],
                     "selection_rule": c["rule_outcome"]},
        slicing="NONE", language_filter="", spec_version="v1", created_utc=utc()) for k, c in sorted(choices.items())])
    print("registered", len(ev), "events")


def qc_seq(rows):
    n = {}
    for r in rows:
        n[r["article_id"]] = n.get(r["article_id"], 0) + 1
    return n


def qc_row(seq, art, state, reason="", flags=(), rule="", note="", sup=""):
    seq[art] = seq.get(art, 0) + 1
    return dict(qc_row_id=f"QC-{art}-{seq[art]:02d}", article_id=art, state=state, reason_code=reason,
                flags=list(flags), rule_id=rule, decided_by="RULE", reviewer_role="", decided_utc=utc(),
                supersedes_qc_row_id=sup, note=note)


def registry(_):
    """articles.csv (one row per canonical article, all events) + DISCOVERED/URL_CANONICAL QC rows. Runs once,
    after discovery is complete for every event."""
    ev = events()
    missing = [k for k in ev if not (RAW / "discovery" / k / "_COMPLETE.json").exists()]
    if missing:
        raise SystemExit(f"discovery incomplete for {missing}")
    if (L1 / "articles.csv").exists():
        raise SystemExit("articles.csv exists; registry runs once")
    reqs = {r["request_id"]: r for r in read_csv(L1 / "discovery_requests.csv")}
    arts = {}
    bad = []
    for h in read_csv(L1 / "discovery_hits.csv"):
        if h["article_id"] == "UNCANONICALISABLE":
            bad.append(h)
            continue
        eid = h["hit_id"].split("-")[1]
        a = arts.setdefault(h["article_id"], {"url_canonical": h["url_canonical"], "urls": set(), "events": set(),
                                              "first": reqs[h["request_id"]]["request_utc"], "outlets": {},
                                              "pub": set()})
        a["urls"].add(h["url_raw"])
        a["events"].add(eid)
        a["first"] = min(a["first"], reqs[h["request_id"]]["request_utc"])
        a["outlets"][h["domain_discovered"]] = a["outlets"].get(h["domain_discovered"], 0) + 1
        if h["pubdate_discovered_utc"]:
            a["pub"].add(h["pubdate_discovered_utc"])
    rows = [dict(article_id=k, url_canonical=a["url_canonical"], urls_seen=sorted(a["urls"]),
                 outlet_id=max(sorted(a["outlets"]), key=a["outlets"].get) if a["outlets"] else "",
                 event_ids=sorted(a["events"]), first_discovered_utc=a["first"], discovery_sources=["MEDIACLOUD"],
                 pubdate_best_utc=min(a["pub"]) if a["pub"] else "", pubdate_basis="DISCOVERY" if a["pub"] else "",
                 current_snapshot_id="", canon_rules_version=v2_ids.URLCANON_RULES_VERSION)
            for k, a in sorted(arts.items())]
    v2_schema.append_rows(str(L1 / "articles.csv"), "articles", rows)
    seq = qc_seq(read_csv(L1 / "qc_states.csv"))
    qc = []
    for r in rows:
        qc.append(qc_row(seq, r["article_id"], "DISCOVERED", rule="MC-DISCOVERY-v1"))
        qc.append(qc_row(seq, r["article_id"], "URL_CANONICAL", rule=v2_ids.URLCANON_RULES_VERSION,
                         flags=["MULTI_EVENT"] if len(r["event_ids"]) > 1 else []))
    v2_schema.append_rows(str(L1 / "qc_states.csv"), "qc_states", qc)
    (REP / "UNCANONICALISABLE_HITS.json").write_text(json.dumps(bad, indent=1, ensure_ascii=False), encoding="utf-8")
    print("articles", len(rows), "uncanonicalisable hits", len(bad))


# ===================================================================================== publisher retrieval (.venv-v2)
UA = "Mozilla/5.0 (compatible; research-collection/1.0; academic news-corpus study)"
HOST_GAP, WORKERS = 3.0, 8
PAYWALL_MARKERS = ["subscribe to continue", "subscribe to read", "subscribers only", "already a subscriber",
                   "to continue reading", "create a free account to continue", "sign in to continue",
                   "this article is for subscribers", "subscribe now to read"]
TEASER_MAX_WORDS = 150  # provisional heuristic: paywall marker AND fewer words -> teaser (TX-2 N_min not frozen)
# Archive-eligible publisher failures (T3 §4.5): technical blocks only. Robots disallow, paywall and removed (404/410)
# pages are never sent to the archive.
ARCHIVE_ELIGIBLE = {"BLOCKED", "RATE_LIMITED", "HTTP_ERROR", "NETWORK_ERROR", "EMPTY"}


def retrieve(eid):
    import threading
    import gzip
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from urllib import robotparser
    from urllib.parse import urlsplit
    import requests
    import trafilatura
    from importlib import metadata
    tv = metadata.version("trafilatura")
    arts = [a for a in read_csv(L1 / "articles.csv") if eid in json.loads(a["event_ids"])]
    tried = {r["article_id"] for r in read_csv(L1 / "retrieval_attempts.csv") if r["method"] == "PUBLISHER"}
    todo = [a for a in arts if a["article_id"] not in tried]
    print(eid, "articles", len(arts), "to fetch", len(todo), flush=True)
    hdir = RAW / "html" / "publisher"
    hdir.mkdir(parents=True, exist_ok=True)
    snap_path = PROC / "text_snapshots.jsonl"
    locks, last, robots, rlock = {}, {}, {}, threading.Lock()

    def host_wait(host):
        with rlock:
            lk = locks.setdefault(host, threading.Lock())
        lk.acquire()
        gap = HOST_GAP - (time.time() - last.get(host, 0))
        if gap > 0:
            time.sleep(gap)
        return lk

    def robots_ok(scheme_host, url):
        with rlock:
            if scheme_host in robots:
                rp = robots[scheme_host]
                return None if rp == "UNAVAILABLE" else rp.can_fetch(UA, url)
        lk = host_wait(urlsplit(scheme_host).netloc)
        try:
            r = requests.get(scheme_host + "/robots.txt", headers={"User-Agent": UA}, timeout=(10, 20))
            rp = robotparser.RobotFileParser()
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
            elif 400 <= r.status_code < 500:
                rp.parse([])  # RFC 9309: 4xx -> no restrictions
            else:
                rp = "UNAVAILABLE"
        except requests.RequestException:
            rp = "UNAVAILABLE"
        finally:
            last[urlsplit(scheme_host).netloc] = time.time()
            lk.release()
        with rlock:
            robots[scheme_host] = rp
        return None if rp == "UNAVAILABLE" else rp.can_fetch(UA, url)

    def fetch(a):
        url = json.loads(a["urls_seen"])[0]  # an original URL as discovered (never the rewritten canonical form)
        sp = urlsplit(url)
        rec = {"attempt_id": f"RA-{a['article_id']}-PUB-1", "article_id": a["article_id"], "method": "PUBLISHER",
               "attempt_utc": utc(), "url_requested": url}
        allowed = robots_ok(f"{sp.scheme}://{sp.netloc}", url)
        rec["robots_allowed"] = allowed
        if allowed is False:
            rec.update(outcome="BLOCKED_ROBOTS", note="robots.txt disallows this URL for our user agent")
            return rec, None
        lk = host_wait(sp.netloc)
        try:
            rec["attempt_utc"] = utc()
            r = requests.get(url, headers={"User-Agent": UA}, timeout=(10, 30), allow_redirects=True)
            content = r.content[:15_000_000]
        except requests.RequestException as e:
            rec.update(outcome="NETWORK_ERROR", note=repr(e)[:200])
            return rec, None
        finally:
            last[sp.netloc] = time.time()
            lk.release()
        rec.update(http_status=r.status_code, final_url=r.url)
        if allowed is None:
            rec["note"] = "robots.txt unavailable (5xx/network); page fetched once"
        if r.status_code in (401, 403, 451):
            rec["outcome"] = "BLOCKED"
            return rec, None
        if r.status_code == 429:
            rec["outcome"] = "RATE_LIMITED"
            return rec, None
        if r.status_code in (404, 410):
            rec.update(outcome="HTTP_ERROR", recovery_reason="REMOVED_NOT_ARCHIVE_ELIGIBLE")
            return rec, None
        if r.status_code >= 400:
            rec["outcome"] = "HTTP_ERROR"
            return rec, None
        hp = hdir / f"{a['article_id']}.html.gz"
        with gzip.open(hp, "xb") as fh:
            fh.write(content)
        rec.update(html_path=str(hp.relative_to(REPO)).replace(os.sep, "/"),
                   html_sha256=hashlib.sha256(content).hexdigest())
        html = r.text
        js = trafilatura.extract(html, url=url, include_comments=False, include_tables=False,
                                 output_format="json", with_metadata=True)
        d = json.loads(js) if js else {}
        body = (d.get("text") or "").strip()
        words = len(body.split())
        rec["n_words"] = words
        pay = any(m in html.lower() for m in PAYWALL_MARKERS)
        if not body:
            rec["outcome"] = "EMPTY"
            return rec, None
        if pay and words < TEASER_MAX_WORDS:
            rec["outcome"] = "PAYWALL"
        else:
            rec["outcome"] = "OK"
        snap = {"snapshot_id": f"TS-{a['article_id']}-PUB-1", "article_id": a["article_id"],
                "attempt_id": rec["attempt_id"], "source_method": "PUBLISHER", "capture_id": "",
                "extractor": "trafilatura", "extractor_version": tv, "headline": d.get("title") or "",
                "body": body, "headline_sha256": hashlib.sha256((d.get("title") or "").encode()).hexdigest(),
                "body_norm_sha256": hashlib.sha256(v2_ids.normalize(body).encode()).hexdigest(),
                "content_cluster_id": v2_ids.content_cluster_id(body), "n_chars": len(body), "n_words": words,
                "page_date": d.get("date") or "", "page_author": d.get("author") or "",
                "paywall_marker": pay, "created_utc": utc()}
        return rec, snap

    qrows = read_csv(L1 / "qc_states.csv")
    seq = qc_seq(qrows)
    cur = {}
    for r in qrows:
        cur[r["article_id"]] = r["state"]
    # FETCH_PENDING once per article (a re-run after a collector error must not repeat the transition)
    pend = [qc_row(seq, a["article_id"], "FETCH_PENDING", rule="T3-ACQ-v1") for a in todo
            if cur.get(a["article_id"]) == "URL_CANONICAL"]
    if pend:
        v2_schema.append_rows(str(L1 / "qc_states.csv"), "qc_states", pend)
    done, buf_att, buf_qc, buf_snap = 0, [], [], []

    def flush():
        if buf_att:
            v2_schema.append_rows(str(L1 / "retrieval_attempts.csv"), "retrieval_attempts", buf_att)
        if buf_qc:
            v2_schema.append_rows(str(L1 / "qc_states.csv"), "qc_states", buf_qc)
        if buf_snap:
            with open(snap_path, "a", encoding="utf-8") as fh:
                for s in buf_snap:
                    fh.write(json.dumps(s, ensure_ascii=False) + "\n")
        buf_att.clear(), buf_qc.clear(), buf_snap.clear()

    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch, a): a for a in todo}
        for f in as_completed(futs):
            a = futs[f]
            try:
                rec, snap = f.result()
            except Exception as e:
                # a collector bug is NOT a retrieval outcome: no attempt row, article stays FETCH_PENDING and is
                # retried on the next run; the error is logged for inspection (never silently dropped)
                with open(REP / "COLLECTOR_ERRORS.jsonl", "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"utc": utc(), "stage": "retrieve", "article_id": a["article_id"],
                                         "error": repr(e)[:500]}) + "\n")
                print("COLLECTOR ERROR", a["article_id"], repr(e)[:150], flush=True)
                continue
            buf_att.append(rec)
            art, out = a["article_id"], rec["outcome"]
            if out == "OK":
                buf_qc.append(qc_row(seq, art, "TEXT_OK", rule="T3-ACQ-v1",
                                     flags=["SHORT_TEXT"] if (rec.get("n_words") or 0) < TEASER_MAX_WORDS else []))
            elif out == "PAYWALL":
                buf_qc.append(qc_row(seq, art, "TEXT_PARTIAL", reason="TEXT_PARTIAL_TEASER", rule="T3-ACQ-v1",
                                     note="paywall marker + short body; teaser stratum; never sent to the archive"))
            else:
                elig = out in ARCHIVE_ELIGIBLE and rec.get("recovery_reason") != "REMOVED_NOT_ARCHIVE_ELIGIBLE"
                buf_qc.append(qc_row(seq, art, "RECOVERY_PENDING", rule="T3-ACQ-v1",
                                     note=f"publisher {out} {rec.get('http_status', '')}; "
                                          f"{'ARCHIVE_ELIGIBLE' if elig else 'NOT_ARCHIVE_ELIGIBLE'}"))
                if not elig:
                    reason = "TEXT_FAILED_ROBOTS" if out == "BLOCKED_ROBOTS" else "TEXT_FAILED_HTTP"
                    buf_qc.append(qc_row(seq, art, "TEXT_FAILED", reason=reason, rule="T3-ACQ-v1",
                                         note="not archive-eligible (explicit restriction or removed page)"))
            if snap:
                buf_snap.append(snap)
            done += 1
            if len(buf_att) >= 50:
                flush()
                print(eid, "progress", done, "/", len(todo), flush=True)
    flush()
    print(eid, "retrieval done", done, flush=True)


# ===================================================================================== automated Stage-1 QC (.venv-v2)
# REL-2 pre-screen key terms, fixed before collection (from each event's V1 query / defining actor). The pre-screen
# NEVER excludes (QC REL-5 / §1); it only orders and flags for the human relevance screen.
KEY_TERMS = {"E001": ["shutdown"], "E002": ["red fort"], "E003": ["ebola", "bundibugyo"],
             "E004": ["global status report on cancer", "status report on cancer"], "E005": ["cebu"],
             "E006": ["genevieve"], "E007": ["nvidia"], "E008": ["gemini 3.5", "gemini omni"],
             "E009": ["one battle after another"], "E010": ["mullally"]}
KEY_TERMS_VERSION = "REL2-KEYTERMS-v1-2026-11-24"
PRESS_RELEASE_DOMAINS = {"einpresswire.com", "prnewswire.com", "businesswire.com", "globenewswire.com",
                         "accesswire.com", "newswire.com", "prweb.com", "prlog.org", "openpr.com", "newsfilecorp.com"}
LANG_MIN_PROB, LANG_MIN_CHARS = 0.90, 200  # provisional (tau_lang [C] not frozen); a flag, see the rules below


def qc(eid):
    import v2_lang
    from urllib.parse import urlsplit
    arts = {a["article_id"]: a for a in read_csv(L1 / "articles.csv") if eid in json.loads(a["event_ids"])}
    rows = read_csv(L1 / "qc_states.csv")
    cur = {}
    for r in rows:
        cur[r["article_id"]] = r["state"]
    snaps = {}
    if (PROC / "text_snapshots.jsonl").exists():
        for line in open(PROC / "text_snapshots.jsonl", encoding="utf-8"):
            s = json.loads(line)
            if s["article_id"] in arts:
                snaps[s["article_id"]] = s  # latest snapshot wins (archive snapshot after publisher failure)
    todo = [k for k in arts if cur.get(k) == "TEXT_OK" and k in snaps]
    seq = qc_seq(rows)
    lang_seen = qc_seq(read_csv(L1 / "lang_qc.csv"))  # existing language rows per article (for unique IDs)
    pre_path = PROC / "relevance_prescreen.csv"
    lang_rows, qc_out, pre = [], [], []
    for k in todo:
        a, s = arts[k], snaps[k]
        lr = v2_lang.detect_language(s["body"], min_prob=LANG_MIN_PROB, min_chars=LANG_MIN_CHARS, target="en")
        # unique per QC run of the article ("-1" for first-time QC, as before; "-2" after a superseding correction)
        lang_rows.append(dict(lang_qc_id=f"LQ-{k}-{lang_seen.get(k, 0) + 1}", article_id=k,
                              snapshot_id=s["snapshot_id"], created_utc=utc(),
                              **lr))
        url = json.loads(a["urls_seen"])[0]
        host = (urlsplit(url).hostname or "").removeprefix("www.")
        path = urlsplit(url).path.lower()
        flags = []
        if s["n_words"] < TEASER_MAX_WORDS:
            flags.append("SHORT_TEXT")
        if "/live/" in path or "live-updates" in path or "live-blog" in path:
            flags.append("LIVE_BLOG")
        if len(json.loads(a["event_ids"])) > 1:
            flags.append("MULTI_EVENT")
        qc_out.append(qc_row(seq, k, "AUTO_QC", rule="AUTO-QC-v1", flags=flags,
                             note=f"lang={lr['lang_detected']}:{lr['lang_prob']} {lr['lang_qc_status']}"))
        qc_out.append(qc_row(seq, k, "RELEVANCE_PENDING", rule="AUTO-QC-v1"))
        if host in PRESS_RELEASE_DOMAINS or any(host.endswith("." + d) for d in PRESS_RELEASE_DOMAINS):
            qc_out.append(qc_row(seq, k, "INELIGIBLE", reason="TYPE_PRESS_RELEASE", rule="QC-ID-4-domain-list-v1",
                                 note=f"press-release distribution domain {host}"))
        elif "/video/" in path or "/videos/" in path:
            qc_out.append(qc_row(seq, k, "INELIGIBLE", reason="NOT_AN_ARTICLE", rule="QC-TYPE-video-path-v1",
                                 note="video page URL"))
        elif lr["lang_qc_status"] == "HOLD_LANG_NON_TARGET":
            qc_out.append(qc_row(seq, k, "INELIGIBLE", reason="LANG_NON_ENGLISH", rule="QC-LG-4",
                                 note=f"confident {lr['lang_detected']} ({lr['lang_prob']}); kept in registry"))
        # REL-2 pre-screen, per linked event
        paras = [p for p in s["body"].split("\n") if p.strip()]
        for e2 in json.loads(a["event_ids"]):
            kt = KEY_TERMS[e2]
            hit = lambda t: any(x in t.lower() for x in kt)  # noqa: E731
            head = hit(s["headline"] or "")
            hit_paras = [i for i, p in enumerate(paras) if hit(p)]
            lead = any(i < 3 for i in hit_paras)
            # REL-2: (headline or first 3 paragraphs) AND >= 1 further body paragraph
            further = len(hit_paras) >= 1 if head else len(hit_paras) >= 2
            pat = re.compile("|".join(re.escape(x) for x in sorted(kt, key=len, reverse=True)))
            n_mentions = sum(len(pat.findall(p.lower())) for p in paras)  # non-overlapping, longest term first
            pre.append(dict(article_id=k, event_id=e2, headline_hit=head, lead_hit=lead,
                            further_paragraph_hit=further, n_mentions=n_mentions,
                            rel2_prescreen_pass=(head or lead) and further,
                            key_terms_version=KEY_TERMS_VERSION, lang_qc_status=lr["lang_qc_status"],
                            n_words=s["n_words"], source_method=s["source_method"]))
    if lang_rows:
        v2_schema.append_rows(str(L1 / "lang_qc.csv"), "lang_qc", lang_rows)
    if qc_out:
        v2_schema.append_rows(str(L1 / "qc_states.csv"), "qc_states", qc_out)
    if pre:
        new = not pre_path.exists()
        with open(pre_path, "a", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(pre[0]), lineterminator="\n")
            if new:
                w.writeheader()
            w.writerows(pre)
    print(eid, "qc", len(todo), "auto-ineligible", sum(1 for r in qc_out if r["state"] == "INELIGIBLE"), flush=True)


# ===================================================================================== checkpoint verification
def verify(label):
    """Schema/key/FK validation, raw-file hashes, append-only check vs the previous checkpoint, then a freeze manifest."""
    import v2_manifest
    rep = v2_schema.validate_dir(str(L1))
    problems = list(rep["errors"])
    for r in read_csv(L1 / "discovery_requests.csv"):
        p = REPO / r["raw_path"]
        if not p.exists() or sha_file(p) != r["raw_sha256"]:
            problems.append(f"raw discovery page missing/changed: {r['raw_path']}")
    import gzip
    n_html = 0
    for r in read_csv(L1 / "retrieval_attempts.csv"):
        if r["html_path"]:
            n_html += 1
            p = REPO / r["html_path"]
            if not p.exists() or hashlib.sha256(gzip.open(p).read()).hexdigest() != r["html_sha256"]:
                problems.append(f"html missing/changed: {r['html_path']}")
    mdir = PROC / "manifests"
    prev = sorted(mdir.glob("*.manifest.json"), key=lambda p: p.stat().st_mtime) if mdir.exists() else []
    app = v2_manifest.check_append_only(v2_manifest.load_manifest(prev[-1]), str(PROC)) if prev else {"ok": True,
                                                                                                         "problems": []}
    problems += app["problems"]
    files = [str(p) for p in sorted(L1.glob("*.csv"))]
    for extra in ("text_snapshots.jsonl", "relevance_prescreen.csv"):
        if (PROC / extra).exists():
            files.append(str(PROC / extra))
    m = v2_manifest.build_manifest(str(PROC), files, layer="L1-L3", tag=label, schema_version=v2_schema.SCHEMA_VERSION,
                                   code_git_hash=git_hash(),
                                   parents=[v2_manifest.load_manifest(prev[-1])["manifest_sha256"]] if prev else [])
    status = {"label": label, "utc": utc(), "valid": not problems, "n_problems": len(problems),
              "problems": problems[:50], "warnings": rep["warnings"], "row_counts": rep["row_counts"],
              "html_files_verified": n_html, "append_only_vs_previous": app["ok"]}
    if not problems:
        status["manifest"] = str(Path(v2_manifest.freeze(m, str(mdir))).relative_to(REPO))
    REP.mkdir(parents=True, exist_ok=True)
    with open(REP / "CHECKPOINTS.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(status, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in status.items() if k != "problems"}, ensure_ascii=False))
    if problems:
        print("PROBLEMS:", problems[:10])
        sys.exit(1)


STAGES = {"plan": plan, "discover": discover, "register": register, "registry": registry, "retrieve": retrieve,
          "qc": qc, "verify": verify}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in STAGES:
        sys.exit(__doc__)
    STAGES[sys.argv[1]](sys.argv[2])
