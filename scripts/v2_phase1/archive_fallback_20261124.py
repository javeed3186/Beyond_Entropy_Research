"""V2 Phase 1 — restricted Internet Archive (Wayback) fallback (2026-11-24).

Authorised by the researcher 2026-11-24 (IA Terms of Use, Privacy and Copyright policies reviewed), restricted to
research use, for ELIGIBLE TECHNICAL publisher failures only. Separate from the main collector on purpose.

Usage (repository root, .venv-v2; run only after primary retrieval has finished):
  python -I -B scripts/v2_phase1/archive_fallback_20261124.py eligibility      # counts only, no network
  python -I -B scripts/v2_phase1/archive_fallback_20261124.py run [--limit N]  # resumable fallback

Eligibility (publisher attempt must exist and be the article's current failure):
  ELIGIBLE  : outcome BLOCKED with HTTP 403 (automated-client block) | HTTP_ERROR (406 / other 4xx except 404/410,
              and 5xx) | RATE_LIMITED (429) | NETWORK_ERROR | EMPTY (HTTP 200, no extractable text, no paywall)
  EXCLUDED  : BLOCKED_ROBOTS (robots.txt disallow) | PAYWALL (teaser) | BLOCKED with 401/451 (authentication / legal)
              | HTTP 404/410 (removed) — never sent to the archive
Capture rule (QC protocol §7): the latest Wayback capture with HTTP 200 taken ON OR BEFORE pubdate + 2 days
(CDX index, `to=` bound). No capture in that window -> NO_ARCHIVE (a later capture is not used).
Politeness: sequential; >= 5 s between Internet Archive requests; one retry after 60 s on IA 429/5xx/network error;
three consecutive IA 429 responses stop the run (resume later). Archived pages that show a paywall marker with a
short body are recorded as PAYWALL and not used.
Records: a separate retrieval_attempts row (method WAYBACK, attempt RA-<id>-WBK-1), raw archived HTML (gz, sha256),
a text snapshot with source_method WAYBACK + capture_id + archive URL + original URL + publisher attempt, and QC rows
RECOVERY_PENDING -> TEXT_OK | TEXT_FAILED (reason code). Publisher rows are never modified.
"""
import gzip
import csv
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "v2_phase1"))
import collect_v2_phase1_20261124 as C  # noqa: E402  (helpers only; the main collector is not run)
import v2_ids  # noqa: E402
import v2_schema  # noqa: E402

IA_GAP, MAX_CONSEC_429, RETRY_WAIT = 5.0, 3, 60
REMOVED = {"404", "410"}
RESTRICTED_BLOCK = {"401", "451"}
RESTRICTED_HTTP = {"401", "402", "451"}  # authentication, Payment Required (paywall), legal: never sent to the archive


def classify(att):
    o, h = att["outcome"], att["http_status"]
    if o == "BLOCKED":
        return ("EXCLUDED_ACCESS_RESTRICTED_" + h) if h in RESTRICTED_BLOCK else "ELIGIBLE_BLOCKED_403"
    if o == "HTTP_ERROR":
        if h in REMOVED:
            return "EXCLUDED_REMOVED_" + h
        if h in RESTRICTED_HTTP:
            return "EXCLUDED_ACCESS_RESTRICTED_" + h
        return f"ELIGIBLE_HTTP_{h or 'NA'}"
    if o == "RATE_LIMITED":
        return "ELIGIBLE_RATE_LIMITED_429"
    if o == "NETWORK_ERROR":
        return "ELIGIBLE_NETWORK_ERROR"
    if o == "EMPTY":
        return "ELIGIBLE_EMPTY_PAGE"
    if o == "BLOCKED_ROBOTS":
        return "EXCLUDED_ROBOTS"
    if o == "PAYWALL":
        return "EXCLUDED_PAYWALL"
    return "NOT_A_FAILURE"


