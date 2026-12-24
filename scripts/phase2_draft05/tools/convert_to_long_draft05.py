"""Convert one ACCEPTED draft-0.5 workbook (protocol §3 layout) to the Part A §9 long format (decision D-07).

Inputs
  --returned FILE        the returned workbook (read only; its SHA-256 must equal the intake report's)
  --intake-report FILE   INTAKE_REPORT.json from intake_draft05.py; status must be ACCEPTED or ACCEPTED_WITH_NOTES
  --item-key FILE        CONFIDENTIAL item key of the build (SHA-256 must equal the one recorded at intake)
  --long-template FILE   templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv (output header = its header, exactly)
  --codebook-version V   must equal the version recorded in the build manifest/intake report
  --annotation-date YYYY-MM-DD   written to every row (the workbook has no per-item date; record e.g. the
                         return date - see the build report's open ambiguity A-5)
  --out FILE             NEW long CSV (refused if it exists or its name contains 'ADJUDICATED')
  --sidecar-out FILE     optional NEW CSV with item-level fields that the long template has no column for:
                         item_id, canonical_unit_id, annotator_id, annotation_round, stratum, minutes,
                         workbook_sha256, intake_status

Mapping (one row per item x construct, constructs in the order S_head, S_body, D, F1..F5)
  value                     integer score, blank if the construct was left blank
  insufficient_evidence_code  the code given for that construct in `insufficient_evidence_codes` (D-08)
  evidence_span             <construct>_evidence (S_head, S_body, D, F2, F3, F4); blank for F1, F5
  rationale                 F1_rationale / F5_rationale for F1 / F5; for the other six constructs the construct's
                            own labelled sentence from the item-level `rationale` ("D: ...; S_body: ...", C01,
                            2026-11-22), blank if that construct has no label; the full field goes to the sidecar
  quote_affected            empty whenever the S construct is blank (C04, 2026-11-22)
  quote_affected            S_head_quote_affected / S_body_quote_affected; blank for other constructs
  notes                     item-level notes (copied to every row)
  annotation_provenance     INDEPENDENT_HUMAN_BLIND only for an independent scoring round (CALIBRATION_n,
                            RELIABILITY) with an accepted intake; HUMAN_TRAINING_NOT_INDEPENDENT for TRAINING
  ai_tools_used             from the confirmed self-declaration (NONE; otherwise intake would not have accepted)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path


def _load(name):
    p = Path(__file__).resolve().with_name(name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load("p2common_draft05")
I = _load("intake_draft05")
ACCEPTED = ("ACCEPTED", "ACCEPTED_WITH_NOTES")


def convert(a):
    rep = json.loads(Path(a.intake_report).read_text(encoding="utf-8"))
    if rep.get("tool") != "intake_draft05.py":
        raise C.Refusal("intake report was not produced by intake_draft05.py")
    pending = rep.get("status") == C.PENDING_STATUS
    if pending:
        if not C.parse_round(rep["round"])["base"].startswith("CALIBRATION"):
            raise C.Refusal("a pending self-declaration is accepted for CALIBRATION rounds only")
    elif rep.get("status") not in ACCEPTED:
        raise C.Refusal(f"intake status is {rep.get('status')}; only {ACCEPTED} returns are converted")
    h = C.sha256_file(a.returned)
    if h != rep["returned"]["sha256"]:
        raise C.Refusal("returned workbook SHA-256 differs from the intake report (file changed since intake?)")
    if C.sha256_file(a.item_key) != rep["item_key"]["sha256"]:
        raise C.Refusal("item key SHA-256 differs from the one used at intake")
    if a.codebook_version != rep.get("codebook_version"):
        raise C.Refusal(f"codebook version {a.codebook_version} != build/intake version {rep.get('codebook_version')}")
    if not pending and (not rep.get("self_declaration_confirmed") or rep.get("ai_tools_used") != "NONE"):
        raise C.Refusal("self-declaration not confirmed with ai_tools_used = NONE")
    hdr = C.read_csv_header(a.long_template)
    if hdr != C.LONG_COLUMNS:
        raise C.Refusal(f"long template header {hdr} differs from the columns this tool implements")
    if "ADJUDICATED" in Path(a.out).name.upper():
        raise C.Refusal("output name must not mark adjudicated data")
    if Path(a.out).exists() or (a.sidecar_out and Path(a.sidecar_out).exists()):
        raise C.Refusal("output file exists (refusing to overwrite)")
    rnd, ann = rep["round"], rep["annotator_id"]
    rinfo = C.parse_round(rnd)
    prov = (C.PENDING_PROVENANCE if pending else C.INDEPENDENT_PROVENANCE) if rinfo["independent"] else C.TRAINING_PROVENANCE
    _, key = C.read_csv_rows(a.item_key)
    kmap = {k["item_id"]: k for k in key if k["round"] == rnd and k["annotator_id"] == ann}
    wb = I.read_workbook(a.returned)
    items, verr, _ = I.parse_items(wb["Items"], rep["n_items"])
    if verr:
        raise C.Refusal(f"workbook re-parse found {len(verr)} value error(s) although intake accepted it: {verr[:5]}")
    rows, side = [], []
    for it in items:
        k = kmap.get(it["item_id"])
        if k is None:
            raise C.Refusal(f"item {it['item_id']} not in item key for {ann}/{rnd}")
        f = it["fields"]
        for con in C.CONSTRUCTS:
            v = it["values"][con]
            if con in C.RATIONALE_FIELD:
                rat = f[C.RATIONALE_FIELD[con]]
            else:                                   # C01: the construct's own labelled sentence (blank if absent)
                rat = it.get("rationale_segments", {}).get(con, "")
            q = f.get(C.QUOTE_FIELD[con], "") if con in C.QUOTE_FIELD else ""
            if v is None:
                q = ""                              # C04: no quotation flag for a blank S construct
            rows.append([k["canonical_unit_id"], k["representative_record_id"], ann, rnd, con,
                         "" if v is None else str(v), it["codes"].get(con, "") if v is None else "",
                         rat, f.get(C.EVIDENCE_FIELD.get(con, ""), ""), q,
                         a.codebook_version, a.annotation_date, prov, rep["ai_tools_used"], f["notes"]])
        side.append([it["item_id"], k["canonical_unit_id"], ann, rnd, k["stratum (random/enriched)"],
                     "" if it["minutes"] is None else f"{it['minutes']:g}", h, rep["status"], f["rationale"]])
    out_hash = C.write_csv_exclusive(a.out, hdr, rows)
    side_hash = None
    if a.sidecar_out:
        side_hash = C.write_csv_exclusive(a.sidecar_out, ["item_id", "canonical_unit_id", "annotator_id",
                                                          "annotation_round", "stratum", "minutes",
                                                          "workbook_sha256", "intake_status",
                                                          "rationale_field_full"], side)
    return {"rows": len(rows), "items": len(items), "provenance": prov, "out_sha256": out_hash,
            "sidecar_sha256": side_hash, "synthetic": rinfo["synthetic"]}


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--returned", required=True)
    ap.add_argument("--intake-report", required=True)
    ap.add_argument("--item-key", required=True)
    ap.add_argument("--long-template", required=True)
    ap.add_argument("--codebook-version", required=True)
    ap.add_argument("--annotation-date", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sidecar-out")
    a = ap.parse_args(argv)
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", a.annotation_date):
        ap.error("--annotation-date must be YYYY-MM-DD")
    try:
        r = convert(a)
    except (C.Refusal, ValueError) as e:
        print(f"REFUSING: {e}")
        return 2
    print(f"wrote {r['rows']} rows ({r['items']} items x 8 constructs), provenance {r['provenance']}, "
          f"sha256 {r['out_sha256']}{' [SYNTHETIC]' if r['synthetic'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
