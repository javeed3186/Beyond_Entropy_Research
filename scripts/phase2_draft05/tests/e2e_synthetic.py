"""End-to-end SYNTHETIC run of the draft-0.5 tools: python -I -B e2e_synthetic.py OUT_DIR

All data are invented (SYNTH_ IDs, 'SYNTHETIC TEST ARTICLE' texts, SYNTH_ rounds). The numbers produced say
nothing about the study. Steps: synthetic frame+dataset -> read-only copies -> CALIBRATION round for 3 annotators
(build, fill, intake with verified archive copy, convert, alpha, final-calibration round analysis, sample-size
projection, N status) -> RELIABILITY round (random + enriched strata, a deliberately defective return, adjudication
of D disagreements, alpha refusal of the adjudicated file, D-collapse evaluation). Writes E2E_LOG.md.
"""
import csv
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
RO = Path(os.environ["P2_REF_DIR"]) if os.environ.get("P2_REF_DIR") else HERE.parent / "ro_copies"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import synth_fixtures as FX  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
log = ["# End-to-end SYNTHETIC run", "", "**SYNTHETIC TEST DATA - NOT REAL. No number here describes the study.**", ""]
failures = []


def run(tool, *args, expect=0, label=""):
    p = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / tool), *map(str, args)], capture_output=True,
                       text=True, encoding="utf-8")
    txt = (p.stdout + p.stderr).strip()
    ok = p.returncode == expect
    if not ok:
        failures.append(f"{label or tool}: exit {p.returncode}, expected {expect}")
    first = txt.splitlines()[:1]
    log.append(f"- {'OK ' if ok else 'FAIL'} `{tool} {label}` exit {p.returncode} (expected {expect})"
               + (f": {first[0][:220]}" if first else ""))
    return p.returncode, txt


def check(cond, what):
    log.append(f"- {'OK ' if cond else 'FAIL'} check: {what}")
    if not cond:
        failures.append(what)


# 1. fixtures and read-only copies -------------------------------------------------------------------
fx = FX.make_frame_and_dataset(out / "fixtures_src", 60, sets=("CALIBRATION", "RELIABILITY"))
ro = out / "fixtures_readonly_copy"
ro.mkdir()
frame, data = ro / "SYNTH_frame.csv", ro / "SYNTH_dataset.csv"
for src, dst in ((fx[0], frame), (fx[1], data)):
    shutil.copyfile(src, dst)
    os.chmod(dst, stat.S_IREAD)
check(not os.access(frame, os.W_OK) and not os.access(data, os.W_OK), "frame and dataset copies are read-only")
common = ["--frame", frame, "--dataset", data, "--template", RO / "04_ANNOTATION_WORKBOOK_TEMPLATE_draft-0.5_BLANK.xlsx",
          "--item-key-template", RO / "ITEM_KEY_TEMPLATE.csv", "--headline-branding", "strip",
          "--codebook-version", "draft-0.5"]
ANN = ["SYNTH_A1", "SYNTH_A2", "SYNTH_A3"]
PROFILE = {"SYNTH_A1": dict(noise=0.10, blank_rate=0.03), "SYNTH_A2": dict(noise=0.15, blank_rate=0.03),
           "SYNTH_A3": dict(noise=0.20, blank_rate=0.05, drop_span_rate=0.15, quote_yes_rate=0.4)}


