"""V2-P1-T1 summary: compare GDELT matched volume with Version 1 retrieved records; summarise the day-sliced pilot.

Usage (repository root):
  python -I -B scripts/v2_phase1/gdelt_completeness_summary_20261124.py <RAW_DIR> <NEW_OUT_DIR>
Reads RAW_DIR (from gdelt_completeness_audit_20261124.py), data/raw/online/*_gdelt.json (V1, read only) and
event_list.csv. Writes only into NEW_OUT_DIR.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path


def timeline_total(path):
    txt = Path(path).read_text(encoding="utf-8")
    try:
        d = json.loads(txt)
    except Exception:
        return None, f"not JSON: {txt[:120]!r}"
    tl = d.get("timeline") or []
    if not tl:
        return 0, "empty timeline"
    vals = [p.get("value", 0) for s in tl for p in s.get("data", [])]
    return int(sum(vals)), f"{len(vals)} time steps"


def artlist_urls(path):
    txt = Path(path).read_text(encoding="utf-8")
    try:
        d = json.loads(txt)
    except Exception:
        return None, f"not JSON: {txt[:120]!r}"
    return [a.get("url") for a in (d.get("articles") or [])], "ok"


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=False)
    events = list(csv.DictReader(open("event_list.csv", encoding="utf-8-sig")))
    rows = []
    for e in events:
        eid = e["event_id"]
        v1f = Path(f"data/raw/online/{eid}_gdelt.json")
        v1n = None
        if v1f.exists():
            d = json.load(open(v1f, encoding="utf-8"))
            v1n = len(d.get("articles") or []) if isinstance(d, dict) else len(d)
        tot, note = timeline_total(raw / f"A_{eid}_v1query_timelinevolraw.json")
        eng, note_e = timeline_total(raw / f"A_{eid}_english_timelinevolraw.json")
        rows.append({"event_id": eid, "event_name": e["event_name"], "v1_raw_retrieved": v1n,
                     "v1_hit_cap": v1n in (20, 200) if v1n is not None else None,
                     "gdelt_matched_all_languages": tot, "gdelt_matched_english": eng,
                     "v1_share_of_english_matched": (round(v1n / eng, 3) if v1n and eng else None),
                     "note_all": note, "note_english": note_e})
    with open(out / "T1_A_matched_volume_vs_v1.csv", "x", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    v1urls = set(a.get("url") for a in json.load(open("data/raw/online/E002_gdelt.json", encoding="utf-8")).get("articles", []))
    days, allurls = [], set()
    for d in range(7):
        urls, note = artlist_urls(raw / f"B_E002_day{d}_artlist.json")
        n = len(urls) if urls is not None else None
        days.append({"day": d, "returned": n, "hit_250_cap": n == 250 if n is not None else None, "note": note})
        allurls |= set(urls or [])
    b = {"v1_urls": len(v1urls), "day_sliced_unique_urls": len(allurls), "overlap_with_v1": len(v1urls & allurls),
         "v1_not_in_day_sliced": len(v1urls - allurls), "new_vs_v1": len(allurls - v1urls), "days": days}
    (out / "T1_B_E002_day_sliced_pilot.json").write_text(json.dumps(b, indent=1), encoding="utf-8")
    (out / "T1_INPUT_HASHES.json").write_text(json.dumps(
        {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(raw.iterdir())}, indent=1), encoding="utf-8")
    for r in rows:
        print(r["event_id"], r["v1_raw_retrieved"], r["gdelt_matched_all_languages"], r["gdelt_matched_english"],
              r["v1_share_of_english_matched"], r["note_english"])
    print(json.dumps({k: v for k, v in b.items() if k != "days"}), [x["returned"] for x in days])


if __name__ == "__main__":
    main()
