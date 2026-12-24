"""Intake check for one returned draft-0.5 annotation workbook (COORDINATOR/06_INTAKE_CHECKLIST.md, protocol §10).

The returned file is only read (SHA-256 is taken before and after reading and must be equal); it is never
modified, renamed or moved. Optionally a verified archival copy is made with scripts/phase2_safe_backup.py.

Inputs
  --returned FILE        the workbook as received
  --issued FILE          the workbook issued to this annotator (from build_packets_draft05.py)
  --manifest FILE        COORDINATOR/BUILD_MANIFEST_<round>.json of that build
  --item-key FILE        CONFIDENTIAL/ITEM_KEY_<round>.csv of that build
  --annotator-id, --round   expected annotator and round
  --declaration-signed YES|NO, --declaration-all-answered YES|NO, --declaration-ai-tools NONE|USED|UNANSWERED
                         what the coordinator read on the signed self-declaration (checklist 11)
  --declaration-file FILE   optional scan/copy of the declaration (hash recorded)
  --received-date YYYY-MM-DD, --channel TEXT, --intake-by TEXT, --observations TEXT  (checklist 12)
  --archive-copy-to DIR and --safe-backup-module PATH   optional verified copy of the returned file
  --out-dir DIR          NEW directory for INTAKE_REPORT.json and INTAKE_REPORT.md

Checks (checklist numbering)
  1 SHA-256 of the return; unchanged by intake            7 required evidence spans (Part A §8) -> counted as
  2 issued file = manifest entry for annotator/round,        calibration errors, never corrected; required
    Instructions sheet (Annotator ID, Round) unchanged       rationales reported separately
  3 sheets, header, column order, row count unchanged     8 evidence spans are exact text of the item
  4 item IDs and order = issued workbook = item key          (whitespace-normalised substring check, all spans)
  5 values within scale or blank (strict integers)        9 quote_affected YES/NO for every scored S_head/S_body
  6 blank <=> code (D-08 `construct=CODE; ...`)           10 minutes present and > 0
                                                          11 self-declaration signed, answered, ai_tools NONE
Status
  RETURNED_FOR_CORRECTION  structural problem (checks 2-4); the protocol allows correction of structure only
  NOT_ACCEPTED             value problems (checks 5, 6, 9, 10) or self-declaration not confirmed (11);
                           how to proceed is a coordinator decision (never ask to change a valid score)
  ACCEPTED_WITH_NOTES      usable; calibration errors, non-exact spans, normalisations or notes recorded
  ACCEPTED                 usable; nothing to note
Only ACCEPTED and ACCEPTED_WITH_NOTES returns can be converted by convert_to_long_draft05.py.

Researcher decisions of 2026-11-22 implemented here
  D2   only .xlsx returns: any other format (suffix or content) is refused cleanly (exit 2, nothing written)
  D3   saving program, version, created/modified and file mtime are recorded as descriptive provenance
       evidence only; they never by themselves decide the status. Person-name fields (creator,
       lastModifiedBy) are not copied into reports (annotators are pseudonymous); only their presence is noted
  C01  rationales for S_head/S_body/D/F2-F4 are labelled sentences in `rationale` ("D: ...; S_body: ...");
       a required construct without its label counts as a missing rationale; label problems are notes
  C04  quote_affected given for a blank S construct is ignored with a note
  C03  a NOT_ACCEPTED return is corrected by the annotator in the flagged cells only: run intake on the
       corrected file with --supersedes-intake <earlier INTAKE_REPORT.json> --superseded-returned <preserved
       original>; any changed cell that was not flagged makes the correction NOT_ACCEPTED. The report lists
       `flagged_cells` so that a correction can be checked against it.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def _load_common():
    p = Path(__file__).resolve().with_name("p2common_draft05.py")
    spec = importlib.util.spec_from_file_location("p2common_draft05", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load_common()
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _cells(ws):
    """All non-empty cells as {(row, col): (value, data_type)}."""
    out = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None and not (isinstance(c.value, str) and c.value == ""):
                out[(c.row, c.column)] = (c.value, c.data_type)
    return out


def read_workbook(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=False)
    return wb


def parse_items(ws, n_items):
    """Parse rows 2..n_items+1 of an Items sheet. Returns (items, value_errors, notes)."""
    hdr = [c.value for c in ws[1]][:len(C.WORKBOOK_COLUMNS)]
    col = {h: i + 1 for i, h in enumerate(hdr)}
    items, verr, notes = [], [], []
    for r in range(2, n_items + 2):
        raw = {h: ws.cell(r, col[h]) for h in C.WORKBOOK_COLUMNS}
        iid = C.cell_text(raw["item_id"].value)
        it = {"row": r, "item_id": iid, "headline": C.cell_text(raw["headline"].value),
              "body": C.cell_text(raw["body"].value), "values": {}, "codes": {}, "fields": {}, "flagged": set()}
        for h in C.WORKBOOK_COLUMNS:
            cell = raw[h]
            if cell.data_type == "f":
                verr.append(f"{iid} row {r}: formula in {h} ({cell.value!r})")
                it["flagged"].add(h)
        for con in C.CONSTRUCTS:
            v, err, note = C.parse_cell_value(raw[con].value, con)
            if err:
                verr.append(f"{iid} row {r}: {err}")
                it["flagged"].add(con)
            if note:
                notes.append(f"{iid} row {r}: {note}")
            it["values"][con] = v
            it["fields"][con + "_raw_invalid"] = bool(err)
        codes, cerr = C.parse_codes(raw["insufficient_evidence_codes"].value)
        verr += [f"{iid} row {r}: {e}" for e in cerr]
        if cerr:
            it["flagged"].add("insufficient_evidence_codes")
        it["codes"] = codes
        for con in C.CONSTRUCTS:
            if it["fields"][con + "_raw_invalid"]:
                continue
            v = it["values"][con]
            if v is None and con not in codes:
                verr.append(f"{iid} row {r}: {con} is blank but has no insufficient-evidence code (D-08)")
                it["flagged"] |= {con, "insufficient_evidence_codes"}
            if v is not None and con in codes:
                verr.append(f"{iid} row {r}: {con} has value {v} and code {codes[con]} (D-08: error)")
                it["flagged"] |= {con, "insufficient_evidence_codes"}
        for h in ("S_head_evidence", "S_body_evidence", "D_evidence", "F1_rationale", "F2_evidence", "F3_evidence",
                  "F4_evidence", "F5_rationale", "rationale", "notes"):
            it["fields"][h] = C.cell_text(raw[h].value).strip()
        if "OTHER" in codes.values() and not it["fields"]["notes"]:
            notes.append(f"{iid} row {r}: code OTHER used but notes is empty (Part A §6: explain in notes)")
        segs, rprob = C.parse_labelled_rationale(it["fields"]["rationale"])       # C01
        it["rationale_segments"] = segs
        notes += [f"{iid} row {r}: rationale: {p}" for p in rprob]
        for con, qf in C.QUOTE_FIELD.items():
            q = raw[qf].value
            qs = "" if q is None else str(q).strip()
            if qs.upper() in ("YES", "NO") and qs != qs.upper():
                notes.append(f"{iid} row {r}: {qf} {q!r} normalised to {qs.upper()}")
                qs = qs.upper()
            if qs not in ("", "YES", "NO"):
                verr.append(f"{iid} row {r}: {qf} {q!r} is not YES/NO")
                it["flagged"].add(qf)
                qs = None
            elif it["values"][con] is not None and qs == "":
                verr.append(f"{iid} row {r}: {qf} missing for scored {con}")
                it["flagged"].add(qf)
            elif it["values"][con] is None and not it["fields"][con + "_raw_invalid"] and qs in ("YES", "NO"):
                notes.append(f"{iid} row {r}: {qf} = {qs} given for blank {con}; ignored (C04: must stay empty)")
                qs = ""
            it["fields"][qf] = qs
        m = raw["minutes"].value
        mv = None
        if isinstance(m, bool):
            mv = None
        elif isinstance(m, (int, float)):
            mv = float(m)
        elif isinstance(m, str) and re.match(r"^\s*\d+(\.\d+)?\s*$", m):
            mv = float(m)
            notes.append(f"{iid} row {r}: minutes stored as text {m!r}")
        if mv is None or not (mv > 0):
            verr.append(f"{iid} row {r}: minutes missing or not a positive number ({m!r})")
            it["flagged"].add("minutes")
        it["minutes"] = mv
        items.append(it)
    return items, verr, notes


def evidence_checks(items):
    """Part A §8 required spans/rationales and exact-text check. Returns (span_errors, rationale_missing, inexact)."""
    span_err, rat_miss, inexact = [], [], []
    for it in items:
        text = C.norm_text(it["headline"] + "\n" + it["body"])
        for con in C.CONSTRUCTS:
            v = it["values"][con]
            ev = it["fields"].get(C.EVIDENCE_FIELD.get(con, ""), "")
            if C.span_required(con, v) and not ev:
                span_err.append({"item_id": it["item_id"], "construct": con, "value": v})
            if C.rationale_required(con, v):
                if con in C.LABELLED_RATIONALE_CONSTRUCTS:                            # C01: labelled sentence
                    if con not in it.get("rationale_segments", {}):
                        rat_miss.append({"item_id": it["item_id"], "construct": con, "value": v,
                                         "field": f"rationale (label '{con}:')"})
                else:
                    rf = C.RATIONALE_FIELD.get(con, "rationale")
                    if not it["fields"].get(rf, ""):
                        rat_miss.append({"item_id": it["item_id"], "construct": con, "value": v, "field": rf})
            if ev and C.norm_text(ev) not in text:
                inexact.append({"item_id": it["item_id"], "construct": con, "span": ev[:80]})
    return span_err, rat_miss, inexact


def _resubmission_check(a, ret_items_ws, n, issued_hash, h_before):
    """C03 (researcher decision 2026-11-22): a corrected return may change ONLY the cells flagged in the superseded
    NOT_ACCEPTED intake. Returns (info, errors). The superseded original must still exist unchanged."""
    errs = []
    prior = json.loads(Path(a.supersedes_intake).read_text(encoding="utf-8"))
    if prior.get("status") != "NOT_ACCEPTED":
        raise C.Refusal(f"--supersedes-intake status is {prior.get('status')}; only a NOT_ACCEPTED return can be corrected")
    if prior.get("annotator_id") != a.annotator_id or prior.get("round") != a.round:
        raise C.Refusal("--supersedes-intake is for a different annotator or round")
    if prior.get("issued", {}).get("sha256") != issued_hash:
        raise C.Refusal("--supersedes-intake refers to a different issued workbook")
    if not a.superseded_returned:
        raise C.Refusal("--supersedes-intake requires --superseded-returned (the preserved original return)")
    if C.sha256_file(a.superseded_returned) != prior["returned"]["sha256"]:
        raise C.Refusal("the superseded original return is not byte-identical to the one in its intake report "
                        "(the original must be preserved unchanged)")
    if h_before == prior["returned"]["sha256"]:
        raise C.Refusal("the corrected return is byte-identical to the superseded return")
    flagged = {(f["item_id"], f["column"]) for f in prior.get("flagged_cells", [])}
    old = read_workbook(a.superseded_returned)["Items"]
    col = {h: i + 1 for i, h in enumerate(C.WORKBOOK_COLUMNS)}
    old_rows = {C.cell_text(old.cell(r, 1).value): r for r in range(2, n + 2)}
    changed, unflagged = [], []
    for r in range(2, n + 2):
        iid = C.cell_text(ret_items_ws.cell(r, 1).value)
        ro = old_rows.get(iid)
        if ro is None:
            continue
        for h in C.WORKBOOK_COLUMNS[3:]:
            v_new, v_old = ret_items_ws.cell(r, col[h]).value, old.cell(ro, col[h]).value
            if (v_new in (None, "")) and (v_old in (None, "")):
                continue
            if v_new != v_old:
                (changed if (iid, h) in flagged else unflagged).append({"item_id": iid, "column": h})
    for u in unflagged:
        errs.append(f"{u['item_id']}: cell {u['column']} changed in the corrected return but was not flagged (C03)")
    info = {"superseded_intake": {"path": str(a.supersedes_intake), "sha256": C.sha256_file(a.supersedes_intake)},
            "superseded_return": {"path": str(a.superseded_returned), "sha256": prior["returned"]["sha256"]},
            "flagged_cells_in_superseded": len(flagged), "flagged_cells_changed": changed,
            "unflagged_cells_changed": unflagged}
    return info, errs


def run(a):
    returned = Path(a.returned)
    C.check_xlsx_file(returned)                                                          # D2
    h_before = C.sha256_file(returned)
    struct, verr, notes = [], [], []
    manifest = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    rinfo = C.parse_round(a.round)
    if manifest.get("round") != a.round:
        struct.append(f"manifest round {manifest.get('round')} != {a.round}")
    entry = [w for w in manifest.get("workbooks", []) if w.get("annotator_id") == a.annotator_id]
    issued_hash = C.sha256_file(a.issued)
    if not entry:
        struct.append(f"annotator {a.annotator_id} not in manifest")
    elif entry[0]["sha256"] != issued_hash:
        struct.append("issued workbook hash does not match the manifest entry for this annotator")
    if h_before == issued_hash:
        verr.append("returned file is byte-identical to the issued workbook (nothing filled in)")
    iss = read_workbook(a.issued)
    try:
        ret = read_workbook(returned)
    except Exception as e:                                                               # D2: clean refusal
        raise C.Refusal(f"returned file cannot be read as .xlsx: {type(e).__name__}: {e}")
    save_meta = C.xlsx_save_metadata(returned)                                           # D3 (descriptive only)
    resub = None
    n = manifest.get("n_items", 0)
    if ret.sheetnames != iss.sheetnames:
        struct.append(f"sheets {ret.sheetnames} != issued {iss.sheetnames}")
    else:
        for ws in ret:
            if ws.sheet_state != iss[ws.title].sheet_state:
                struct.append(f"sheet {ws.title} visibility changed to {ws.sheet_state}")
    if "Instructions" in ret.sheetnames and "Instructions" in iss.sheetnames:
        ci, cr = _cells(iss["Instructions"]), _cells(ret["Instructions"])
        if {k: v[0] for k, v in ci.items()} != {k: v[0] for k, v in cr.items()}:
            struct.append("Instructions sheet changed (incl. Annotator ID / Round rows)")
        lab = {cr.get((r, 1), (None,))[0]: cr.get((r, 2), (None,))[0] for r in range(1, 40)}
        if lab.get("Annotator ID") != a.annotator_id or lab.get("Round") != a.round:
            struct.append(f"workbook is labelled annotator {lab.get('Annotator ID')} round {lab.get('Round')}")
    items = []
    if "Items" in ret.sheetnames and "Items" in iss.sheetnames:
        wr, wi = ret["Items"], iss["Items"]
        hdr = [c.value for c in wr[1]]
        while hdr and hdr[-1] is None:
            hdr.pop()
        if hdr != C.WORKBOOK_COLUMNS:
            struct.append(f"Items header changed: {hdr}")
        cells = _cells(wr)
        beyond_col = sorted({k for k in cells if k[1] > len(C.WORKBOOK_COLUMNS)})
        if beyond_col:
            struct.append(f"{len(beyond_col)} non-empty cell(s) right of the last column (first {beyond_col[0]})")
        beyond_row = sorted({k for k in cells if k[0] > n + 1})
        if beyond_row:
            struct.append(f"{len(beyond_row)} non-empty cell(s) below the last item row (first {beyond_row[0]})")
        if hdr == C.WORKBOOK_COLUMNS:
            for r in range(2, n + 2):
                for c, name in ((1, "item_id"), (2, "headline"), (3, "body")):
                    if wr.cell(r, c).value != wi.cell(r, c).value:
                        struct.append(f"row {r}: {name} differs from the issued workbook")
            ret_ids = [C.cell_text(wr.cell(r, 1).value) for r in range(2, n + 2)]
            hdr_k, key = C.read_csv_rows(a.item_key)
            if hdr_k != C.ITEM_KEY_COLUMNS:
                struct.append("item key header is not the template header")
            key_ids = [k["item_id"] for k in key if k["round"] == a.round and k["annotator_id"] == a.annotator_id]
            if key_ids != [C.cell_text(wi.cell(r, 1).value) for r in range(2, n + 2)]:
                struct.append("item key order for this annotator does not match the issued workbook")
            if ret_ids != key_ids:
                struct.append("returned item IDs/order do not match the item key")
            if not struct:
                items, ve, nt = parse_items(wr, n)
                verr += ve
                notes += nt
                if a.supersedes_intake:                                                  # C03
                    resub, rerr = _resubmission_check(a, wr, n, issued_hash, h_before)
                    verr += rerr
    elif a.supersedes_intake:
        raise C.Refusal("--supersedes-intake given but the workbook has no Items sheet")
    span_err, rat_miss, inexact = evidence_checks(items) if items else ([], [], [])
    if a.declaration_pending:
        decl = {"status": C.PROVISIONAL_LABEL, "signed": None, "all_answered": None, "ai_tools_used": None, "file": None}
        decl_ok = False
    else:
        decl = {"signed": a.declaration_signed, "all_answered": a.declaration_all_answered,
                "ai_tools_used": a.declaration_ai_tools,
                "file": ({"path": str(a.declaration_file), "sha256": C.sha256_file(a.declaration_file)}
                         if a.declaration_file else None)}
        decl_ok = a.declaration_signed == "YES" and a.declaration_all_answered == "YES" and a.declaration_ai_tools == "NONE"
    h_after = C.sha256_file(returned)
    if h_after != h_before:
        raise RuntimeError("returned file changed while being read - stop and investigate")
    if struct:
        status = "RETURNED_FOR_CORRECTION"
    elif a.declaration_pending and not verr:
        status = C.PENDING_STATUS                     # calibration only (checked in main); analysis is PROVISIONAL
    elif verr or not decl_ok:
        status = "NOT_ACCEPTED"
    elif span_err or rat_miss or inexact or notes or a.observations:
        status = "ACCEPTED_WITH_NOTES"
    else:
        status = "ACCEPTED"
    archive = None
    if a.archive_copy_to:
        if not a.safe_backup_module:
            raise C.Refusal("--archive-copy-to requires --safe-backup-module (scripts/phase2_safe_backup.py)")
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("phase2_safe_backup", a.safe_backup_module)
        sb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sb)
        dest = sb.safe_backup(returned, a.archive_copy_to, f"RETURN_{a.round}_{a.annotator_id}", ".xlsx")
        archive = {"path": str(dest), "sha256": C.sha256_file(dest)}
    report = {
        "tool": "intake_draft05.py", "intake_utc": datetime.now(timezone.utc).isoformat(),
        "synthetic": rinfo["synthetic"], "status": status, "annotator_id": a.annotator_id, "round": a.round,
        "codebook_version": manifest.get("codebook_version"),
        "returned": {"path": str(returned), "sha256": h_before, "sha256_after_intake": h_after,
                     "bytes": returned.stat().st_size},
        "issued": {"path": str(a.issued), "sha256": issued_hash},
        "manifest": {"path": str(a.manifest), "sha256": C.sha256_file(a.manifest)},
        "item_key": {"path": str(a.item_key), "sha256": C.sha256_file(a.item_key)},
        "n_items": n, "received_date": a.received_date, "channel": a.channel, "intake_by": a.intake_by,
        "observations": a.observations, "self_declaration": decl, "self_declaration_confirmed": decl_ok,
        "ai_tools_used": C.PENDING_AI_TOOLS if a.declaration_pending else a.declaration_ai_tools,
        "declaration_pending": bool(a.declaration_pending), "archive_copy": archive,
        "save_metadata": save_meta, "resubmission": resub,
        "flagged_cells": sorted(({"item_id": it["item_id"], "column": h} for it in items for h in it["flagged"]),
                                key=lambda d: (d["item_id"], d["column"])),
        "checks": {"structure_errors": struct, "value_errors": verr,
                   "missing_required_spans_calibration_errors": span_err,
                   "missing_required_rationales": rat_miss, "non_exact_spans": inexact, "notes": notes},
        "counts": {"structure_errors": len(struct), "value_errors": len(verr),
                   "missing_required_spans": len(span_err), "missing_required_rationales": len(rat_miss),
                   "non_exact_spans": len(inexact), "notes": len(notes),
                   "blank_values": sum(1 for it in items for v in it["values"].values() if v is None)},
    }
    out = C.mkdir_new(a.out_dir)
    C.write_json_exclusive(out / "INTAKE_REPORT.json", report)
    md = [f"# Intake report - {a.round} / {a.annotator_id}", "",
          ("SYNTHETIC TEST DATA - NOT REAL." if rinfo["synthetic"] else ""), "",
          f"**Status: {status}**", "", "| # | Check | Result |", "|---|---|---|",
          f"| 1 | SHA-256 of return | `{h_before}` (unchanged after intake: {h_after == h_before}) |",
          f"| 2-4 | Annotator/round, structure, item IDs and order | {len(struct)} problem(s) |",
          f"| 5-6, 9-10 | Values, blank<->code, quote flags, minutes | {len(verr)} problem(s) |",
          f"| 7 | Missing required evidence spans (calibration errors) | {len(span_err)} |",
          f"| 7b | Missing required rationales | {len(rat_miss)} |",
          f"| 8 | Evidence spans not exact text | {len(inexact)} |",
          f"| 11 | Self-declaration signed/answered/AI tools | {a.declaration_signed}/{a.declaration_all_answered}/"
          f"{a.declaration_ai_tools} |",
          f"| 12 | Received {a.received_date} via {a.channel or '-'}; observations | {a.observations or '-'} |",
          f"| 12b | Saving program (descriptive only, D3) | {save_meta['application'] or '-'} {save_meta['app_version'] or ''}; "
          f"created {save_meta['created'] or '-'}; modified {save_meta['modified'] or '-'}; file mtime "
          f"{save_meta['file_mtime_utc']} (person-name fields not recorded) |",
          f"| 13 | Correction of an earlier NOT_ACCEPTED return (C03) | "
          f"{('supersedes ' + resub['superseded_return']['sha256'][:12] + '…; flagged cells changed ' + str(len(resub['flagged_cells_changed'])) + '; unflagged cells changed ' + str(len(resub['unflagged_cells_changed']))) if resub else 'not a correction'} |",
          "", "Saving-program metadata is descriptive provenance evidence only; it never by itself decides acceptance "
          "and does not establish who entered the values.", ""]
    for name, lst in (("Structure", struct), ("Values", verr), ("Notes", notes)):
        if lst:
            md += [f"## {name}", ""] + [f"- {x}" for x in lst] + [""]
    if span_err:
        md += ["## Missing required spans", ""] + [f"- {e['item_id']} {e['construct']}={e['value']}" for e in span_err] + [""]
    if rat_miss:
        md += ["## Missing required rationales", ""] + [f"- {e['item_id']} {e['construct']}={e['value']} ({e['field']})"
                                                       for e in rat_miss] + [""]
    if inexact:
        md += ["## Non-exact spans", ""] + [f"- {e['item_id']} {e['construct']}: `{e['span']}`" for e in inexact] + [""]
    md += [f"Intake by: {a.intake_by or '______'}  Date: {datetime.now(timezone.utc).date()}"]
    C.write_text_exclusive(out / "INTAKE_REPORT.md", "\n".join(md) + "\n")
    return report


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--returned", required=True)
    ap.add_argument("--issued", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--item-key", required=True)
    ap.add_argument("--annotator-id", required=True)
    ap.add_argument("--round", required=True)
    ap.add_argument("--declaration-signed", choices=["YES", "NO"])
    ap.add_argument("--declaration-all-answered", choices=["YES", "NO"])
    ap.add_argument("--declaration-ai-tools", choices=["NONE", "USED", "UNANSWERED"])
    ap.add_argument("--declaration-pending", action="store_true",
                    help="self-declaration not yet verified (CALIBRATION rounds only): status ACCEPTED_PENDING_DECLARATION, "
                         "analysis PROVISIONAL (researcher decision 2026-11-23)")
    ap.add_argument("--declaration-file")
    ap.add_argument("--received-date", required=True)
    ap.add_argument("--channel")
    ap.add_argument("--intake-by")
    ap.add_argument("--observations")
    ap.add_argument("--archive-copy-to")
    ap.add_argument("--safe-backup-module")
    ap.add_argument("--supersedes-intake", help="C03: INTAKE_REPORT.json of the NOT_ACCEPTED return this corrects")
    ap.add_argument("--superseded-returned", help="C03: the preserved original return named in --supersedes-intake")
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    if not DATE_RE.match(a.received_date):
        ap.error("--received-date must be YYYY-MM-DD")
    if a.declaration_pending:
        if any(x is not None for x in (a.declaration_signed, a.declaration_all_answered, a.declaration_ai_tools)):
            ap.error("--declaration-pending cannot be combined with declaration answers")
        try:
            base = C.parse_round(a.round)["base"]
        except ValueError as e:
            ap.error(str(e))
        if not base.startswith("CALIBRATION"):
            print("REFUSING: --declaration-pending is allowed for CALIBRATION rounds only (never RELIABILITY or TRAINING)")
            return 2
    elif None in (a.declaration_signed, a.declaration_all_answered, a.declaration_ai_tools):
        ap.error("give --declaration-signed, --declaration-all-answered and --declaration-ai-tools, or --declaration-pending")
    if Path(a.out_dir).exists():
        print(f"REFUSING: output directory exists: {a.out_dir}")
        return 2
    try:
        rep = run(a)
    except (C.Refusal, ValueError, FileExistsError) as e:
        print(f"REFUSING: {e}")
        return 2
    print(f"{rep['status']}: {a.annotator_id} {a.round} sha256 {rep['returned']['sha256']} | counts {rep['counts']}"
          f"{' [SYNTHETIC]' if rep['synthetic'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
