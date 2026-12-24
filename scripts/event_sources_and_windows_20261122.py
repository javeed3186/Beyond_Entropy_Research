"""Task 5A: collection source and date window per event, from existing files only (read-only).
Run from the repository root: python -I -B scripts/event_sources_and_windows_20261122.py OUT_CSV
Window rule as implemented in collect_gdelt.py (start = anchor_date, end = anchor_date + 7 days, lines 98-108) and
collect_mediacloud.py build_date_window() (anchor to anchor + 7 days). Source per record = URL found in the raw GDELT
file of its event (data/raw/online/<E>_gdelt.json) and/or the raw Media Cloud file (data/raw/online/mediacloud/<E>_mediacloud.csv)."""
import glob, json, os, sys
from pathlib import Path
import pandas as pd

OUT = Path(sys.argv[1])
if OUT.exists():
    sys.exit("REFUSING: output exists")
ev = pd.read_csv("event_list.csv", dtype=str)
df = pd.read_csv("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", dtype=str, keep_default_na=False, low_memory=False)
tx = pd.read_csv("data/processed/pilot_text_dataset_review_ready.csv", dtype=str, keep_default_na=False)[["url", "date"]]
df = df.merge(tx, on="url", how="left")
src = pd.read_csv("data/processed/source_comparison/event_summary.csv", dtype=str, keep_default_na=False).set_index("event_id")
rows = []
for _, e in ev.iterrows():
    eid = e.event_id
    a = pd.to_datetime(e.anchor_date, format="%d-%m-%Y")
    g = df[df.event_id == eid]
    gp = f"data/raw/online/{eid}_gdelt.json"; mp = f"data/raw/online/mediacloud/{eid}_mediacloud.csv"
    gurls = set()
    if os.path.exists(gp):
        j = json.load(open(gp, encoding="utf-8")); gurls = {x.get("url") for x in j.get("articles", [])}
    murls = set(pd.read_csv(mp, dtype=str, keep_default_na=False).get("url", pd.Series(dtype=str))) if os.path.exists(mp) else set()
    d = pd.to_datetime(g["date"], errors="coerce", utc=True)
    rows.append({"event_id": eid, "event_name": e.event_name, "anchor_date": a.date().isoformat(),
                 "collection_window_rule": "anchor_date to anchor_date + 7 days (collect_gdelt.py; collect_mediacloud.py build_date_window)",
                 "window_start": a.date().isoformat(), "window_end": (a + pd.Timedelta(days=7)).date().isoformat(),
                 "gdelt_query": e.gdelt_query, "records_in_final_dataset": len(g),
                 "records_url_in_raw_GDELT": int(g.url.isin(gurls).sum()), "records_url_in_raw_MediaCloud": int(g.url.isin(murls).sum()),
                 "records_in_neither_raw_file": int((~g.url.isin(gurls | murls)).sum()),
                 "observed_record_dates_min_utc": d.min().isoformat() if len(g) else "", "observed_record_dates_max_utc": d.max().isoformat() if len(g) else "",
                 "all_record_dates_within_window": bool(len(g) and d.min() >= a.tz_localize("UTC") and d.max() <= (a + pd.Timedelta(days=7)).tz_localize("UTC")) if len(g) else "",
                 "raw_GDELT_file_present": os.path.exists(gp), "raw_MediaCloud_file_present": os.path.exists(mp),
                 "source_comparison_collection_status": src.at[eid, "collection_status"] if eid in src.index else "",
                 "evidence_files": f"event_list.csv; {gp if os.path.exists(gp) else '(no GDELT file)'}; {mp if os.path.exists(mp) else '(no MC file)'}; "
                                   "data/processed/pilot_text_dataset_review_ready.csv (date); data/processed/source_comparison/event_summary.csv"})
pd.DataFrame(rows).to_csv(OUT, index=False)
print(pd.DataFrame(rows)[["event_id", "records_in_final_dataset", "records_url_in_raw_GDELT", "records_url_in_raw_MediaCloud", "window_start", "window_end",
                          "observed_record_dates_min_utc", "observed_record_dates_max_utc", "all_record_dates_within_window", "source_comparison_collection_status"]].to_string(index=False))