def round_pipeline(rnd, setname, extra_build=(), defects=None):
    log.extend(["", f"## {rnd}", ""])
    b = out / f"build_{rnd}"
    run("build_packets_draft05.py", *common, "--set", setname, "--round", rnd, "--annotators", ",".join(ANN),
        "--seed", 777, "--out-dir", b, *extra_build, label=f"build {rnd}")
    run("build_packets_draft05.py", *common, "--set", setname, "--round", rnd, "--annotators", ",".join(ANN),
        "--seed", 777, "--out-dir", b, *extra_build, expect=2, label="rebuild into existing dir (must refuse)")
    man = b / "COORDINATOR" / f"BUILD_MANIFEST_{rnd}.json"
    key = b / "CONFIDENTIAL" / f"ITEM_KEY_{rnd}.csv"
    longs = []
    for a in ANN:
        issued = next((b / "ANNOTATOR_PACKETS" / a).glob("*.xlsx"))
        ret = out / "returns" / rnd / f"{a}_returned.xlsx"
        ret.parent.mkdir(parents=True, exist_ok=True)
        FX.fill_workbook(issued, ret, f"{rnd}|{a}", overrides=(defects or {}).get(a), **PROFILE[a])
        h0 = hashlib.sha256(ret.read_bytes()).hexdigest()
        idir = out / "intake" / rnd / a
        code, txt = run("intake_draft05.py", "--returned", ret, "--issued", issued, "--manifest", man, "--item-key", key,
                        "--annotator-id", a, "--round", rnd, "--declaration-signed", "YES",
                        "--declaration-all-answered", "YES", "--declaration-ai-tools", "NONE",
                        "--received-date", "2026-11-22", "--channel", "SYNTHETIC", "--out-dir", idir,
                        "--archive-copy-to", out / "returns_archive", "--safe-backup-module", RO / "phase2_safe_backup.py",
                        label=f"intake {a}")
        check(hashlib.sha256(ret.read_bytes()).hexdigest() == h0, f"{a} return unchanged by intake")
        rep = json.loads((idir / "INTAKE_REPORT.json").read_text("utf-8"))
        log.append(f"  - {a}: status {rep['status']}, counts {rep['counts']}")
        lp = out / "long" / rnd / f"{rnd}_{a}_long.csv"
        lp.parent.mkdir(parents=True, exist_ok=True)
        expect = 0 if rep["status"] in ("ACCEPTED", "ACCEPTED_WITH_NOTES") else 2
        run("convert_to_long_draft05.py", "--returned", ret, "--intake-report", idir / "INTAKE_REPORT.json",
            "--item-key", key, "--long-template", RO / "ANNOTATION_DATA_TEMPLATE_draft-0.5.csv",
            "--codebook-version", "draft-0.5", "--annotation-date", "2026-11-22", "--out", lp,
            "--sidecar-out", str(lp).replace("_long.csv", "_items_sidecar.csv"), expect=expect, label=f"convert {a}")
        if expect == 0:
            longs.append(lp)
    return b, key, longs


# 2. calibration round --------------------------------------------------------------------------------
b, key, longs = round_pipeline("SYNTH_CALIBRATION_1", "CALIBRATION")
check(len(longs) == 3, "three calibration returns converted")
code, txt = run("alpha_draft05.py", "--data", *longs, "--boot", 2000, "--out-json", out / "alpha_SYNTH_CALIBRATION_1.json",
                label="alpha calibration")
log += ["", "```", txt, "```"]
code, txt = run("round_analysis_draft05.py", "--data", *longs, "--item-key", key, "--stratum", "all",
                "--disagreement-template", RO / "coordinator_templates_rev_1347" / "04_DISAGREEMENT_LOG_TEMPLATE.csv", "--one-point-sample-n", 5,
                "--sample-seed", 31, "--final-calibration", "--boot", 2000, "--out-dir", out / "round_SYNTH_CALIBRATION_1",
                label="round analysis (final calibration)")
log += ["", "<details><summary>round analysis</summary>", "", txt, "", "</details>"]
code, txt = run("sample_size_and_N_draft05.py", "project", "--data", *longs, "--grid", "60,100,150", "--outer", 100,
                "--inner-boot", 500, "--boot", 2000, "--out-dir", out / "sample_size", label="sample-size projection")
log += ["", "```", txt, "```"]
run("sample_size_and_N_draft05.py", "n-status", "--data", *longs, "--main-n", "150", "--N-candidates", "10,20,30",
    "--boot", 2000, "--out-dir", out / "N_status", label="N status")

# 3. reliability round with strata, a defective return, adjudication ----------------------------------------
fr = list(csv.DictReader(open(frame, encoding="utf-8")))
rel_units = [r["canonical_unit_id"] for r in fr if r["exploratory_set"] == "RELIABILITY"]
ul = out / "SYNTH_reliability_units.csv"
with open(ul, "x", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["canonical_unit_id", "stratum"])
    for i, u in enumerate(rel_units):
        w.writerow([u, "enriched" if i % 6 == 0 else "random"])
b2, key2, longs2 = round_pipeline("SYNTH_RELIABILITY", "RELIABILITY", extra_build=("--units", ul))
# a deliberately defective extra return from SYNTH_A3 (S_head = 3): must be NOT_ACCEPTED, conversion refused
issued = next((b2 / "ANNOTATOR_PACKETS" / "SYNTH_A3").glob("*.xlsx"))
bad = out / "returns" / "SYNTH_RELIABILITY" / "SYNTH_A3_defective_resubmission.xlsx"
FX.fill_workbook(issued, bad, "defective", overrides={(2, "S_head"): 3, (3, "minutes"): None})
run("intake_draft05.py", "--returned", bad, "--issued", issued, "--manifest",
    b2 / "COORDINATOR" / "BUILD_MANIFEST_SYNTH_RELIABILITY.json", "--item-key", key2, "--annotator-id", "SYNTH_A3",
    "--round", "SYNTH_RELIABILITY", "--declaration-signed", "YES", "--declaration-all-answered", "YES",
    "--declaration-ai-tools", "NONE", "--received-date", "2026-11-22", "--out-dir", out / "intake_defective",
    label="intake defective return")
