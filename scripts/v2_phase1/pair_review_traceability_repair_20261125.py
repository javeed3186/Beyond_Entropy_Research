"""Command 10B: add article_id_a / article_id_b to the existing 80-pair review sheet (CSV + XLSX). 2026-11-25.

Authoritative mapping WITHOUT opening the decision key and WITHOUT re-running MinHash/LSH or redrawing the sample:
the selection in neardup_review_sheet_20261125.py is a deterministic function of NEAR_DUP_CANDIDATES_ALL.csv (seed =
int(sha256(file)[:16], 16)). This script replays that selection in memory and accepts the mapping only if
  (1) the replayed review sheet is byte-identical to the existing PAIR_REVIEW_SHEET.csv (recorded SHA-256), and
  (2) the replayed key is byte-identical to the recorded SHA-256 of the key file (the key file itself is never read).
Nothing is written unless both hold, the existing workbook's label/notes/reviewer fields are blank, and backups exist.

Run (.venv, needs openpyxl):  .venv/Scripts/python.exe -I -B scripts/v2_phase1/pair_review_traceability_repair_20261125.py [--apply]
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

REPO = Path(__file__).resolve().parents[2]
D = REPO / "data" / "processed" / "v2_phase1_dedup_review_20261125"
TABLES = REPO / "data" / "processed" / "v2_phase1_collection_20261124" / "tables"
SNAPS = TABLES.parent / "text_snapshots.jsonl"
BACKUP = REPO / "data" / "processed" / "_backups" / "pair_review_traceability_20261125"
SHEET, XLSX, CAND = D / "PAIR_REVIEW_SHEET.csv", D / "PAIR_REVIEW_SHEET.xlsx", D / "NEAR_DUP_CANDIDATES_ALL.csv"
KEY_NAME = "PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv"  # never opened by this script
TARGET, PER_BAND = 80, 10
FORBIDDEN = ("outlet", "domain", "url", "date", "similarity", "containment", "band", "cluster", "pair_id",
             "retrieval", "capture", "source_method", "minhash")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def csv_bytes(fields, rows) -> bytes:
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8")  # utf-8-sig, as the generator wrote


def replay(summary):
    cand_bytes = CAND.read_bytes()
    assert sha(cand_bytes) == summary["candidate_file_sha256"], "candidate file changed"
    rows = list(csv.DictReader(io.StringIO(cand_bytes.decode("utf-8-sig"), newline="")))
    for r in rows:
        r["band_i"] = int(r["band"])
    seed = int(sha(cand_bytes)[:16], 16)
    assert seed == summary["seed"]
    rng = random.Random(seed)
    by_band = defaultdict(list)
    for r in rows:
        by_band[r["band_i"]].append(r)
    chosen = []
    for band in range(9, 1, -1):
        pool = sorted(by_band[band], key=lambda r: r["pair_id"])
        chosen += rng.sample(pool, min(PER_BAND, len(pool)))
    for band in (1, 0):
        need = TARGET - len(chosen)
        if need <= 0:
            break
        pool = sorted(by_band[band], key=lambda r: r["pair_id"])
        chosen += rng.sample(pool, min(need, len(pool)))
    rng.shuffle(chosen)
    return chosen


def main(apply: bool):
    summary = json.loads((D / "NEAR_DUP_RUN_SUMMARY.json").read_text(encoding="utf-8"))
    sheet_bytes = SHEET.read_bytes()
    assert sha(sheet_bytes) == summary["PAIR_REVIEW_SHEET.csv_sha256"], "review CSV changed since generation"
    sheet = list(csv.DictReader(io.StringIO(sheet_bytes.decode("utf-8-sig"), newline="")))
    fields = list(sheet[0])
    chosen = replay(summary)
    snap = {}
    with SNAPS.open(encoding="utf-8") as fh:
        for line in fh:
            s = json.loads(line)
            snap[s["article_id"]] = s
    # replay sheet + key exactly as the generator built them
    re_sheet, re_key = [], []
    for i, r in enumerate(chosen, start=1):
        rid = f"PR-{i:03d}"
        sa, sb = snap[r["article_a"]], snap[r["article_b"]]
        re_sheet.append({"review_id": rid, "event_a": r["events_a"], "event_b": r["events_b"],
                         "headline_a": sa.get("headline", ""), "headline_b": sb.get("headline", ""),
                         "words_a": sa.get("n_words", ""), "words_b": sb.get("n_words", ""),
                         "text_a": sa["body"][:30000], "text_b": sb["body"][:30000],
                         "label": "", "notes": "", "reviewer": "", "reviewed_utc": ""})
        re_key.append({"review_id": rid, "pair_id": r["pair_id"], "article_a": r["article_a"],
                       "article_b": r["article_b"], "members_a": r["members_a"], "members_b": r["members_b"],
                       "similarity": r["similarity"], "containment": r["containment"], "band": r["band"],
                       "same_event": r["same_event"]})
    sheet_match = sha(csv_bytes(list(re_sheet[0]), re_sheet)) == summary["PAIR_REVIEW_SHEET.csv_sha256"]
    key_match = sha(csv_bytes(list(re_key[0]), re_key)) == summary[KEY_NAME + "_sha256"]
    if not (sheet_match and key_match):
        raise SystemExit(f"ABORT: replay not byte-identical (sheet {sheet_match}, key {key_match}); nothing written")
    ids = {k["review_id"]: (k["article_a"], k["article_b"]) for k in re_key}
    del re_key  # similarity values are not used or written anywhere

    # existing workbook must be unlabelled and agree with the CSV
    wb = load_workbook(XLSX)
    ws = wb["Pairs"]
    head = [c.value for c in ws[1]]
    xrows = [dict(zip(head, [("" if v is None else str(v)) for v in row]))
             for row in ws.iter_rows(min_row=2, values_only=True)]
    assert head == fields and len(xrows) == len(sheet) == 80
    for x, c in zip(xrows, sheet):
        assert x["review_id"] == c["review_id"] and x["text_a"] == c["text_a"] and x["text_b"] == c["text_b"]
        assert not (x["label"] or x["notes"] or x["reviewer"] or x["reviewed_utc"]), "workbook already has labels"

    new_fields = ["review_id", "article_id_a", "article_id_b"] + fields[1:]
    new_rows = [{"review_id": r["review_id"], "article_id_a": ids[r["review_id"]][0],
                 "article_id_b": ids[r["review_id"]][1], **{f: r[f] for f in fields[1:]}} for r in sheet]
    print(json.dumps({"pairs": len(new_rows), "replay_sheet_identical": sheet_match,
                      "replay_key_hash_identical": key_match, "apply": apply}, indent=2))
    if not apply:
        return
    BACKUP.mkdir(parents=True, exist_ok=False)
    for p in (SHEET, XLSX):
        shutil.copy2(p, BACKUP / p.name)
    (BACKUP / "BACKUP_SHA256.txt").write_text("".join(f"{sha((BACKUP / p.name).read_bytes())}  {p.name}\n"
                                                    for p in (SHEET, XLSX)), encoding="utf-8")
    SHEET.write_bytes(csv_bytes(new_fields, new_rows))
    # workbook: insert the two columns after review_id; instructions sheet and label validation preserved
    ws.insert_cols(2, amount=2)
    ws.cell(1, 2, "article_id_a")
    ws.cell(1, 3, "article_id_b")
    for i, r in enumerate(new_rows, start=2):
        ws.cell(i, 2, r["article_id_a"])
        ws.cell(i, 3, r["article_id_b"])
    ws.cell(1, 2).font = ws.cell(1, 1).font.copy()
    ws.cell(1, 3).font = ws.cell(1, 1).font.copy()
    ws.column_dimensions["B"].width = ws.column_dimensions["C"].width = 22
    label_col = ws.cell(1, new_fields.index("label") + 1).column_letter
    for dv in ws.data_validations.dataValidation:  # move the label drop-down with its column
        dv.sqref = f"{label_col}2:{label_col}{len(new_rows) + 1}"
    wb.save(XLSX)
    print("written")


if __name__ == "__main__":
    main(apply="--apply" in sys.argv[1:])
