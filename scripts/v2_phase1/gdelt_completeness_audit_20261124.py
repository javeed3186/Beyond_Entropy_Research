"""V2-P1-T1 — GDELT retrieval-completeness audit of the Version 1 queries, plus a day-sliced re-collection pilot.

Usage (repository root):  python -I -B scripts/v2_phase1/gdelt_completeness_audit_20261124.py <NEW_RAW_DIR>

Read-only with respect to Version 1. It writes only into NEW_RAW_DIR (raw API responses, unchanged) and prints a summary.

A. For every event in event_list.csv (the same query, and the same window anchor → anchor + 7 days as collect_gdelt.py):
   GDELT DOC 2.0 API mode=TimelineVolRaw, giving the number of matching articles per time step. Two variants:
   (1) the query exactly as in V1; (2) the query + `sourcelang:english`.
   The summed counts estimate how many articles matched, to compare with the V1 retrieved counts
   (artlist, maxrecords 20 or 200).
B. Re-collection pilot for one capped event (E002, 200/200 retrieved in V1): seven one-day artlist requests with
   maxrecords=250 (the API maximum). This measures whether day slicing retrieves more unique URLs than the single V1
   request, and whether any day still hits the cap. Only URL metadata are returned (no article text is fetched).
Spacing: 30 s between requests (as the V1 collector); up to 2 retries on HTTP 429.
"""
import csv
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests

API = "https://api.gdeltproject.org/api/v2/doc/doc"
HEADERS = {"User-Agent": "Mozilla/5.0 (research-audit/1.0)"}
SPACING, RETRIES = 30, 2


def call(params, out_file, log):
    for attempt in range(RETRIES + 1):
        t0 = datetime.utcnow().isoformat(timespec="seconds")
        try:
            r = requests.get(API, params=params, headers=HEADERS, timeout=60)
            status, text = r.status_code, r.text
        except Exception as e:  # network error is recorded, not hidden
            status, text = -1, f"EXCEPTION {e!r}"
        log.append({"utc": t0, "file": out_file.name, "params": params, "status": status, "attempt": attempt,
                    "bytes": len(text)})
        if status == 429 and attempt < RETRIES:
            time.sleep(SPACING * 2)
            continue
        break
    with open(out_file, "x", encoding="utf-8") as fh:
        fh.write(text)
    time.sleep(SPACING)
    return status, text


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    events = list(csv.DictReader(open("event_list.csv", encoding="utf-8-sig")))
    log = []
    for e in events:
        a = datetime.strptime(e["anchor_date"], "%d-%m-%Y")
        s, t = a.strftime("%Y%m%d000000"), (a + timedelta(days=7)).strftime("%Y%m%d000000")
        for tag, q in (("v1query", e["gdelt_query"]), ("english", e["gdelt_query"] + " sourcelang:english")):
            call({"query": q, "mode": "TimelineVolRaw", "format": "json", "startdatetime": s, "enddatetime": t},
                 out / f"A_{e['event_id']}_{tag}_timelinevolraw.json", log)
    e2 = next(e for e in events if e["event_id"] == "E002")
    a = datetime.strptime(e2["anchor_date"], "%d-%m-%Y")
    for d in range(7):
        s, t = (a + timedelta(days=d)).strftime("%Y%m%d000000"), (a + timedelta(days=d + 1)).strftime("%Y%m%d000000")
        call({"query": e2["gdelt_query"], "mode": "artlist", "format": "json", "maxrecords": 250,
              "startdatetime": s, "enddatetime": t}, out / f"B_E002_day{d}_artlist.json", log)
    (out / "REQUEST_LOG.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
    print("done", len(log), "requests;", sum(1 for x in log if x["status"] == 200), "HTTP 200")


if __name__ == "__main__":
    main()
