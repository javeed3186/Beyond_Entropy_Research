"""V2-P1-T1.1 — one-time controlled recovery of the 15 GDELT audit queries that failed with HTTP 429 (2026-11-24).

Usage (repository root):
  python -I -B scripts/v2_phase1/gdelt_rate_limit_recovery_20261124.py <AUDIT_RAW_DIR> <NEW_OUT_DIR>

Approved protocol (researcher, 2026-11-24):
  * only the queries whose FINAL status in the original REQUEST_LOG.json is not 200 — must be exactly the 15 verified
    in preflight (EXPECTED_FAILED); otherwise the script stops before any request;
  * parameters are copied verbatim from the original log (not rebuilt);
  * strictly sequential; >= 60 s between requests (GAP_SECONDS = 65); ONE attempt per query; no automatic retry;
  * HTTP 429 -> RATE_LIMITED_FINAL and move on (a Retry-After longer than the gap is honoured; > 900 s -> stop);
  * HTTP 401/403 -> FAILED and STOP (access restriction; remaining queries NOT_ATTEMPTED);
  * other non-200 or network error -> FAILED; HTTP 200 that is not parseable JSON -> INVALID_RESPONSE;
  * reads the original audit directory only; writes only into NEW_OUT_DIR (created exclusively).
Outputs: raw/<original file name> for RECOVERED responses; RECOVERY_LOG.jsonl (written after every request);
RECOVERY_LOG.csv and RECOVERY_SUMMARY.json at the end.
"""
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

API = "https://api.gdeltproject.org/api/v2/doc/doc"          # same endpoint as the original audit
HEADERS = {"User-Agent": "Mozilla/5.0 (research-audit/1.0)"}  # same generic client string as the original audit
GAP_SECONDS = 65
MAX_RETRY_AFTER = 900
TIMEOUT = 60
EXPECTED_FAILED = [
    "A_E001_v1query_timelinevolraw.json", "A_E001_english_timelinevolraw.json", "A_E002_english_timelinevolraw.json",
    "A_E003_v1query_timelinevolraw.json", "A_E005_v1query_timelinevolraw.json", "A_E007_v1query_timelinevolraw.json",
    "A_E007_english_timelinevolraw.json", "A_E008_english_timelinevolraw.json", "A_E009_v1query_timelinevolraw.json",
    "A_E010_v1query_timelinevolraw.json", "B_E002_day2_artlist.json", "B_E002_day3_artlist.json",
    "B_E002_day4_artlist.json", "B_E002_day5_artlist.json", "B_E002_day6_artlist.json",
]


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def failed_queries(audit_dir: Path):
    log = json.loads((audit_dir / "REQUEST_LOG.json").read_text(encoding="utf-8"))
    by = {}
    for r in log:
        by.setdefault(r["file"], []).append(r)
    out = []
    for f, rs in by.items():
        if rs[-1]["status"] != 200:
            if any(x["params"] != rs[0]["params"] for x in rs):
                raise SystemExit(f"STOP: inconsistent params across attempts for {f}")
            out.append((f, rs[0]["params"], [x["status"] for x in rs]))
    return out


def parse_records(text, mode):
    d = json.loads(text)
    if mode == "TimelineVolRaw":
        vals = [p.get("value", 0) for s in (d.get("timeline") or []) for p in s.get("data", [])]
        return len(vals), int(sum(vals))
    return len(d.get("articles") or []), None


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    audit, out = Path(sys.argv[1]), Path(sys.argv[2])
    todo = failed_queries(audit)
    if [f for f, _, _ in todo] != EXPECTED_FAILED:
        raise SystemExit(f"STOP: failed-query list differs from the verified 15: {[f for f, _, _ in todo]}")
    out.mkdir(parents=True, exist_ok=False)
    (out / "raw").mkdir()
    jl = out / "RECOVERY_LOG.jsonl"
    rows, stop_reason = [], None
    for i, (fname, params, orig_statuses) in enumerate(todo):
        parts = fname.split("_")
        rec = {"query_id": fname.rsplit(".", 1)[0], "event_id": parts[1], "original_file": fname,
               "original_statuses": orig_statuses, "params": params, "attempt": 1}
        if stop_reason:
            rec.update(outcome="NOT_ATTEMPTED", error=f"run stopped earlier: {stop_reason}")
        else:
            if i > 0:
                time.sleep(GAP_SECONDS)
            rec["request_utc"] = utc()
            try:
                r = requests.get(API, params=params, headers=HEADERS, timeout=TIMEOUT)
                rec["response_utc"] = utc()
                rec["http_status"], text = r.status_code, r.text
                rec["response_bytes"] = len(r.content)
                rec["retry_after"] = r.headers.get("Retry-After", "")
            except requests.RequestException as e:
                rec.update(response_utc=utc(), http_status=None, response_bytes=0, outcome="FAILED",
                           error=f"network error: {e!r}")
                text = None
            if text is not None:
                st = rec["http_status"]
                if st == 200:
                    try:
                        n, total = parse_records(text, params["mode"])
                        rec.update(outcome="RECOVERED", n_records=n, timeline_total=total, error="")
                        with open(out / "raw" / fname, "x", encoding="utf-8") as fh:
                            fh.write(text)
                    except (ValueError, AttributeError) as e:
                        rec.update(outcome="INVALID_RESPONSE", error=f"HTTP 200 not parseable: {e!r}; "
                                                                      f"head={text[:160]!r}")
                elif st == 429:
                    rec.update(outcome="RATE_LIMITED_FINAL", error=f"HTTP 429; head={text[:160]!r}")
                    ra = rec["retry_after"]
                    if ra.isdigit() and int(ra) > MAX_RETRY_AFTER:
                        stop_reason = f"Retry-After {ra}s exceeds {MAX_RETRY_AFTER}s"
                    elif ra.isdigit() and int(ra) > GAP_SECONDS:
                        time.sleep(int(ra) - GAP_SECONDS)
                elif st in (401, 403):
                    rec.update(outcome="FAILED", error=f"HTTP {st} access restriction; head={text[:160]!r}")
                    stop_reason = f"HTTP {st} on {fname}"
                else:
                    rec.update(outcome="FAILED", error=f"HTTP {st}; head={text[:160]!r}")
        with open(jl, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        rows.append(rec)
        print(i + 1, fname, rec.get("http_status"), rec["outcome"], rec.get("n_records", ""), flush=True)
    cols = ["query_id", "event_id", "original_file", "params", "attempt", "request_utc", "response_utc",
            "http_status", "response_bytes", "n_records", "timeline_total", "outcome", "retry_after", "error"]
    with open(out / "RECOVERY_LOG.csv", "x", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({**r, "params": json.dumps(r["params"], ensure_ascii=False)})
    counts = {}
    for r in rows:
        counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
    summary = {"task": "V2-P1-T1.1", "attempted": sum(1 for r in rows if r["outcome"] != "NOT_ATTEMPTED"),
               "outcomes": counts, "stop_reason": stop_reason, "gap_seconds": GAP_SECONDS, "finished_utc": utc()}
    (out / "RECOVERY_SUMMARY.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