rep = json.loads((out / "intake_defective" / "INTAKE_REPORT.json").read_text("utf-8"))
check(rep["status"] == "NOT_ACCEPTED", f"defective return NOT_ACCEPTED (got {rep['status']})")
run("convert_to_long_draft05.py", "--returned", bad, "--intake-report", out / "intake_defective" / "INTAKE_REPORT.json",
    "--item-key", key2, "--long-template", RO / "ANNOTATION_DATA_TEMPLATE_draft-0.5.csv", "--codebook-version",
    "draft-0.5", "--annotation-date", "2026-11-22", "--out", out / "defective_long.csv", expect=2,
    label="convert defective (must refuse)")
code, txt = run("round_analysis_draft05.py", "--data", *longs2, "--item-key", key2, "--stratum", "random",
                "--disagreement-template", RO / "coordinator_templates_rev_1347" / "04_DISAGREEMENT_LOG_TEMPLATE.csv", "--one-point-sample-n", 5,
                "--sample-seed", 32, "--boot", 2000, "--out-dir", out / "round_SYNTH_RELIABILITY_random",
                label="round analysis reliability (random stratum)")
log += ["", "<details><summary>reliability round analysis</summary>", "", txt, "", "</details>"]
run("round_analysis_draft05.py", "--data", *longs2, "--item-key", key2, "--stratum", "enriched",
    "--disagreement-template", RO / "coordinator_templates_rev_1347" / "04_DISAGREEMENT_LOG_TEMPLATE.csv", "--one-point-sample-n", 5,
    "--sample-seed", 32, "--boot", 500, "--out-dir", out / "round_SYNTH_RELIABILITY_enriched",
    label="round analysis reliability (enriched, separate)")
# synthetic adjudication of every D disagreement (median of the originals; adjudicator SYNTH_A9 = third annotator)
rows = []
for p in longs2:
    rows += list(csv.DictReader(open(p, encoding="utf-8")))
k = {r["canonical_unit_id"]: r["item_id"] for r in csv.DictReader(open(key2, encoding="utf-8"))}
byu = {}
for r in rows:
    if r["construct"] == "D":
        byu.setdefault(r["canonical_unit_id"], []).append(r["value"])
dec = out / "adjudication_input" / "SYNTH_decisions.csv"
dec.parent.mkdir()
n_dec = 0
with open(dec, "x", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["item_id", "construct", "adjudicated_value", "insufficient_evidence_code", "adjudication_method",
                "adjudicator_id", "adjudicator_blind_to_item", "rationale", "evidence_span", "date"])
    for u, vals in sorted(byu.items()):
        if len(set(vals)) > 1:
            sc = sorted(int(v) for v in vals if v != "")
            w.writerow([k[u], "D", sc[len(sc) // 2] if sc else "", "" if sc else "INSUFFICIENT_BODY", "third annotator",
                        "SYNTH_A9", "YES", "SYNTHETIC adjudication", "", "2026-11-22"])
            n_dec += 1
adj_dir = out / "adjudicated"
adj_dir.mkdir()
adj = adj_dir / "SYNTH_RELIABILITY_ADJUDICATED_D.csv"
run("adjudication_store_draft05.py", "--decisions", dec, "--originals", *longs2, "--item-key", key2,
    "--adjudication-template", RO / "coordinator_templates_rev_1347" / "05_ADJUDICATION_LOG_TEMPLATE.csv", "--out", adj, label=f"store {n_dec} adjudications")
run("adjudication_store_draft05.py", "--decisions", dec, "--originals", *longs2, "--item-key", key2,
    "--adjudication-template", RO / "coordinator_templates_rev_1347" / "05_ADJUDICATION_LOG_TEMPLATE.csv",
    "--out", longs2[0].parent / "SYNTH_ADJUDICATED_next_to_alpha_input.csv", expect=2,
    label="store next to alpha input (must refuse)")
run("alpha_draft05.py", "--data", adj, "--boot", 10, expect=2, label="alpha on adjudicated file (must refuse)")
run("alpha_draft05.py", "--data", *longs2, adj, "--boot", 10, expect=2, label="alpha on originals + adjudicated (must refuse)")
code, txt = run("sample_size_and_N_draft05.py", "evaluate-collapse", "--originals", *longs2, "--adjudicated", adj,
                "--item-key", key2, "--stratum", "all", "--N", 20, "--N-status", "provisional",
                "--out-dir", out / "D_collapse", label="evaluate D collapse (N = 20 provisional)")
log += ["", "```", txt, "```"]
log += ["", f"## Result: {'PASS' if not failures else 'FAIL'}", ""] + [f"- {f}" for f in failures]
with open(out / "E2E_LOG.md", "x", encoding="utf-8") as fh:
    fh.write("\n".join(log) + "\n")
print("\n".join(log[-3 - len(failures):]))
sys.exit(0 if not failures else 1)
