"""Store adjudicated labels separately from the original annotations, with provenance (protocol §9).

Adjudicated labels are analysis labels only. Alpha is never computed on them (protocol §1): the output has a
different header from the long template, every row carries annotation_provenance =
ADJUDICATED_NOT_FOR_RELIABILITY, and the file name must contain 'ADJUDICATED' - alpha_draft05.py refuses on each
of these three grounds independently.

Inputs
  --decisions FILE   researcher-prepared CSV, header exactly:
                     item_id, construct, adjudicated_value, insufficient_evidence_code, adjudication_method,
                     adjudicator_id, adjudicator_blind_to_item, rationale, evidence_span, date
                     adjudication_method: 'third annotator' | 'researcher blind to item'; adjudicator_blind_to_item
                     must be YES; adjudicated_value within the construct's scale, or blank with a Part A §6 code
  --originals FILE   the pre-adjudication long file of the round (validated like alpha input; read only)
  --item-key FILE    CONFIDENTIAL item key of the round (item_id -> canonical unit)
  --adjudication-template FILE   COORDINATOR/05_ADJUDICATION_LOG_TEMPLATE.csv (its columns come first, verbatim)
  --out FILE         NEW CSV; name must contain 'ADJUDICATED'; refused if it exists, if it is in the same
                     directory as --originals, or if its directory holds any CSV with the long-template header
                     (i.e. alpha input)

Output columns: the template's 13 columns (revised 2026-11-22), then item_id, insufficient_evidence_code,
adjudicator_blind_to_item, record_type (= ADJUDICATED), annotation_provenance (= ADJUDICATED_NOT_FOR_RELIABILITY),
originals_sha256, decisions_sha256. A JSON manifest <out>.manifest.json
records input/output hashes.
Refusals: unknown item/construct, item not in the originals, duplicate (unit, construct), a 'third annotator'
adjudicator who scored that unit originally, adjudicator not blind, value out of scale, value with code,
blank without code, bad date, wrong headers.
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def _load(name):
    p = Path(__file__).resolve().with_name(name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load("p2common_draft05")
AL = _load("alpha_draft05")
# 07 package COORDINATOR/05_ADJUDICATION_LOG_TEMPLATE.csv as revised 2026-11-22 (sha256 a4728b8f...9801)
ADJ_TEMPLATE = ["round", "codebook_version", "canonical_unit_id", "representative_record_id", "construct",
                "original_scores_by_annotator (unchanged)", "adjudicated_value",
                "adjudication_method (third annotator / researcher blind to item)", "adjudicator_id", "rationale",
                "evidence_span", "date", "provenance_note"]
DECISION_COLUMNS = ["item_id", "construct", "adjudicated_value", "insufficient_evidence_code", "adjudication_method",
                    "adjudicator_id", "adjudicator_blind_to_item", "rationale", "evidence_span", "date"]
EXTRA = ["item_id", "insufficient_evidence_code", "adjudicator_blind_to_item", "record_type", "annotation_provenance",
         "originals_sha256", "decisions_sha256"]
METHODS = ("third annotator", "researcher blind to item")


def store(a):
    out = Path(a.out)
    if out.exists():
        raise C.Refusal(f"{out} exists (refusing to overwrite)")
    if "ADJUDICATED" not in out.name.upper():
        raise C.Refusal("output file name must contain 'ADJUDICATED'")
    odir = out.resolve().parent
    if odir in {Path(x).resolve().parent for x in a.originals}:
        raise C.Refusal("refusing to write adjudicated labels into the directory of the original annotations")
    if not odir.is_dir():
        raise C.Refusal(f"output directory {odir} does not exist")
    for p in odir.glob("*.csv"):
        try:
            if C.read_csv_header(p) == C.LONG_COLUMNS:
                raise C.Refusal(f"output directory holds alpha input ({p.name}); choose a separate directory")
        except UnicodeDecodeError:
            continue
    if C.read_csv_header(a.adjudication_template) != ADJ_TEMPLATE:
        raise C.Refusal("adjudication template header differs from the one this tool implements")
    rows, meta = AL.load_long(a.originals)
    dh, dec = C.read_csv_rows(a.decisions)
    if dh != DECISION_COLUMNS:
        raise C.Refusal(f"decisions header must be exactly {DECISION_COLUMNS}; got {dh}")
    khdr, key = C.read_csv_rows(a.item_key)
    if khdr != C.ITEM_KEY_COLUMNS:
        raise C.Refusal("item key header is not the template header")
    rnd = meta["annotation_round"]
    item_unit = {}
    for k in key:
        if k["round"] == rnd:
            item_unit[k["item_id"]] = k["canonical_unit_id"]
    orig = {}
    for r in rows:
        orig.setdefault((r["canonical_unit_id"], r["construct"]), {})[r["annotator_id"]] = r
    errs, seen, outrows = [], set(), []
    dsha, osha = C.sha256_file(a.decisions), meta["sha256"]
    for i, d in enumerate(dec, start=2):
        iid, con = d["item_id"].strip(), d["construct"].strip()
        if iid not in item_unit:
            errs.append(f"line {i}: item {iid} not in item key for round {rnd}")
            continue
        if con not in C.CONSTRUCTS:
            errs.append(f"line {i}: unknown construct {con!r}")
            continue
        u = item_unit[iid]
        if (u, con) not in orig:
            errs.append(f"line {i}: no original annotations for {iid} {con}")
            continue
        if (u, con) in seen:
            errs.append(f"line {i}: duplicate adjudication for {iid} {con}")
            continue
        seen.add((u, con))
        try:
            v = C.parse_long_value(d["adjudicated_value"].strip(), con)
        except ValueError as e:
            errs.append(f"line {i}: {e}")
            continue
        code = d["insufficient_evidence_code"].strip()
        if v is None and code not in C.CODES:
            errs.append(f"line {i}: blank adjudicated value requires a Part A §6 code")
        if v is not None and code:
            errs.append(f"line {i}: value and code given together")
        m = d["adjudication_method"].strip()
        if m not in METHODS:
            errs.append(f"line {i}: adjudication_method {m!r} not in {METHODS}")
        adj = d["adjudicator_id"].strip()
        if not adj:
            errs.append(f"line {i}: adjudicator_id missing")
        if m == "third annotator" and adj in orig[(u, con)]:
            errs.append(f"line {i}: adjudicator {adj} scored this item originally; not a third annotator")
        if d["adjudicator_blind_to_item"].strip() != "YES":
            errs.append(f"line {i}: adjudicator_blind_to_item must be YES")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d["date"].strip()):
            errs.append(f"line {i}: date must be YYYY-MM-DD")
        anns = orig[(u, con)]
        scores = "; ".join(f"{x}={anns[x]['value'] if anns[x]['value'] != '' else 'blank(' + anns[x]['insufficient_evidence_code'] + ')'}"
                           for x in sorted(anns))
        note = (f"adjudicated after all {rnd} scores were submitted; originals unchanged in {', '.join(Path(x).name for x in a.originals)} "
                f"(sha256 {osha[:12]}...)")
        rep = next(iter(anns.values()))["representative_record_id"]
        outrows.append([rnd, meta["codebook_version"], u, rep, con, scores, "" if v is None else str(v), m, adj,
                        d["rationale"], d["evidence_span"], d["date"].strip(), note,
                        iid, code, d["adjudicator_blind_to_item"].strip(), "ADJUDICATED", C.ADJUDICATED_PROVENANCE,
                        osha, dsha])
    if errs:
        raise C.Refusal(f"{len(errs)} problem(s):\n  " + "\n  ".join(errs[:25]))
    if not outrows:
        raise C.Refusal("no adjudication decisions")
    h = C.write_csv_exclusive(out, ADJ_TEMPLATE + EXTRA, outrows)
    C.write_json_exclusive(out.with_name(out.name + ".manifest.json"), {
        "tool": "adjudication_store_draft05.py", "written_utc": datetime.now(timezone.utc).isoformat(),
        "synthetic": meta["synthetic"], "round": rnd, "codebook_version": meta["codebook_version"],
        "rows": len(outrows), "output": {"path": str(out), "sha256": h},
        "originals": {"files": meta["files"], "sha256": osha},
        "decisions": {"path": str(a.decisions), "sha256": dsha},
        "item_key": {"path": str(a.item_key), "sha256": C.sha256_file(a.item_key)},
        "note": "Adjudicated labels: analysis labels only; never input to alpha (protocol §1, §8, §9)."})
    return len(outrows), h


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decisions", required=True)
    ap.add_argument("--originals", required=True, nargs="+")
    ap.add_argument("--item-key", required=True)
    ap.add_argument("--adjudication-template", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        n, h = store(a)
    except (C.Refusal, ValueError) as e:
        print(f"REFUSING: {e}")
        return 2
    print(f"wrote {n} adjudicated label(s) to {a.out} sha256 {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
