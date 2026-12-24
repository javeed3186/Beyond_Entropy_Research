"""Run A text-quality review: recommendation-free evidence document with the complete text of each item.
Usage: python scripts/phase2_runA_tq_evidence.py NAME ITEM [ITEM ...]
Output (never overwritten): reports/Phase2/run_A_review_evidence/TQ_<NAME>_EVIDENCE.html
"""
import hashlib, html, re, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
name, items = sys.argv[1], sys.argv[2:]
out = R / f"reports/Phase2/run_A_review_evidence/TQ_{name}_EVIDENCE.html"
if out.exists(): sys.exit(f"Refusing to overwrite {out}")
SRC = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith("3f9c81f001a689dc")
src = pd.read_csv(SRC, dtype=str, low_memory=False).set_index("record_id")
txt = pd.read_csv(R / "data/processed/pilot_text_dataset_review_ready.csv", dtype=str, low_memory=False).drop_duplicates("url").set_index("url")
tq = pd.read_excel(R / "phase2_v1/02_finalization/run_A_01/review_packets/02_TEXT_QUALITY_REVIEW.xlsx", sheet_name="Review", dtype=str).set_index("item_id")
CSS = (":root{--bg:#fff;--fg:#1b1b1b;--mut:#5b5b5b;--line:#d0d0d0;--card:#fafafa}@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#e8e8e8;--mut:#a8a8a8;--line:#3a3a3a;--card:#1e1e1e}}"
       "body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,Segoe UI,Arial,sans-serif;margin:0 auto;max-width:1100px;padding:16px}"
       "h2{border-bottom:2px solid var(--line);margin-top:36px}table{border-collapse:collapse;width:100%;font-size:13px}th,td{border:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}"
       "td.u{word-break:break-all}.txt{white-space:pre-wrap;border:1px solid var(--line);padding:10px;background:var(--card)}.mut{color:var(--mut)}")
H = [f"<h1>Run A text-quality evidence — {name}</h1><p class='mut'>Recommendation-free. Complete extracted text of each item, identical to the review packet. Codes: ACCEPTABLE_TEXT, SHORT_TEXT, PAYWALL_OR_TEASER, LIVEBLOG_OR_ROUNDUP, BOILERPLATE_CONTAMINATION, CORRUPTED_TEXT, UNRESOLVED.</p>"]
for it in items:
    ids = tq.at[it, "record_ids"].split(";"); body = str(txt.at[src.at[ids[0], "url"], "text"])
    assert body == tq.at[it, "full_text"], f"{it}: packet text differs from source"
    rows = "".join(f"<tr><td>{i}</td><td>{html.escape(src.at[i,'domain'])}</td><td>{html.escape(src.at[i,'event_id'])}</td><td>{html.escape(str(txt.at[src.at[i,'url'],'date']))}</td><td>{html.escape(src.at[i,'title'])}</td><td class='u'>{html.escape(src.at[i,'url'])}</td></tr>" for i in ids)
    H.append(f"<h2 id='{it}'>{it} — {len(body.split()):,} words</h2><table><tr><th>record</th><th>outlet</th><th>event</th><th>date</th><th>headline</th><th>URL</th></tr>{rows}</table><div class='txt'>{html.escape(body)}</div>")
out.write_text(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>TQ {name} evidence</title><style>{CSS}</style></head><body>{''.join(H)}</body></html>", encoding="utf-8")
print("written", out.relative_to(R).as_posix(), "| items:", items)
