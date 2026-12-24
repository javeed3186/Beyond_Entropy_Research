"""Calibration Round 1 — A3/A4 independence reassessment (read-only comparison, 2026-11-23).

Usage (repository root):  python -I -B scripts/phase2_cal1_independence_reassessment_20261123.py <NEW_OUTPUT_DIR>

Compares, matched by item_id (never by row order):
  A3            returned_ORIGINAL/A3/CALIBRATION_1_A3_ANNOTATION_WORKBOOK_draft-0.5.xlsx       (manifest 1bf9b780…)
  A4_current    returned_ORIGINAL/A4/CALIBRATION_1_A4_ANNOTATION_WORKBOOK_draft-0.5-completed.xlsx (d312bc26…)
  A4_packet     A4/CALIBRATION_1_A4_ANNOTATION_WORKBOOK_draft-0.5.xlsx                          (01a43a3f…)
  A4_bbf6b156   the original preserved A4 return. The workbook itself no longer exists in the repository; its
                content is taken from the provisional intake/long/sidecar CSVs that were generated from it
                (analysis_PROVISIONAL_20261123/long/*A4*; every sidecar row carries workbook_sha256 bbf6b156…).
Every workbook is hashed before and after reading; the run stops if any hash changes. Nothing is modified.
Person-name metadata fields are not copied (only whether they are present).
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

B = Path("phase2_v1/09_calibration_round1")
WB = {"A3": B / "returned_ORIGINAL/A3/CALIBRATION_1_A3_ANNOTATION_WORKBOOK_draft-0.5.xlsx",
      "A4_current": B / "returned_ORIGINAL/A4/CALIBRATION_1_A4_ANNOTATION_WORKBOOK_draft-0.5-completed.xlsx",
      "A4_packet": B / "A4/CALIBRATION_1_A4_ANNOTATION_WORKBOOK_draft-0.5.xlsx"}
SIDE = B / "analysis_PROVISIONAL_20261123/long/CALIBRATION_1_A4_sidecar_PROVISIONAL.csv"
LONG = B / "analysis_PROVISIONAL_20261123/long/CALIBRATION_1_A4_long_PROVISIONAL.csv"
SCORES = ["S_head", "S_body", "D", "F1", "F2", "F3", "F4", "F5"]
QUOTE = ["S_head_quote_affected", "S_body_quote_affected"]
EVID = ["S_head_evidence", "S_body_evidence", "D_evidence", "F2_evidence", "F3_evidence", "F4_evidence"]
FREE = ["F1_rationale", "F5_rationale", "rationale", "notes"]
OTHER = ["insufficient_evidence_codes", "minutes", "headline", "body"]
FIELDS = SCORES + QUOTE + EVID + FREE + OTHER


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(v):
    if v is None:
        return None
    if isinstance(v, str):
        v = " ".join(v.split())
        return v or None
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return v


def load_wb(p):
    h = sha(p)
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    rows = list(wb["Items"].iter_rows(values_only=True))
    hdr = list(rows[0])
    d = {}
    for r in rows[1:]:
        rec = dict(zip(hdr, r))
        if rec.get("item_id") is None:
            continue
        if rec["item_id"] in d:
            sys.exit(f"duplicate item_id {rec['item_id']} in {p}")
        d[rec["item_id"]] = {f: norm(rec.get(f)) for f in FIELDS}
    pr = wb.properties
    meta = {"sha256": h, "items": len(d), "header": hdr,
            "core_created": str(pr.created), "core_modified": str(pr.modified),
            "creator_field_present": pr.creator is not None,
            "lastModifiedBy_field_present": pr.lastModifiedBy is not None}
    wb.close()
    if sha(p) != h:
        sys.exit(f"STOP: {p} changed while being read")
    return d, meta


def load_bbf6():
    side = {r["item_id"]: r for r in csv.DictReader(open(SIDE, encoding="utf-8", newline=""))}
    if len(side) != 40 or not all(r["workbook_sha256"].startswith("bbf6b156") for r in side.values()):
        sys.exit("sidecar does not describe the bbf6b156 workbook")
    u2i = {r["canonical_unit_id"]: k for k, r in side.items()}
    d = {k: {"minutes": norm(int(r["minutes"])), "rationale": norm(r["rationale_field_full"])} for k, r in side.items()}
    for r in csv.DictReader(open(LONG, encoding="utf-8", newline="")):
        it = d[u2i[r["canonical_unit_id"]]]
        con = r["construct"]
        it[con] = norm(int(r["value"])) if r["value"] != "" else None
        it["notes"] = norm(r["notes"])
        if con in ("S_head", "S_body"):
            it[con + "_quote_affected"] = norm(r["quote_affected"])
    return d, {"source": [str(SIDE), str(LONG)], "sha256_of_workbook_described": "bbf6b156df1319abcec35805c833dec1ef759fc9e4b05feb42a510e4e54520e7",
               "fields_available": sorted({f for v in d.values() for f in v})}


def compare(A, Bd, fields):
    common = sorted(set(A) & set(Bd))
    out = {"items_a": len(A), "items_b": len(Bd), "only_a": sorted(set(A) - set(Bd)),
           "only_b": sorted(set(Bd) - set(A)), "fields": {}}
    for f in fields:
        s = {"equal_nonblank": 0, "differ": 0, "both_blank": 0, "blank_a_only": 0, "blank_b_only": 0, "differing_items": []}
        for i in common:
            x, y = A[i].get(f), Bd[i].get(f)
            if x is None and y is None:
                s["both_blank"] += 1
            elif x == y:
                s["equal_nonblank"] += 1
            else:
                s["differ"] += 1
                s["differing_items"].append(i)
                if x is None:
                    s["blank_a_only"] += 1
                if y is None:
                    s["blank_b_only"] += 1
        out["fields"][f] = s
    sc = [f for f in SCORES if f in fields]
    out["items_all_scores_equal"] = sum(all(A[i].get(f) == Bd[i].get(f) for f in sc) for i in common)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    data, meta = {}, {}
    for k, p in WB.items():
        data[k], meta[k] = load_wb(p)
    data["A4_bbf6b156"], meta["A4_bbf6b156"] = load_bbf6()
    bf = meta["A4_bbf6b156"]["fields_available"]
    pairs = [("A3", "A4_current", FIELDS), ("A3", "A4_bbf6b156", bf), ("A4_current", "A4_bbf6b156", bf),
             ("A3", "A4_packet", FIELDS), ("A4_packet", "A4_bbf6b156", bf), ("A4_current", "A4_packet", FIELDS)]
    res = {f"{a}__vs__{b}": compare(data[a], data[b], fl) for a, b, fl in pairs}
    summary = {"tool": Path(__file__).name, "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "inputs": {k: {kk: vv for kk, vv in v.items() if kk != "header"} for k, v in meta.items()},
               "headers_equal": len({tuple(meta[k]["header"]) for k in WB}) == 1, "comparisons": res}
    with open(out / "COMPARISON.json", "x", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, default=str)
    items = sorted(data["A3"])
    with open(out / "ITEM_LEVEL_A3_vs_A4_current.csv", "x", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item_id"] + [f"{f}_A3" for f in SCORES] + [f"{f}_A4_current" for f in SCORES]
                   + ["minutes_A3", "minutes_A4_current", "minutes_A4_bbf6b156", "rationale_equal_A3", "notes_equal_A3",
                      "evidence_cells_equal_A3"])
        for i in items:
            a, c, o = data["A3"][i], data["A4_current"][i], data["A4_bbf6b156"][i]
            ev = sum(a[f] == c[f] for f in EVID if a[f] is not None or c[f] is not None)
            evn = sum(1 for f in EVID if a[f] is not None or c[f] is not None)
            w.writerow([i] + [a[f] for f in SCORES] + [c[f] for f in SCORES]
                       + [a["minutes"], c["minutes"], o["minutes"], a["rationale"] == c["rationale"],
                          a["notes"] == c["notes"], f"{ev}/{evn}"])
    for k, v in res.items():
        fl = v["fields"]
        print(f"{k}: items {v['items_a']}/{v['items_b']}, all-score-equal items {v['items_all_scores_equal']}; "
              + ", ".join(f"{f} eq{fl[f]['equal_nonblank']}/diff{fl[f]['differ']}"
                          for f in ("minutes", "rationale", "notes") if f in fl))
    print("written:", out)


if __name__ == "__main__":
    main()
