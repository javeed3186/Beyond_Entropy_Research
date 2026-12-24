"""SYNTHETIC test fixtures for the draft-0.5 tools. Everything produced here is invented test data:
IDs start with SYNTH_, texts say SYNTHETIC TEST ARTICLE, and no row may ever be treated as real data.

make_frame_and_dataset(dir, n_units)  -> (frame_csv, dataset_csv), both made read-only (chmod a-w)
fill_workbook(issued, out, annotator_profile, seed) -> writes a synthetic "returned" workbook (new file)
"""
from __future__ import annotations

import csv
import io
import os
import random
import stat
from pathlib import Path

import openpyxl

CONSTRUCTS = ["S_head", "S_body", "D", "F1", "F2", "F3", "F4", "F5"]
SCALES = {"S_head": 2, "S_body": 4, "D": 2, "F1": 1, "F2": 1, "F3": 1, "F4": 1, "F5": 2}
FRAME_HEADER = ["canonical_unit_id", "record_ids", "representative_record_id", "event_id", "unit_n_records",
                "sampling_eligibility", "exploratory_set", "status"]
# the synthetic dataset deliberately carries a fake AI-label column to prove the builder never reads it
DATASET_HEADER = ["record_id", "event_id", "title", "domain", "url", "ai_provisional_S", "full_article_text"]


def _ro(p):
    os.chmod(p, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)


def make_frame_and_dataset(d, n_units=12, sets=("CALIBRATION",), extra_rows=True, ineligible_in_set=False,
                           leak_unit_id=False):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    frame, data = [], []
    rid = 1000
    for i in range(n_units):
        u = f"SYNTH_U{i:03d}"
        recs = [str(rid + k) for k in range(1 + (i % 3 == 0))]
        rid += len(recs)
        ev = f"SYNTH_E{i % 3}"
        frame.append([u, ";".join(recs), recs[0], ev, len(recs), "ELIGIBLE", sets[i % len(sets)],
                      "SYNTHETIC TEST DATA - NOT REAL"])
        for k, r in enumerate(recs):
            body = (f"SYNTHETIC TEST ARTICLE {u if leak_unit_id else i} copy {k}. This invented paragraph exists only to test the "
                    f"annotation tools. Officials said the synthetic river rose by {i + 2} metres. "
                    f"A second invented paragraph adds detail number {i}.")
            data.append([r, ev, f"Synthetic headline {i}: river rises {i + 2} metres | Synthnews",
                         "synthnews.example", f"https://synthnews.example/a/{r}", "SHOULD_NEVER_BE_READ", body])
    if extra_rows:
        frame.append(["SYNTH_UX01", str(rid), str(rid), "SYNTH_E0", 1, "INELIGIBLE_TEXT_QUALITY",
                      sets[0] if ineligible_in_set else "",
                      "SYNTHETIC TEST DATA - NOT REAL"])
        data.append([str(rid), "SYNTH_E0", "Synthetic ineligible headline", "synthnews.example",
                     f"https://synthnews.example/a/{rid}", "X", "SYNTHETIC TEST ARTICLE ineligible."])
        rid += 1
        frame.append(["SYNTH_UX02", str(rid), str(rid), "SYNTH_E1", 1, "ELIGIBLE", "TRAINING",
                      "SYNTHETIC TEST DATA - NOT REAL"])
        data.append([str(rid), "SYNTH_E1", "Synthetic training headline", "synthnews.example",
                     f"https://synthnews.example/a/{rid}", "X", "SYNTHETIC TEST ARTICLE training unit."])
    fp, dp = d / "SYNTH_frame.csv", d / "SYNTH_dataset.csv"
    for p, h, rows in ((fp, FRAME_HEADER, frame), (dp, DATASET_HEADER, data)):
        with open(p, "x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(h)
            w.writerows(rows)
        _ro(p)
    return fp, dp


def latent_scores(item_id, seed=99):
    rng = random.Random(f"{seed}|{item_id}")
    return {c: rng.randint(0, m) for c, m in SCALES.items()}


def fill_workbook(issued, out, annotator_seed, noise=0.15, blank_rate=0.05, seed=99, quote_yes_rate=0.2,
                  drop_span_rate=0.0, overrides=None):
    """Load an issued workbook and write synthetic answers to a NEW file `out`.

    Each item has latent scores derived from its item_id (shared across annotators); each annotator perturbs
    them with probability `noise` by +-1 and leaves a construct blank (with a D-08 code) with probability
    `blank_rate`. overrides: {(row_index, column_name): value} applied last (for defect tests)."""
    wb = openpyxl.load_workbook(issued)
    ws = wb["Items"]
    hdr = [c.value for c in ws[1]]
    col = {h: i + 1 for i, h in enumerate(hdr)}
    rng = random.Random(f"{annotator_seed}|fill")
    for r in range(2, ws.max_row + 1):
        iid = ws.cell(r, 1).value
        if not iid:
            continue
        body = ws.cell(r, 3).value or ""
        head = ws.cell(r, 2).value or ""
        lat = latent_scores(iid, seed)
        codes = []
        for c in CONSTRUCTS:
            v = lat[c]
            if rng.random() < noise:
                v = min(SCALES[c], max(0, v + rng.choice([-1, 1])))
            if rng.random() < blank_rate and c != "S_head":
                ws.cell(r, col[c]).value = None
                codes.append(f"{c}=INSUFFICIENT_BODY")
                continue
            ws.cell(r, col[c]).value = v
            ev = c + "_evidence"
            if ev in col and rng.random() >= drop_span_rate:
                ws.cell(r, col[ev]).value = (head[:20] if c == "S_head" else body[:30])
            if c in ("S_head", "S_body"):
                ws.cell(r, col[c + "_quote_affected"]).value = "YES" if rng.random() < quote_yes_rate else "NO"
        ws.cell(r, col["F1_rationale"]).value = "SYNTHETIC rationale F1"
        ws.cell(r, col["F5_rationale"]).value = "SYNTHETIC rationale F5"
        ws.cell(r, col["insufficient_evidence_codes"]).value = "; ".join(codes) or None
        # C01 format (2026-11-22): one labelled sentence per scored S_head/S_body/D/F2-F4 (no rng use: values unchanged)
        labelled = [c for c in ("S_head", "S_body", "D", "F2", "F3", "F4") if ws.cell(r, col[c]).value is not None]
        ws.cell(r, col["rationale"]).value = "; ".join(f"{c}: SYNTHETIC reason for {c}" for c in labelled) or None
        ws.cell(r, col["notes"]).value = "SYNTHETIC TEST DATA - NOT REAL"
        ws.cell(r, col["minutes"]).value = rng.randint(3, 12)
    for (r, name), v in (overrides or {}).items():
        ws.cell(r, col[name]).value = v
    buf = io.BytesIO()
    wb.save(buf)
    with open(out, "xb") as fh:
        fh.write(buf.getvalue())
    return out
