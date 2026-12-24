"""Calibration Round 1 — PROVISIONAL A3/A4 calibration analysis (2026-11-24).

Usage (repository root):  python -I -B scripts/phase2_cal1_provisional_analysis_20261124.py <NEW_OUTPUT_DIR>

Same procedure and parameters as the 2026-11-23 provisional run (decisions C02 A, C05 A, C09 B, C10 B, C11 B, C15 A,
C16 A, C21 A; one-point sample 10, sample seed 20261121, 10,000 bootstrap resamples, seed 20261121; outlet-mention
sensitivity; final-round rules shown only "IF round 1 is declared final"). Uses the INSTALLED tools.

Inputs (read only; hashes are checked before and after):
  A3: returned_ORIGINAL/A3/CALIBRATION_1_A3_ANNOTATION_WORKBOOK_draft-0.5.xlsx                 1bf9b780…
  A4: returned_ORIGINAL/A4_LATER_FILES_PRESERVED_20261123/packet_path_A4__3dbb6e20.xlsx         3dbb6e20…
      (provenance: PROVENANCE_STATEMENT_3dbb6e20_2026-11-24.md; ledger CAL1-A4-03)
  issued: A3/… (packet manifest c8699356…); ISSUED_BLANK_COPIES/A4_ISSUED_… (packet manifest 80d82508…)
Status of every output: PROVISIONAL — SELF-DECLARATIONS NOT VERIFIED; CALIBRATION — NOT FORMAL RELIABILITY.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

R = Path.cwd()
OUT = Path(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
B = R / "phase2_v1/09_calibration_round1"
T = R / "scripts/phase2_draft05/tools"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
DIS_TPL = R / "phase2_v1/07_annotation_package_PREP/COORDINATOR/04_DISAGREEMENT_LOG_TEMPLATE.csv"
LONG_TPL = R / "phase2_v1/04_codebook/templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv"
MAN, KEY = B / "COORDINATOR/BUILD_MANIFEST_CALIBRATION_1.json", B / "RESEARCHER_ONLY_CONFIDENTIAL/ITEM_KEY_CALIBRATION_1.csv"
INPUTS = {
    "A3": dict(ret=B / "returned_ORIGINAL/A3/CALIBRATION_1_A3_ANNOTATION_WORKBOOK_draft-0.5.xlsx",
               sha="1bf9b7800cbf69a591e2968defe578f61b740b62dab5609a8ec22edfc422b069",
               iss=B / "A3/CALIBRATION_1_A3_ANNOTATION_WORKBOOK_draft-0.5.xlsx",
               iss_sha="c8699356049b9f93d60cfae042bef7e5b923f3854b0b3904f4cdcde8aa40802b",
               received="2026-11-22", channel="researcher upload (saved over the issued packet, then preserved)"),
    "A4": dict(ret=B / "returned_ORIGINAL/A4_LATER_FILES_PRESERVED_20261123/packet_path_A4__3dbb6e20.xlsx",
               sha="3dbb6e20ce3a86a4982d986ac6225ce10f156e1dd17656353d92adaef40e6503",
               iss=B / "ISSUED_BLANK_COPIES/A4_ISSUED_CALIBRATION_1_A4_ANNOTATION_WORKBOOK_draft-0.5.xlsx",
               iss_sha="80d82508b1246195c8dc6f4b12c3c4a7b23b349b83871421b3dcdfca1c362110",
               received="2026-11-24", channel="WhatsApp (researcher statement 2026-11-24); renamed for upload"),
}
SEED_SAMPLE, SEED_BOOT, N1, BOOT = 20261121, 20261121, 10, 10000
LABEL = "PROVISIONAL — SELF-DECLARATIONS NOT VERIFIED; CALIBRATION — NOT FORMAL RELIABILITY"
log = []


def run(args, label):
    p = subprocess.run([sys.executable, "-I", "-B", *map(str, args)], capture_output=True, text=True, encoding="utf-8", cwd=R)
    log.append({"step": label, "exit": p.returncode, "stdout_tail": p.stdout[-1500:], "stderr_tail": p.stderr[-800:]})
    if p.returncode:
        (OUT / "RUN_LOG.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
        sys.exit(f"STOP at {label}: {p.stdout[-600:]} {p.stderr[-600:]}")
    return p.stdout


def main():
    for a, x in INPUTS.items():
        if sha(x["ret"]) != x["sha"] or sha(x["iss"]) != x["iss_sha"]:
            sys.exit(f"STOP: input hash differs for {a}")
    OUT.mkdir(parents=True, exist_ok=False)
    longs = []
    for a, x in INPUTS.items():
        run([T / "intake_draft05.py", "--returned", x["ret"], "--issued", x["iss"], "--manifest", MAN, "--item-key", KEY,
             "--annotator-id", a, "--round", "CALIBRATION_1", "--declaration-pending", "--received-date", x["received"],
             "--channel", x["channel"], "--intake-by", "Claude Code (installed tools)", "--out-dir", OUT / f"intake/{a}"],
            f"intake {a}")
        lp = OUT / f"long/CALIBRATION_1_{a}_long_PROVISIONAL.csv"
        lp.parent.mkdir(exist_ok=True)
        run([T / "convert_to_long_draft05.py", "--returned", x["ret"], "--intake-report", OUT / f"intake/{a}/INTAKE_REPORT.json",
             "--item-key", KEY, "--long-template", LONG_TPL, "--codebook-version", "draft-0.5", "--annotation-date", x["received"],
             "--out", lp, "--sidecar-out", str(lp).replace("_long_", "_sidecar_")], f"convert {a}")
        longs.append(lp)
    br = (B / "RESEARCHER_ONLY_CONFIDENTIAL/BUILD_REPORT_CALIBRATION_1.md").read_text("utf-8")
    sec = br.split("## Identifying mentions", 1)[1]
    mention = sorted({l.split()[1] for l in sec.splitlines() if l.startswith("- U_")})
    mf = OUT / "OUTLET_MENTION_UNITS_CALIBRATION_1.csv"
    with open(mf, "x", encoding="utf-8", newline="") as fh:
        fh.write("canonical_unit_id\n" + "".join(u + "\n" for u in mention))
    common = ["--item-key", KEY, "--stratum", "all", "--disagreement-template", DIS_TPL, "--one-point-sample-n", N1,
              "--sample-seed", SEED_SAMPLE, "--boot", BOOT, "--seed", SEED_BOOT, "--allow-declaration-pending"]
    RA = T / "round_analysis_draft05.py"
    run([RA, "--data", *longs, *common, "--out-dir", OUT / "analysis_all_units"], "round analysis: all units")
    run([RA, "--data", *longs, *common, "--units-file", mf, "--out-dir", OUT / "sensitivity_outlet_mention"], "with outlet mention")
    run([RA, "--data", *longs, *common, "--exclude-units-file", mf, "--out-dir", OUT / "sensitivity_no_outlet_mention"], "without outlet mention")
    run([RA, "--data", *longs, *common, "--final-calibration", "--out-dir", OUT / "final_round_rules_IF_ROUND1_IS_FINAL"],
        "final-round rules (only if round 1 is declared final)")
    for a, x in INPUTS.items():
        if sha(x["ret"]) != x["sha"]:
            sys.exit(f"STOP: {a} input changed during the run")
    meta = {"label": LABEL, "script": Path(__file__).name, "script_sha256": sha(__file__),
            "tool_hashes": {p.name: sha(p) for p in sorted(T.glob("*.py"))},
            "inputs": {a: {"returned": str(x["ret"].relative_to(R)), "sha256": x["sha"], "issued_sha256": x["iss_sha"],
                           "received": x["received"], "channel": x["channel"]} for a, x in INPUTS.items()},
            "parameters": {"one_point_sample_n (C10)": N1, "sample_seed": SEED_SAMPLE, "boot": BOOT, "boot_seed": SEED_BOOT,
                           "outlet_mention_units": len(mention)},
            "decisions": "C02 A, C05 A, C09 B, C10 B, C11 B, C15 A, C16 A, C21 A; stopping rule = researcher review (not "
                         "mechanical); provisional route for unverified declarations (2026-11-23); ledger CAL1-A4-03",
            "steps": log}
    (OUT / "RUN_LOG.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    (OUT / "READ_FIRST.md").write_text(
        f"# {LABEL}\n\nCalibration Round 1, A3 (`1bf9b780…`) and A4 (`3dbb6e20…`). These are calibration results for "
        "codebook review. They are **not** reliability results, not validation, and not ground truth. Self-declarations "
        "are not verified; A4 provenance rests on the researcher's statement of 2026-11-24 "
        "(`returned_ORIGINAL/A4_LATER_FILES_PRESERVED_20261123/PROVENANCE_STATEMENT_3dbb6e20_2026-11-24.md`).\n"
        "Supersedes nothing: `../analysis_PROVISIONAL_20261123/` (pasted A4 copy) stays as historical evidence and must "
        "not be cited.\n", encoding="utf-8")
    print((OUT / "analysis_all_units/ROUND_ANALYSIS.md").read_text("utf-8"))


if __name__ == "__main__":
    main()