def load():
    arts = {a["article_id"]: a for a in C.read_csv(C.L1 / "articles.csv")}
    att = C.read_csv(C.L1 / "retrieval_attempts.csv")
    pub = {a["article_id"]: a for a in att if a["method"] == "PUBLISHER"}
    wbk = {a["article_id"] for a in att if a["method"] == "WAYBACK"}
    cur = {}
    for r in C.read_csv(C.L1 / "qc_states.csv"):
        cur[r["article_id"]] = r["state"]
    return arts, pub, wbk, cur


def eligibility(write=True):
    arts, pub, wbk, cur = load()
    cats, todo = Counter(), []
    for k, a in pub.items():
        c = classify(a)
        if c == "NOT_A_FAILURE":
            continue
        cats[c] += 1
        if c.startswith("ELIGIBLE") and cur.get(k) == "RECOVERY_PENDING" and k not in wbk:
            todo.append(k)
    rep = {"publisher_attempts": len(pub), "failure_categories": dict(sorted(cats.items())),
           "eligible_total": sum(v for c, v in cats.items() if c.startswith("ELIGIBLE")),
           "excluded_total": sum(v for c, v in cats.items() if c.startswith("EXCLUDED")),
           "eligible_pending_archive_attempt": len(todo), "already_attempted": len(wbk)}
    if write:
        (C.REP / "ARCHIVE_ELIGIBILITY.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))
    return arts, pub, cur, todo


def run(limit=None):
    import requests
    import trafilatura
    from importlib import metadata
    tv = metadata.version("trafilatura")
    arts, pub, cur, todo = eligibility(write=True)
    if limit:
        todo = todo[:limit]
    hdir = C.RAW / "html" / "wayback"
    hdir.mkdir(parents=True, exist_ok=True)
    seq = C.qc_seq(C.read_csv(C.L1 / "qc_states.csv"))
    # close excluded failures still pending recovery (e.g. HTTP 402 Payment Required): no archive request is made
    closing = []
    for k, p in pub.items():
        c = classify(p)
        if c.startswith("EXCLUDED") and cur.get(k) == "RECOVERY_PENDING":
            reason = "TEXT_FAILED_PAYWALL" if c.endswith("402") else ("TEXT_FAILED_ROBOTS" if c == "EXCLUDED_ROBOTS"
                                                                      else "TEXT_FAILED_HTTP")
            closing.append(C.qc_row(seq, k, "TEXT_FAILED", reason=reason, rule="ARCHIVE-FALLBACK-v1",
                                    note=f"{c}: access restriction respected; not sent to the Internet Archive"))
    if closing:
        v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", closing)
        print("closed excluded pending failures without archive request:", len(closing), flush=True)
    ia_get = _make_ia_get()
    done = Counter()
    for n, k in enumerate(todo, start=1):
        a, p = arts[k], pub[k]
        reason = (f"publisher {p['outcome']} {p['http_status']} ({classify(p)}); publisher attempt "
                  f"{p['attempt_id']} at {p['attempt_utc']}")
        rec, snap, qc_out = _attempt_one(k, a, p, ia_get, hdir, seq, tv, trafilatura, reason)
        # write immediately (resumable; one article at a time)
        v2_schema.append_rows(str(C.L1 / "retrieval_attempts.csv"), "retrieval_attempts", [rec])
        if snap:
            with open(C.PROC / "text_snapshots.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(snap, ensure_ascii=False) + "\n")
        v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", qc_out)
        done[rec["outcome"]] += 1
        if n % 25 == 0 or n == len(todo):
            print(f"archive {n}/{len(todo)} {dict(done)}", flush=True)
    print("ARCHIVE FALLBACK DONE", dict(done), flush=True)


def _make_ia_get(http_get=None):
    """Rate-limited Internet Archive GET (>= IA_GAP s apart; one retry after 60 s on 429/5xx/network; stop after
    MAX_CONSEC_429 consecutive 429s). `http_get` is injectable for synthetic tests."""
    import requests
    sess = requests.Session()
    sess.headers["User-Agent"] = C.UA
    get = http_get or (lambda url, **kw: sess.get(url, timeout=(15, 60), **kw))
    last, consec429 = [0.0], [0]

    def ia_get(url, **kw):
        for attempt in (1, 2):
            gap = IA_GAP - (time.time() - last[0])
            if gap > 0:
                time.sleep(gap)
            try:
                r = get(url, **kw)
            except requests.RequestException as e:
                last[0] = time.time()
                if attempt == 1:
                    time.sleep(RETRY_WAIT)
                    continue
                return None, repr(e)[:200]
            last[0] = time.time()
            if r.status_code == 429:
                consec429[0] += 1
                if consec429[0] >= MAX_CONSEC_429:
                    raise SystemExit("STOP: Internet Archive returned 429 three times in a row; resume later")
            else:
                consec429[0] = 0
            if r.status_code in (429, 500, 502, 503, 504) and attempt == 1:
                time.sleep(RETRY_WAIT)
                continue
            return r, None
        return None, "retry exhausted"
    return ia_get


def _attempt_one(k, a, p, ia_get, hdir, seq, tv, trafilatura, recovery_reason):
    """One archive attempt for one article under the existing rules. Returns (attempt_row, snapshot|None, qc_rows)."""
    if True:
        orig = json.loads(a["urls_seen"])[0]
        pd_ = (a["pubdate_best_utc"] or "")[:10]
        limit_dt = (datetime.strptime(pd_, "%Y-%m-%d") + timedelta(days=2)) if pd_ else None
        rec = {"attempt_id": f"RA-{k}-WBK-1", "article_id": k, "method": "WAYBACK", "attempt_utc": C.utc(),
               "url_requested": f"https://web.archive.org/cdx/search/cdx?url={orig}",
               "recovery_reason": recovery_reason, "note": f"original_url={orig}"}
        snap, qc_out = None, []
        if not limit_dt:
            rec.update(outcome="NO_ARCHIVE", note=rec["note"] + "; no publication date, capture window undefined")
        else:
            to = limit_dt.strftime("%Y%m%d") + "235959"
            cdx_url = "https://web.archive.org/cdx/search/cdx"
            r, err = ia_get(cdx_url, params={"url": orig, "to": to, "output": "json", "filter": "statuscode:200",
                                             "fl": "timestamp,original,statuscode,mimetype", "limit": "-1"})
            if r is not None and r.status_code in (401, 403, 451):
                # the Internet Archive itself restricts this URL/site: respected, never circumvented
                rec.update(outcome="BLOCKED", http_status=r.status_code,
                           note=rec["note"] + f"; Internet Archive denied CDX access (HTTP {r.status_code}): "
                                              "archive-side restriction respected")
            elif r is None or r.status_code != 200:
                rec.update(outcome="NETWORK_ERROR" if r is None else "HTTP_ERROR",
                           http_status=None if r is None else r.status_code,
                           note=rec["note"] + f"; CDX lookup failed {err or r.status_code}")
            else:
                try:
                    data = r.json()
                except ValueError:
                    data = []
                caps = data[1:] if data and data[0] and data[0][0] == "timestamp" else data
                if not caps:
                    rec.update(outcome="NO_ARCHIVE", note=rec["note"] + f"; no 200 capture on or before {to}")
                else:
                    ts = caps[-1][0]
                    arch_url = f"https://web.archive.org/web/{ts}id_/{caps[-1][1]}"
                    rec.update(url_requested=arch_url, capture_id=ts, attempt_utc=C.utc())
                    r2, err2 = ia_get(arch_url, allow_redirects=True)
                    if r2 is None:
                        rec.update(outcome="NETWORK_ERROR", note=rec["note"] + f"; {err2}")
                    else:
                        rec.update(http_status=r2.status_code, final_url=r2.url)
                        if r2.status_code in (401, 403, 451):
                            rec.update(outcome="BLOCKED", note=rec["note"] + "; Internet Archive denied the capture "
                                                                         "(archive-side restriction respected)")
                        elif r2.status_code != 200:
                            rec["outcome"] = "HTTP_ERROR"
                        else:
                            content = r2.content[:15_000_000]
                            hp = hdir / f"{k}.html.gz"
                            with gzip.open(hp, "xb") as fh:
                                fh.write(content)
                            rec.update(html_path=str(hp.relative_to(REPO)).replace(os.sep, "/"),
                                       html_sha256=hashlib.sha256(content).hexdigest())
                            html = r2.text
                            js = trafilatura.extract(html, url=orig, include_comments=False, include_tables=False,
                                                     output_format="json", with_metadata=True)
                            d = json.loads(js) if js else {}
                            body = (d.get("text") or "").strip()
                            words = len(body.split())
                            pay = any(m in html.lower() for m in C.PAYWALL_MARKERS)
                            rec["n_words"] = words
                            if not body:
                                rec["outcome"] = "EMPTY"
                            elif pay and words < C.TEASER_MAX_WORDS:
                                rec["outcome"] = "PAYWALL"
                            else:
                                rec["outcome"] = "OK"
                                lag = (datetime.strptime(ts[:8], "%Y%m%d") - datetime.strptime(pd_, "%Y-%m-%d")).days
                                snap = {"snapshot_id": f"TS-{k}-WBK-1", "article_id": k, "attempt_id": rec["attempt_id"],
                                        "source_method": "WAYBACK", "capture_id": ts, "archive_url": arch_url,
                                        "original_url": orig, "publisher_attempt_id": p["attempt_id"],
                                        "publisher_attempt_utc": p["attempt_utc"], "capture_lag_days": lag,
                                        "extractor": "trafilatura", "extractor_version": tv,
                                        "headline": d.get("title") or "", "body": body,
                                        "headline_sha256": hashlib.sha256((d.get("title") or "").encode()).hexdigest(),
                                        "body_norm_sha256": hashlib.sha256(v2_ids.normalize(body).encode()).hexdigest(),
                                        "content_cluster_id": v2_ids.content_cluster_id(body), "n_chars": len(body),
                                        "n_words": words, "page_date": d.get("date") or "",
                                        "page_author": d.get("author") or "", "paywall_marker": pay,
                                        "created_utc": C.utc()}
        out = rec["outcome"]
        if out == "OK":
            qc_out.append(C.qc_row(seq, k, "TEXT_OK", rule="ARCHIVE-FALLBACK-v1",
                                   flags=["SHORT_TEXT"] if (rec.get("n_words") or 0) < C.TEASER_MAX_WORDS else [],
                                   note=f"text from Wayback capture {rec['capture_id']} (source_method WAYBACK)"))
        else:
            reason = {"NO_ARCHIVE": "TEXT_FAILED_NO_ARCHIVE", "BLOCKED": "TEXT_FAILED_NO_ARCHIVE",
                      "PAYWALL": "TEXT_FAILED_PAYWALL"}.get(out, "TEXT_FAILED_HTTP")
            qc_out.append(C.qc_row(seq, k, "TEXT_FAILED", reason=reason, rule="ARCHIVE-FALLBACK-v1",
                                   note=f"publisher {p['outcome']} {p['http_status']}; archive {out}"))
        return rec, snap, qc_out


# ============================================================================ bounded soft-block mode (Command 7)
# Researcher decision 2026-11-24 (Command 7): restricted archive fallback for EXACTLY the 65 soft-block records in
# the approved closure list. The list is verified by SHA-256 and count; no article IDs are accepted from the command
# line. Publisher rows are never modified; archive attempts are separate WAYBACK rows; one attempt maximum.
APPROVED_SOFTBLOCK_LIST = REPO / "reports" / "post_fallback_qc_20261124" / "PHASE1_CLOSURE_TREATMENT_LIST.csv"
APPROVED_SOFTBLOCK_SHA256 = "791a6e369cc866b0bc6e18af2a9b58666656362b6a8ffe089f21667219d799d1"
APPROVED_SOFTBLOCK_N = 65
SOFTBLOCK_CORRECTION_RULE = "SOFTBLOCK-CORRECTION-v1"
SOFTBLOCK_FALLBACK_RULE = "SOFTBLOCK-FALLBACK-v1"
# explicit access restriction in the captured page (a reCAPTCHA footer alone is NOT a restriction)
ACCESS_RESTRICTION = re.compile(r"access denied|you (do not|don't) have permission|403 forbidden|subscribe to "
                                r"(continue|read)|subscribers only|this article is for subscribers|sign in to "
                                r"continue|create a free account to continue", re.I)


def load_softblock_list(path=APPROVED_SOFTBLOCK_LIST, sha=APPROVED_SOFTBLOCK_SHA256, n=APPROVED_SOFTBLOCK_N):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"STOP: approved list {path} does not match its approved SHA-256")
    rows = [r for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            if r["category"].startswith("SOFT_BLOCK_")]
    ids = [r["article_id"] for r in rows]
    if len(ids) != n or len(set(ids)) != n:
        raise SystemExit(f"STOP: approved list has {len(ids)} soft-block rows ({len(set(ids))} unique); expected {n}")
    return {r["article_id"]: r["category"] for r in rows}


def correct_softblock(apply=False, approved=None):
    """Stage B: superseding RELEVANCE_PENDING -> RECOVERY_PENDING rows (QC protocol §16) for the approved records.
    The whole batch is validated on a temporary copy of all tables first; any problem -> nothing is written."""
    approved = approved if approved is not None else load_softblock_list()
    qc = C.read_csv(C.L1 / "qc_states.csv")
    hist = defaultdict(list)
    for r in qc:
        hist[r["article_id"]].append(r)
    att = C.read_csv(C.L1 / "retrieval_attempts.csv")
    pub = {a["article_id"]: a for a in att if a["method"] == "PUBLISHER"}
    wbk = {a["article_id"] for a in att if a["method"] == "WAYBACK"}
    seq = C.qc_seq(qc)
    problems, rows = [], []
    for k, cat in sorted(approved.items()):
        last = hist[k][-1] if hist.get(k) else None
        p = pub.get(k)
        if last is None or last["state"] != "RELEVANCE_PENDING":
            problems.append(f"{k}: current state {last and last['state']} (expected RELEVANCE_PENDING)")
            continue
        if p is None or p["outcome"] != "OK" or p["http_status"] != "200":
            problems.append(f"{k}: publisher attempt is not an HTTP 200 OK record")
            continue
        if k in wbk:
            problems.append(f"{k}: an archive attempt already exists")
            continue
        row = C.qc_row(seq, k, "RECOVERY_PENDING", rule=SOFTBLOCK_CORRECTION_RULE, sup=last["qc_row_id"],
                       note=(f"CORRECTION (QC protocol §16 supersession): previous state RELEVANCE_PENDING "
                             f"[{last['qc_row_id']}] -> RECOVERY_PENDING; reason: soft block detected after QC — "
                             f"publisher returned HTTP 200 without article text ({cat}); researcher decision "
                             f"Command 7, 2026-11-24; ARCHIVE_ELIGIBLE (soft block)"))
        row.update(decided_by="HUMAN", reviewer_role="R1-researcher-decision")
        rows.append(row)
    if problems:
        raise SystemExit("STOP: correction batch rejected, nothing written:\n" + "\n".join(problems))
    with tempfile.TemporaryDirectory(prefix="softblock_validate_") as tmp:
        tdir = Path(tmp) / "tables"
        shutil.copytree(C.L1, tdir)
        v2_schema.append_rows(str(tdir / "qc_states.csv"), "qc_states", rows)
        rep = v2_schema.validate_dir(str(tdir))
        if not rep["valid"]:
            raise SystemExit("STOP: correction batch fails validation, nothing written:\n" + "\n".join(rep["errors"][:20]))
    if apply:
        v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", rows)
    print(f"correction batch: {len(rows)} rows validated{' and appended' if apply else ' (dry run)'}", flush=True)
    return rows


def run_softblock(approved=None, http_get=None):
    """Stage C: one restricted archive attempt per approved, corrected, unrestricted soft-block record."""
    import trafilatura
    from importlib import metadata
    tv = metadata.version("trafilatura")
    approved = approved if approved is not None else load_softblock_list()
    arts, pub, wbk, cur = load()
    snaps = {}
    with open(C.PROC / "text_snapshots.jsonl", encoding="utf-8") as fh:
        for line in fh:
            s = json.loads(line)
            if s["article_id"] in approved:
                snaps[s["article_id"]] = s
    hdir = C.RAW / "html" / "wayback"
    hdir.mkdir(parents=True, exist_ok=True)
    seq = C.qc_seq(C.read_csv(C.L1 / "qc_states.csv"))
    ia_get = _make_ia_get(http_get)
    log, done = [], Counter()
    for k, cat in sorted(approved.items()):
        entry = {"article_id": k, "category": cat}
        p = pub.get(k)
        if k not in arts or p is None:
            entry.update(action="STOPPED", reason="article or publisher attempt missing")
        elif k in wbk:
            entry.update(action="REJECTED_DUPLICATE", reason="an archive attempt already exists (one attempt max)")
        elif cur.get(k) != "RECOVERY_PENDING":
            entry.update(action="STOPPED", reason=f"state {cur.get(k)} (correction not applied)")
        elif p["outcome"] != "OK" or p["http_status"] != "200":
            entry.update(action="STOPPED", reason="publisher record is not an HTTP 200 soft block")
        else:
            body = (snaps.get(k) or {}).get("body", "")
            restriction = None
            if p.get("robots_allowed") == "false":
                restriction = ("robots.txt disallows the URL", "TEXT_FAILED_ROBOTS")
            elif (snaps.get(k) or {}).get("paywall_marker"):
                restriction = ("paywall marker in the publisher page", "TEXT_FAILED_PAYWALL")
            elif ACCESS_RESTRICTION.search(body):
                restriction = ("explicit access restriction in the publisher page", "TEXT_FAILED_HTTP")
            if restriction:
                rec = {"attempt_id": f"RA-{k}-WBK-1", "article_id": k, "method": "WAYBACK", "attempt_utc": C.utc(),
                       "url_requested": "not requested", "outcome": "NOT_ATTEMPTED_RESTRICTED",
                       "recovery_reason": f"soft block ({cat})", "note": f"restricted: {restriction[0]}; no request made"}
                qc_out = [C.qc_row(seq, k, "TEXT_FAILED", reason=restriction[1], rule=SOFTBLOCK_FALLBACK_RULE,
                                   note=f"soft block, archive not requested: {restriction[0]}")]
                v2_schema.append_rows(str(C.L1 / "retrieval_attempts.csv"), "retrieval_attempts", [rec])
                v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", qc_out)
                entry.update(action="CLOSED_RESTRICTED", reason=restriction[0], outcome=rec["outcome"])
            else:
                reason = (f"soft block: publisher HTTP 200 without article text ({cat}); publisher attempt "
                          f"{p['attempt_id']} at {p['attempt_utc']}; rule {SOFTBLOCK_FALLBACK_RULE}")
                rec, snap, qc_out = _attempt_one(k, arts[k], p, ia_get, hdir, seq, tv, trafilatura, reason)
                for r in qc_out:
                    r["rule_id"] = SOFTBLOCK_FALLBACK_RULE
                v2_schema.append_rows(str(C.L1 / "retrieval_attempts.csv"), "retrieval_attempts", [rec])
                if snap:
                    with open(C.PROC / "text_snapshots.jsonl", "a", encoding="utf-8") as fh:
                        fh.write(json.dumps(snap, ensure_ascii=False) + "\n")
                v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", qc_out)
                entry.update(action="ATTEMPTED", outcome=rec["outcome"], capture_id=rec.get("capture_id", ""),
                             n_words=rec.get("n_words", ""))
        done[entry["action"] + ("/" + entry["outcome"] if entry.get("outcome") else "")] += 1
        log.append(entry)
    (C.REP / "SOFTBLOCK_FALLBACK_LOG.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
    print("SOFT-BLOCK FALLBACK DONE", dict(done), flush=True)
    return log


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "eligibility":
        eligibility()
    elif cmd == "run":
        lim = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--limit" else None
        run(lim)
    elif cmd == "correct-softblock":
        correct_softblock(apply="--apply" in sys.argv)
    elif cmd == "run-softblock":
        run_softblock()
    else:
        sys.exit(__doc__)
