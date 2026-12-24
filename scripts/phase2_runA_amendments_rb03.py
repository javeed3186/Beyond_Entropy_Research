"""Run A amendment for RB-03 (research team decision 2026-11-21).

Run A outputs are NOT modified (they are hash-verified by Run C). This script writes an amendments layer
(never overwritten) in phase2_v1/06_run_A_amendments/:
  RUN_A_AMENDMENTS.csv                         register of amendments to Run A outputs
  sampling_frame_PROVISIONAL_AMENDED.csv       Run A provisional frame with the amendments applied
  03b_EVENT_RELEVANCE_REVIEW_ADDENDUM.xlsx     new event-relevance item E029 (records 746;748, one unit)
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
RA = R / "phase2_v1/02_finalization/run_A_01"
OUT = R / "phase2_v1/06_run_A_amendments"
FILES = {"reg": OUT / "RUN_A_AMENDMENTS.csv", "frame": OUT / "sampling_frame_PROVISIONAL_AMENDED.csv",
         "er": OUT / "03b_EVENT_RELEVANCE_REVIEW_ADDENDUM.xlsx"}
for p in FILES.values():
    if p.exists():
        sys.exit(f"Refusing to overwrite {p}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


FRAME = RA / "sampling/sampling_frame_PROVISIONAL.csv"
ERP = RA / "review_packets/03_EVENT_RELEVANCE_REVIEW.xlsx"
frame_sha, er_sha = sha(FRAME), sha(ERP)
UNIT, RECS = "U_0d7be1a3c797", ["746", "748"]

src = pd.read_csv(R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", dtype=str,
                  low_memory=False).set_index("record_id")
txt = pd.read_csv(R / "data/processed/pilot_text_dataset_review_ready.csv", dtype=str, low_memory=False)
txt = txt.drop_duplicates("url").set_index("url")
ev = pd.read_csv(R / "event_list.csv", dtype=str).set_index("event_id")
bodies = {r: str(txt.at[src.at[r, "url"], "text"]) for r in RECS}
assert bodies["746"] == bodies["748"], "746/748 bodies are not identical"
assert src.at["746", "title"].strip() == src.at["748", "title"].strip()

frame = pd.read_csv(FRAME, dtype=str, keep_default_na=False)
m = frame.canonical_unit_id == UNIT
assert m.sum() == 1 and set(frame.loc[m, "record_ids"].iloc[0].split(";")) == set(RECS)
before = frame.loc[m, ["sampling_eligibility", "exploratory_set"]].iloc[0].to_dict()
frame.loc[m, "sampling_eligibility"] = "REVIEW_PENDING_NOT_YET_ELIGIBLE"
frame.loc[m, "exploratory_set"] = ""
frame.loc[m, "anchor_example_eligible"] = "False"
frame.loc[m, "sampling_notes"] = (frame.loc[m, "sampling_notes"] + " | " if frame.loc[m, "sampling_notes"].iloc[0] else "") + \
    "RB-03 2026-11-21: event relevance pending (Run A item E029); removed from provisional RELIABILITY set"
assert (frame.drop(index=frame.index[m]).values == pd.read_csv(FRAME, dtype=str, keep_default_na=False)
        .drop(index=frame.index[m]).values).all(), "unintended frame change"

reg = pd.DataFrame([
    {"amendment_id": "AMD-001", "decision_id": "RB-03", "date": "2026-11-21", "target_file": FRAME.relative_to(R).as_posix(),
     "target_file_sha256": frame_sha, "unit_or_item": UNIT, "records": ";".join(RECS),
     "change": f"sampling_eligibility {before['sampling_eligibility']} -> REVIEW_PENDING_NOT_YET_ELIGIBLE; "
               f"exploratory_set {before['exploratory_set']} -> (none)",
     "reason": "Identical-content unit with conflicting v0 eligibility (746 excluded, 748 eligible); event relevance to be "
               "decided once for the unit by the standard Run A event-relevance review",
     "applied_in": FILES["frame"].relative_to(R).as_posix()},
    {"amendment_id": "AMD-002", "decision_id": "RB-03", "date": "2026-11-21", "target_file": ERP.relative_to(R).as_posix(),
     "target_file_sha256": er_sha, "unit_or_item": "E029", "records": ";".join(RECS),
     "change": "New event-relevance review item E029 (one unit; both records decided together)",
     "reason": "Same standard as the other event-relevance items; review is not fully blind (content summarised during "
               "RB-03)", "applied_in": FILES["er"].relative_to(R).as_posix()},
])

ins = pd.read_excel(ERP, sheet_name="Instructions", dtype=str)
ins = pd.concat([ins, pd.DataFrame([
    {"Topic": "Addendum", "Guidance": "This addendum adds item E029 under research-team decision RB-03 (2026-11-21). "
                                      "Use the same codes and standard as items E001–E028."},
    {"Topic": "Unit", "Guidance": "Records 746 and 748 have identical headline and body; decide once for both."},
    {"Topic": "Blindness limitation", "Guidance": "Not fully blind: this item's content was summarised during decision "
                                                  "RB-03 before review."}])], ignore_index=True)
e = ev.loc["E009"]
item = pd.DataFrame([{"item_id": "E029", "record_ids": "746;748", "assigned_event_id": "E009",
                      "assigned_event_name": e.event_name, "assigned_event_anchor_date": e.anchor_date,
                      "headline": src.at["748", "title"], "full_text": bodies["748"],
                      "relevance_decision": "", "rationale": "", "completed": "NO"}])
cols = list(pd.read_excel(ERP, sheet_name="Review", dtype=str).columns)
assert list(item.columns) == cols, "addendum columns differ from the original packet"

OUT.mkdir(parents=True, exist_ok=True)
with open(FILES["reg"], "x", encoding="utf-8", newline="") as fh:
    reg.to_csv(fh, index=False)
with open(FILES["frame"], "x", encoding="utf-8", newline="") as fh:
    frame.to_csv(fh, index=False)
with pd.ExcelWriter(FILES["er"], engine="openpyxl", mode="w") as xw:
    ins.to_excel(xw, sheet_name="Instructions", index=False)
    item.to_excel(xw, sheet_name="Review", index=False)
assert sha(FRAME) == frame_sha and sha(ERP) == er_sha, "Run A source files changed"
print("Run A source files unchanged; amendments written:", *[p.relative_to(R).as_posix() for p in FILES.values()], sep="\n  ")
print("unit", UNIT, before, "-> REVIEW_PENDING_NOT_YET_ELIGIBLE")
print("frame eligibility counts:", frame.sampling_eligibility.value_counts().to_dict())
print("frame exploratory_set counts:", frame.exploratory_set.value_counts().to_dict())
