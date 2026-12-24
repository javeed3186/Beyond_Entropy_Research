"""V2 Phase 1 — independent read-only verification of discovery and retrieval (2026-11-24).

Usage (repository root, .venv-v2):
  python -I -B scripts/v2_phase1/phase1_verification_20261124.py discovery
  python -I -B scripts/v2_phase1/phase1_verification_20261124.py retrieval
Reads raw pages, tables, CHECKPOINTS.jsonl and manifests. Writes only JSON/CSV reports into
reports/v2_execution/phase1_collection_20261124/verification/. Never writes to collection data.
"""
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "v2_data"))
import v2_manifest  # noqa: E402
import v2_schema  # noqa: E402

TAG = "20261124"
RAW = REPO / "data" / "raw" / f"v2_phase1_collection_{TAG}"
PROC = REPO / "data" / "processed" / f"v2_phase1_collection_{TAG}"
T = PROC / "tables"
REP = REPO / "reports" / "v2_execution" / f"phase1_collection_{TAG}"
OUT = REP / "verification"
OUT.mkdir(parents=True, exist_ok=True)


def rows(name):
    p = T / f"{name}.csv"
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def discovery():
    problems, out = [], {}
    events = [r["event_id"] for r in rows("events")]
    qspec = {r["query_spec_id"]: r for r in rows("query_specs")}
    reqs = rows("discovery_requests")
    hits = rows("discovery_hits")
    req_by_id = {r["request_id"]: r for r in reqs}
    per = {}
    for e in events:
        d = RAW / "discovery" / e
        marker = d / "_COMPLETE.json"
        pages = sorted(d.glob("page_*.json"))
        m = json.loads(marker.read_text(encoding="utf-8")) if marker.exists() else None
        e_reqs = [r for r in reqs if r["request_id"].startswith(f"RQ-{e}-")]
        e_hits = [h for h in hits if h["hit_id"].startswith(f"H-{e}-")]
        raw_stories, raw_urls = 0, []
        for pg in pages:
            js = json.loads(pg.read_text(encoding="utf-8"))
            raw_stories += len(js["response"]["stories"])
            raw_urls += [s["url"] for s in js["response"]["stories"]]
        if not m:
            problems.append(f"{e}: no _COMPLETE marker")
        elif m["pages"] != len(pages):
            problems.append(f"{e}: marker pages {m['pages']} != files {len(pages)}")
        if len(e_reqs) != len(pages):
            problems.append(f"{e}: discovery_requests rows {len(e_reqs)} != raw pages {len(pages)}")
        if raw_stories != len(e_hits):
            problems.append(f"{e}: raw stories {raw_stories} != discovery_hits rows {len(e_hits)}")
        if sorted(raw_urls) != sorted(h["url_raw"] for h in e_hits):
            problems.append(f"{e}: raw page URLs do not match discovery_hits url_raw")
        if sum(int(r["n_returned"]) for r in e_reqs) != len(e_hits):
            problems.append(f"{e}: sum n_returned != hits")
        for r in e_reqs:
            if sha(REPO / r["raw_path"]) != r["raw_sha256"]:
                problems.append(f"{e}: raw page hash mismatch {r['raw_path']}")
        last = json.loads(pages[-1].read_text(encoding="utf-8")) if pages else None
        if last and last["response"]["pagination_token"]:
            problems.append(f"{e}: last page still has a pagination token")
        qs_ids = {r["query_spec_id"] for r in e_reqs}
        per[e] = {"query_spec_ids": sorted(qs_ids), "query": [qspec[q]["query_string"] for q in qs_ids],
                  "pages": len(pages), "hits": len(e_hits), "unique_articles": len({h["article_id"] for h in e_hits}),
                  "duplicate_hits_within_event": len(e_hits) - len({h["article_id"] for h in e_hits}),
                  "retried_requests": sum(1 for r in e_reqs if r["attempt_no"] != "1")}
    art_events = defaultdict(set)
    for h in hits:
        art_events[h["article_id"]].add(h["hit_id"].split("-")[1])
    cross = {a: sorted(v) for a, v in art_events.items() if len(v) > 1}
    articles = rows("articles")
    if articles and len(articles) != len(art_events):
        problems.append(f"articles rows {len(articles)} != unique article_ids in hits {len(art_events)}")
    # checkpoints: discovery-hit counts must be non-decreasing and end at the table count
    cps = [json.loads(l) for l in open(REP / "CHECKPOINTS.jsonl", encoding="utf-8")]
    seq = [c["row_counts"].get("discovery_hits", 0) for c in cps]
    if any(b < a for a, b in zip(seq, seq[1:])):
        problems.append("discovery_hits count decreased between checkpoints")
    # every manifest's recorded state must still be a byte-prefix of the current files (append-only)
    man = sorted((PROC / "manifests").glob("*.manifest.json"), key=lambda p: p.stat().st_mtime)
    app_fail = []
    for mp in man:
        mm = v2_manifest.load_manifest(mp)
        if v2_manifest.verify_manifest(mm, str(PROC))["problems"] and False:
            pass
        r = v2_manifest.check_append_only(mm, str(PROC))
        if not r["ok"]:
            app_fail.append({mp.name: r["problems"]})
        if v2_manifest._content_hash(mm) != mm["manifest_sha256"]:
            app_fail.append({mp.name: ["manifest self-hash mismatch"]})
    problems += [f"append-only: {x}" for x in app_fail]
    out = {"events_expected": 10, "events_present": len(per), "per_event": per,
           "total_pages": sum(v["pages"] for v in per.values()), "total_hits": len(hits),
           "unique_articles_in_hits": len(art_events), "duplicate_hits": len(hits) - len(art_events),
           "articles_registry_rows": len(articles), "cross_event_articles": len(cross),
           "checkpoints": len(cps), "checkpoint_discovery_hit_sequence": seq, "manifests": len(man),
           "manifests_append_only_ok": not app_fail, "problems": problems, "valid": not problems}
    (OUT / "DISCOVERY_VERIFICATION.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "per_event"}, indent=1))
    for e, v in per.items():
        print(e, v["pages"], v["hits"], v["unique_articles"], v["duplicate_hits_within_event"], v["query"][0][:60])


def retrieval():
    problems = []
    arts = {a["article_id"]: a for a in rows("articles")}
    att = rows("retrieval_attempts")
    pub = defaultdict(list)
    for a in att:
        pub[(a["article_id"], a["method"])].append(a)
    missing = [k for k in arts if (k, "PUBLISHER") not in pub]
    dup_att = [k for k, v in pub.items() if len(v) > 1]
    snaps = {}
    for line in open(PROC / "text_snapshots.jsonl", encoding="utf-8"):
        s = json.loads(line)
        snaps.setdefault(s["article_id"], []).append(s)
    qc = rows("qc_states")
    cur = {}
    for r in qc:
        cur[r["article_id"]] = (r["state"], r["reason_code"], r["note"])
    rep = v2_schema.validate_dir(str(T))
    problems += rep["errors"]
    # html hashes
    bad_html = 0
    for a in att:
        if a["html_path"]:
            p = REPO / a["html_path"]
            if not p.exists() or hashlib.sha256(gzip.open(p).read()).hexdigest() != a["html_sha256"]:
                bad_html += 1
    if bad_html:
        problems.append(f"{bad_html} html files missing or changed")
    # OK outcomes must have a snapshot; snapshots must belong to OK/PAYWALL attempts
    ok_no_snap = [a["article_id"] for a in att if a["outcome"] in ("OK", "PAYWALL") and a["article_id"] not in snaps]
    if ok_no_snap:
        problems.append(f"{len(ok_no_snap)} OK/PAYWALL attempts without a text snapshot")
    per_event = defaultdict(Counter)
    for k, a in arts.items():
        for e in json.loads(a["event_ids"]):
            per_event[e]["articles"] += 1
            pa = pub.get((k, "PUBLISHER"))
            per_event[e]["publisher_" + (pa[0]["outcome"] if pa else "MISSING")] += 1
            per_event[e]["state_" + cur.get(k, ("NONE",))[0]] += 1
    outcomes = Counter(a["outcome"] for a in att if a["method"] == "PUBLISHER")
    http = Counter(a["http_status"] for a in att if a["method"] == "PUBLISHER" and a["outcome"] in
                   ("HTTP_ERROR", "BLOCKED", "RATE_LIMITED"))
    words = [s[-1]["n_words"] for s in snaps.values()]
    short = sum(1 for w in words if w < 150)
    very_short = sum(1 for w in words if w < 50)
    states = Counter(v[0] for v in cur.values())
    reasons = Counter((v[0], v[1]) for v in cur.values() if v[1])
    elig = Counter()
    for k, (st, rc, note) in cur.items():
        if st == "RECOVERY_PENDING":
            elig["ARCHIVE_ELIGIBLE" if "ARCHIVE_ELIGIBLE" in note and "NOT_ARCHIVE" not in note else "NOT_ELIGIBLE"] += 1
    out = {"articles": len(arts), "publisher_attempts": sum(len(v) for k, v in pub.items() if k[1] == "PUBLISHER"),
           "wayback_attempts": sum(len(v) for k, v in pub.items() if k[1] == "WAYBACK"),
           "articles_missing_publisher_attempt": len(missing), "duplicate_attempt_keys": len(dup_att),
           "publisher_outcomes": dict(outcomes), "http_status_of_failures": dict(http),
           "text_snapshots": sum(len(v) for v in snaps.values()), "articles_with_text": len(snaps),
           "snapshots_under_150_words": short, "snapshots_under_50_words": very_short,
           "current_states": dict(states), "reason_codes": {f"{a}|{b}": n for (a, b), n in reasons.items()},
           "recovery_pending_by_eligibility": dict(elig), "schema_valid": rep["valid"],
           "per_event": {e: dict(c) for e, c in sorted(per_event.items())},
           "problems": problems[:50], "valid": not problems}
    (OUT / "RETRIEVAL_VERIFICATION.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    with open(OUT / "MISSING_PUBLISHER_ATTEMPTS.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["article_id", "event_ids", "url"])
        for k in missing:
            w.writerow([k, arts[k]["event_ids"], json.loads(arts[k]["urls_seen"])[0]])
    print(json.dumps({k: v for k, v in out.items() if k != "per_event"}, indent=1))


PFQ = REPO / "reports" / "post_fallback_qc_20261124"


def archive():
    """Read-only reconciliation of the restricted archive fallback (2026-11-24). Writes reports into PFQ only."""
    sys.path.insert(0, str(REPO / "scripts" / "v2_phase1"))
    import archive_fallback_20261124 as A  # classify() only; nothing is run
    PFQ.mkdir(parents=True, exist_ok=True)
    arts = {a["article_id"]: a for a in rows("articles")}
    att = rows("retrieval_attempts")
    pub = {a["article_id"]: a for a in att if a["method"] == "PUBLISHER"}
    wb = [a for a in att if a["method"] == "WAYBACK"]
    wb_by = defaultdict(list)
    for a in wb:
        wb_by[a["article_id"]].append(a)
    eligible = {k for k, p in pub.items() if A.classify(p).startswith("ELIGIBLE")}
    excluded = {k: A.classify(p) for k, p in pub.items() if A.classify(p).startswith("EXCLUDED")}
    problems = []
    dup = {k: len(v) for k, v in wb_by.items() if len(v) > 1}
    not_eligible_attempted = sorted(set(wb_by) - eligible)
    eligible_not_attempted = sorted(eligible - set(wb_by))
    if dup:
        problems.append(f"duplicate WAYBACK attempts for {len(dup)} articles")
    if not_eligible_attempted:
        problems.append(f"{len(not_eligible_attempted)} WAYBACK attempts on non-eligible articles")
    if eligible_not_attempted:
        problems.append(f"{len(eligible_not_attempted)} eligible articles without a WAYBACK attempt")
    unknown_art = [k for k in wb_by if k not in arts]
    if unknown_art:
        problems.append(f"{len(unknown_art)} WAYBACK attempts reference unknown article_ids")
    snaps = defaultdict(list)
    for line in open(PROC / "text_snapshots.jsonl", encoding="utf-8"):
        s = json.loads(line)
        snaps[s["article_id"]].append(s)
    qc = rows("qc_states")
    hist = defaultdict(list)
    for r in qc:
        hist[r["article_id"]].append(r)
    per_event, outcomes, lag, issues = defaultdict(Counter), Counter(), [], []
    for a in wb:
        k = a["article_id"]
        ev = json.loads(arts[k]["event_ids"])[0] if k in arts else "?"
        per_event[ev][a["outcome"]] += 1
        outcomes[a["outcome"]] += 1
        wsn = [s for s in snaps.get(k, []) if s.get("source_method") == "WAYBACK"]
        last = hist[k][-1] if hist[k] else {}
        if a["outcome"] == "OK":
            if len(wsn) != 1:
                issues.append((k, f"OK attempt with {len(wsn)} WAYBACK snapshots"))
            else:
                s = wsn[0]
                lag.append(s.get("capture_lag_days"))
                if s.get("capture_lag_days") is None or s["capture_lag_days"] > 2:
                    issues.append((k, f"capture lag {s.get('capture_lag_days')} d exceeds pubdate + 2 d rule"))
                if s.get("capture_id") != a["capture_id"] or s.get("attempt_id") != a["attempt_id"]:
                    issues.append((k, "snapshot provenance does not match attempt"))
            if a["html_path"] and hashlib.sha256(gzip.open(REPO / a["html_path"]).read()).hexdigest() != a["html_sha256"]:
                issues.append((k, "archived HTML hash mismatch"))
            if last.get("state") not in ("TEXT_OK", "AUTO_QC", "RELEVANCE_PENDING", "INELIGIBLE"):
                issues.append((k, f"OK attempt but current state {last.get('state')}"))
        else:
            if wsn:
                issues.append((k, f"{a['outcome']} attempt but a WAYBACK snapshot exists"))
            if last.get("state") != "TEXT_FAILED":
                issues.append((k, f"{a['outcome']} attempt but current state {last.get('state')}"))
    still_pending = [k for k, h in hist.items() if h and h[-1]["state"] == "RECOVERY_PENDING"]
    excl_closed = Counter(excluded[k] + "->" + (hist[k][-1]["state"] + "/" + hist[k][-1]["reason_code"])
                          for k in excluded if hist[k])
    rep = {"wayback_attempt_rows": len(wb), "unique_articles_attempted": len(wb_by), "eligible_by_rule": len(eligible),
           "outcomes": dict(outcomes), "per_event": {e: dict(c) for e, c in sorted(per_event.items())},
           "duplicate_attempts": dup, "attempted_but_not_eligible": not_eligible_attempted[:20],
           "eligible_but_not_attempted": eligible_not_attempted[:20], "unknown_article_ids": unknown_art[:20],
           "capture_lag_days": dict(Counter(lag)), "records_still_RECOVERY_PENDING": len(still_pending),
           "excluded_failures_final_state": dict(excl_closed), "consistency_issues": len(issues),
           "consistency_issue_examples": issues[:20], "problems": problems, "valid": not problems and not issues}
    (PFQ / "ARCHIVE_RECONCILIATION.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    with open(PFQ / "ARCHIVE_ATTEMPTS_BY_ARTICLE.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["article_id", "event_id", "publisher_outcome", "publisher_http", "archive_outcome", "archive_http",
                    "capture_id", "n_words", "note"])
        for a in wb:
            p = pub[a["article_id"]]
            w.writerow([a["article_id"], json.loads(arts[a["article_id"]]["event_ids"])[0], p["outcome"],
                        p["http_status"], a["outcome"], a["http_status"], a["capture_id"], a["n_words"], a["note"][:200]])
    print(json.dumps({k: v for k, v in rep.items() if k not in ("per_event",)}, indent=1))
    for e, c in rep["per_event"].items():
        print(e, c)


def registry():
    """Read-only full-registry QC (2026-11-24). Diagnostics are report-only indicators, not QC rules."""
    import re
    sys.path.insert(0, str(REPO / "scripts" / "v2_data"))
    import v2_ids
    PFQ.mkdir(parents=True, exist_ok=True)
    arts = {a["article_id"]: a for a in rows("articles")}
    art_rows = rows("articles")
    hits = rows("discovery_hits")
    att = rows("retrieval_attempts")
    qc = rows("qc_states")
    lang = rows("lang_qc")
    events = {r["event_id"] for r in rows("events")}
    snaps = defaultdict(list)
    for line in open(PROC / "text_snapshots.jsonl", encoding="utf-8"):
        s = json.loads(line)
        snaps[s["article_id"]].append(s)
    problems, warn = [], []
    # identity
    if len(art_rows) != len(arts):
        problems.append(f"duplicate article_id rows: {len(art_rows) - len(arts)}")
    bad_id = [k for k, a in arts.items() if v2_ids.article_id(a["url_canonical"]) != k]
    if bad_id:
        problems.append(f"{len(bad_id)} article_ids do not recompute from url_canonical")
    bad_ev = [k for k, a in arts.items() if not json.loads(a["event_ids"]) or set(json.loads(a["event_ids"])) - events]
    if bad_ev:
        problems.append(f"{len(bad_ev)} articles with missing/unknown event_ids")
    multi_ev = [k for k, a in arts.items() if len(json.loads(a["event_ids"])) > 1]
    for f in ("url_canonical", "urls_seen", "first_discovered_utc", "canon_rules_version"):
        miss = sum(1 for a in arts.values() if not a[f])
        if miss:
            problems.append(f"{miss} articles missing {f}")
    miss_pub = sum(1 for a in arts.values() if not a["pubdate_best_utc"])
    miss_outlet = sum(1 for a in arts.values() if not a["outlet_id"])
    # orphans
    orphan = {"hits": sum(1 for h in hits if h["article_id"] not in arts),
              "attempts": sum(1 for a in att if a["article_id"] not in arts),
              "qc_states": sum(1 for r in qc if r["article_id"] not in arts),
              "lang_qc": sum(1 for r in lang if r["article_id"] not in arts),
              "snapshots": sum(1 for k in snaps if k not in arts)}
    if any(orphan.values()):
        problems.append(f"orphan records: {orphan}")
    # attempts
    pubc = Counter(a["article_id"] for a in att if a["method"] == "PUBLISHER")
    if any(v != 1 for v in pubc.values()) or len(pubc) != len(arts):
        problems.append("publisher attempts not exactly one per article")
    # states
    hist = defaultdict(list)
    for r in qc:
        hist[r["article_id"]].append(r)
    cur = {k: (h[-1]["state"], h[-1]["reason_code"]) for k, h in hist.items()}
    no_state = [k for k in arts if k not in cur]
    if no_state:
        problems.append(f"{len(no_state)} articles without QC state")
    states = Counter(s for s, _ in cur.values())
    text_states = {"AUTO_QC", "RELEVANCE_PENDING"}
    for k, (s, rc) in cur.items():
        has = bool(snaps.get(k))
        if s in text_states and not has:
            problems.append(f"{k}: state {s} without text snapshot")
        if s == "TEXT_FAILED" and has:
            warn.append(f"{k}: TEXT_FAILED but a snapshot exists")
        if s in ("RECOVERY_PENDING", "FETCH_PENDING", "TEXT_OK", "AUTO_QC"):
            problems.append(f"{k}: unfinished state {s}")
    # invariant: one lang_qc row per AUTO_QC run (a superseding correction + re-QC gives a second run)
    langc = Counter(r["article_id"] for r in lang)
    auto_runs = {k: sum(1 for x in h if x["state"] == "AUTO_QC") for k, h in hist.items()}
    lang_mismatch = [k for k, n in auto_runs.items() if n and langc.get(k, 0) != n]
    if lang_mismatch:
        problems.append(f"{len(lang_mismatch)} articles whose lang_qc rows do not match their AUTO_QC runs")
    rep_schema = v2_schema.validate_dir(str(T))
    problems += rep_schema["errors"][:20]
    # duplicates (exact body) on current snapshots of text-bearing articles
    latest = {k: v[-1] for k, v in snaps.items()}
    clus = defaultdict(list)
    for k, s in latest.items():
        clus[s["content_cluster_id"]].append(k)
    dup_clusters = {c: m for c, m in clus.items() if len(m) > 1}
    cross_ev_clusters = sum(1 for m in dup_clusters.values()
                            if len({json.loads(arts[k]["event_ids"])[0] for k in m}) > 1)
    # report-only text diagnostics
    hits_by_art = defaultdict(list)
    for h in hits:
        hits_by_art[h["article_id"]].append(h)
    tok = lambda t: set(re.findall(r"[a-z0-9]+", (t or "").lower()))  # noqa: E731
    diag = Counter()
    diag_rows = []
    for k, s in latest.items():
        st = cur.get(k, ("", ""))[0]
        body, head = s.get("body", ""), s.get("headline", "")
        flags = []
        if s["n_words"] < 50:
            flags.append("UNDER_50_WORDS")
        elif s["n_words"] < 150:
            flags.append("UNDER_150_WORDS")
        if re.search(r"wayback machine|web\.archive\.org|internet archive", body, re.I):
            flags.append("ARCHIVE_BANNER_TEXT")
        if re.search(r"Ã.|â€|�", body):
            flags.append("ENCODING_ARTEFACT")
        if not head.strip():
            flags.append("NO_PAGE_HEADLINE")
        else:
            dt = tok(hits_by_art[k][0]["title_discovered"]) if hits_by_art.get(k) else set()
            if dt and len(tok(head) & dt) / max(1, len(dt)) < 0.3:
                flags.append("HEADLINE_DIFFERS_FROM_DISCOVERY_TITLE")
        if s.get("paywall_marker"):
            flags.append("PAYWALL_MARKER_IN_PAGE")
        for f in flags:
            diag[(st, f)] += 1
        if flags and st in ("RELEVANCE_PENDING",):
            diag_rows.append([k, json.loads(arts[k]["event_ids"])[0], s["source_method"], s["n_words"], ";".join(flags)])
    # per event table
    ev_tab = {}
    hits_ev = Counter(h["hit_id"].split("-")[1] for h in hits)
    for e in sorted(events):
        ks = [k for k, a in arts.items() if e in json.loads(a["event_ids"])]
        c = Counter(cur[k][0] for k in ks)
        rc = Counter(f"{cur[k][0]}|{cur[k][1]}" for k in ks if cur[k][1])
        txt = [k for k in ks if k in latest]
        src = Counter(latest[k]["source_method"] for k in txt)
        ev_dup = sum(len(m) - 1 for m in dup_clusters.values() if json.loads(arts[m[0]]["event_ids"])[0] == e)
        ev_tab[e] = {"discovery_hits": hits_ev[e], "unique_articles": len(ks), "text_available": len(txt),
                     "text_publisher": src.get("PUBLISHER", 0), "text_wayback": src.get("WAYBACK", 0),
                     "relevance_pending": c.get("RELEVANCE_PENDING", 0), "ineligible_auto": c.get("INELIGIBLE", 0),
                     "text_failed": c.get("TEXT_FAILED", 0), "text_partial": c.get("TEXT_PARTIAL", 0),
                     "exact_duplicate_copies": ev_dup, "reason_codes": dict(sorted(rc.items()))}
    rep = {"articles": len(arts), "unique_article_ids": len(arts), "discovery_hits": len(hits),
           "multi_event_articles": len(multi_ev), "missing_pubdate": miss_pub, "missing_outlet": miss_outlet,
           "orphans": orphan, "current_states": dict(states),
           "reason_codes": dict(Counter(f"{s}|{r}" for s, r in cur.values() if r)),
           "articles_with_text": len(latest), "text_source": dict(Counter(s["source_method"] for s in latest.values())),
           "lang_qc_rows": len(lang), "lang_status_auto_qc": dict(Counter(r["lang_qc_status"] for r in lang)),
           "exact_duplicate_clusters": len(dup_clusters),
           "articles_in_exact_duplicate_clusters": sum(len(m) for m in dup_clusters.values()),
           "cross_event_exact_clusters": cross_ev_clusters,
           "diagnostics_report_only": {f"{a}|{b}": n for (a, b), n in sorted(diag.items())},
           "schema_valid": rep_schema["valid"], "schema_row_counts": rep_schema["row_counts"],
           "per_event": ev_tab, "warnings": warn[:20], "problems": problems[:50], "valid": not problems}
    (lambda pth: (_ for _ in ()).throw(FileExistsError(pth)) if pth.exists() else pth.write_text)(PFQ / f"FULL_REGISTRY_QC_{LABEL}.json")(json.dumps(rep, indent=1), encoding="utf-8")
    with open(PFQ / f"TEXT_DIAGNOSTICS_RELEVANCE_PENDING_{LABEL}.csv", "x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["article_id", "event_id", "source_method", "n_words", "diagnostic_flags_report_only"])
        w.writerows(diag_rows)
    print(json.dumps({k: v for k, v in rep.items() if k != "per_event"}, indent=1))
    for e, v in ev_tab.items():
        print(e, {k: v[k] for k in v if k != "reason_codes"})


LABEL = sys.argv[2] if len(sys.argv) > 2 else "unlabelled"

if __name__ == "__main__":
    {"discovery": discovery, "retrieval": retrieval, "archive": archive, "registry": registry}[sys.argv[1]]()
