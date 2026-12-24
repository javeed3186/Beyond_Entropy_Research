"""Task 1: preserve A3/A4 Training Part 2 returns byte-for-byte, classify human returns, record provenance fields.
Run from the repository root: python -I -B scripts/preserve_and_classify_human_returns_20261122.py SCRATCH_TRAINING_DRY_DIR OUT_DIR
Exclusive creation only. Source files are only read. No provenance is inferred from metadata."""
import csv, hashlib, json, re, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path
import openpyxl

R = Path.cwd(); SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=False)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
iso = lambda t: datetime.fromtimestamp(t, timezone.utc).isoformat()
sys.path.insert(0, str(R / "scripts/phase2_draft05/tools"))
import importlib.util
s = importlib.util.spec_from_file_location("c", R / "scripts/phase2_draft05/tools/p2common_draft05.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
OS = {0: "MS-DOS/Windows (FAT)", 3: "Unix", 7: "Macintosh", 10: "Windows NTFS", 11: "MVS", 19: "OS X"}


def prov_fields(p):
    """Same fields as the A1/A2 pilot intake logs: writer application, lastModifiedBy (presence only, per D3), ZIP OS field."""
    m = C.xlsx_save_metadata(p)
    with zipfile.ZipFile(p) as z:
        oss = sorted({OS.get(i.create_system, str(i.create_system)) for i in z.infolist()})
    st = Path(p).stat()
    return {"application": m["application"], "app_version": m["app_version"], "core_created": m["created"], "core_modified": m["modified"],
            "lastModifiedBy_present": "lastModifiedBy" in m["person_name_fields_present"], "creator_present": "creator" in m["person_name_fields_present"],
            "zip_create_system": oss, "file_mtime_utc": iso(st.st_mtime), "file_ctime_utc": iso(st.st_ctime)}


def training_validation(ret, issued):
    r, i = openpyxl.load_workbook(ret), openpyxl.load_workbook(issued)
    out = {"sheets_equal_issued": r.sheetnames == i.sheetnames}
    for sn in ("Part2a_Guided", "Part2b_Independent"):
        wr, wi = r[sn], i[sn]; cols = [c.value for c in wi[1]]; col = {h: j + 1 for j, h in enumerate(cols)}
        bad, nocode, codeval, mins, total = [], 0, 0, 0.0, 0
        for k in range(2, 12):
            codes, cerr = C.parse_codes(wr.cell(k, col["insufficient_evidence_codes"]).value)
            bad += cerr
            for con in C.CONSTRUCTS:
                v, err, _ = C.parse_cell_value(wr.cell(k, col[con]).value, con)
                if err: bad.append(err)
                if v is None and not err and con not in codes: nocode += 1
                if v is not None and con in codes: codeval += 1
            mv = wr.cell(k, col["minutes"]).value
            if isinstance(mv, (int, float)) and not isinstance(mv, bool) and mv > 0:
                mins += 1; total += float(mv)
        out[sn] = {"header_equal_issued": [c.value for c in wr[1]] == cols,
                   "item_id_headline_body_equal_issued": all(wr.cell(k, c).value == wi.cell(k, c).value for k in range(2, 12) for c in (1, 2, 3)),
                   "rows": 10, "value_or_code_errors": len(bad), "blank_without_code": nocode, "value_with_code": codeval,
                   "minutes_filled": mins, "minutes_total_reported": total,
                   "cells_beyond_grid": wr.max_row > 11 or wr.max_column > len(cols)}
    return out


rec = {"generated_utc": datetime.now(timezone.utc).isoformat(), "training_part2": {}, "calibration_round1": {}, "pilot_round1": {}}
# ---- Training Part 2: preserve byte-for-byte ------------------------------------------------------------------------
DST = R / "phase2_v1/08_training_part2/returned_ORIGINAL"
issued = {"A3": R / "phase2_v1/08_training_part2/A3/TRAINING_PART2_A3.xlsx", "A4": R / "phase2_v1/08_training_part2/A4/TRAINING_PART2_A4.xlsx"}
for a in ("A3", "A4"):
    src = SRC / a / f"TRAINING_PART2_{a}.xlsx"
    h0 = sha(src); pf = prov_fields(src)
    d = DST / a; d.mkdir(parents=True, exist_ok=False)
    dst = d / src.name
    with open(dst, "xb") as fh:
        fh.write(src.read_bytes())
    ok = sha(dst) == h0 == sha(src)
    if not ok:
        sys.exit(f"STOP: copy of {src} does not verify")
    (d / "MANIFEST.sha256").open("x", encoding="utf-8", newline="\n").write(f"{h0}  {src.name}\n")
    receipt = (f"# Receipt — Training Part 2 return, {a}\n\n"
               f"- Original source path: `{src}`\n- Destination: `{dst.relative_to(R).as_posix()}`\n- SHA-256: `{h0}` (source and copy identical)\n"
               f"- Source file modified (UTC): {pf['file_mtime_utc']}; workbook core.modified: {pf['core_modified']}\n"
               f"- Writer application: {pf['application']} {pf['app_version']}; ZIP OS field: {', '.join(pf['zip_create_system'])}; "
               f"lastModifiedBy present: {pf['lastModifiedBy_present']} (value not recorded, D3)\n"
               f"- Issued blank packet: `{issued[a].relative_to(R).as_posix()}` (SHA-256 {sha(issued[a])[:16]}…, unchanged)\n\n"
               "**Provenance: PENDING RESEARCHER CONFIRMATION.** The file was found in a Claude scratchpad folder on the researcher's "
               "computer (a dry-run copy of the issued packet, then filled and saved with Excel). The metadata cannot establish who entered "
               "the values (annotator directly, or researcher transcription). Self-declaration: not received in the repository.\n")
    (d / "RECEIPT.md").open("x", encoding="utf-8", newline="\n").write(receipt)
    rec["training_part2"][a] = {"source": str(src), "destination": dst.relative_to(R).as_posix(), "sha256": h0, "copy_verified": ok,
                                "provenance_fields": pf, "provenance_status": "PENDING RESEARCHER CONFIRMATION",
                                "validation": training_validation(dst, issued[a])}
# ---- Calibration Round 1: search for returns (CALIBRATION_1 workbooks whose hash differs from the issued blank) ----------
blank = {sha(R / f"phase2_v1/09_calibration_round1/{a}/CALIBRATION_1_{a}_ANNOTATION_WORKBOOK_draft-0.5.xlsx") for a in ("A3", "A4")}
import os
roots = [R, Path(os.environ["USERPROFILE"]) / "Downloads", Path(os.environ["USERPROFILE"]) / "Documents", Path(os.environ["USERPROFILE"]) / "OneDrive",
         Path(os.environ.get("TEMP", "")) / "claude"]
found = []
for root in roots:
    if not root.exists():
        continue
    for p in root.rglob("*.xlsx"):
        if any(x in p.parts for x in (".git", "venv", ".venv")):
            continue
        try:
            if p.name.startswith("~$"):
                continue
            wb = openpyxl.load_workbook(p, read_only=True)
            if "Items" in wb.sheetnames and "Instructions" in wb.sheetnames:
                rnd = None
                for row in wb["Instructions"].iter_rows(values_only=True):
                    if row and row[0] == "Round":
                        rnd = row[1]
                if rnd == "CALIBRATION_1" and sha(p) not in blank:
                    found.append(str(p))
            wb.close()
        except Exception:
            continue
rec["calibration_round1"] = {"status": "FOUND" if found else "NOT FOUND", "files": found,
                             "searched": [str(r) for r in roots if r.exists()],
                             "rule": "workbook with sheets Instructions+Items whose Instructions 'Round' = CALIBRATION_1 and whose SHA-256 differs from both issued blanks"}
# ---- Pilot Round 1: classify only (already preserved) -----------------------------------------------------------------
for f in sorted((R / "stage1_pilot_reliability/returned").glob("*.xlsx")):
    rec["pilot_round1"][f.name] = {"path": f.relative_to(R).as_posix(), "sha256": sha(f), "provenance_fields": prov_fields(f),
                                   "classification": "PILOT ROUND 1 (draft-0.4) — preliminary; researcher-reported human annotation; "
                                                     "metadata discrepancy unresolved (PRIOR-04); not formal reliability evidence"}
json.dump(rec, open(OUT / "HUMAN_RETURNS_PRESERVATION_AND_CLASSIFICATION.json", "x"), indent=1)
print(json.dumps(rec, indent=1))
