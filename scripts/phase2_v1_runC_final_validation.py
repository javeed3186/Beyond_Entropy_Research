"""Phase 2 v1 - Run C: end-to-end reproducibility and integrity validation of Phase 2 v1.

Reruns every Phase 2 v1 generator into NEW scratch folders and compares the results with the stored
outputs; verifies all hash manifests; self-tests the reliability tool; checks dataset integrity,
preservation of all protected files, and git state. Modifies nothing. Writes one new folder:
phase2_v1/02_finalization/run_C_01/validation/ (refuses if it exists).

Usage:
  python scripts/phase2_v1_runC_final_validation.py --scratch EMPTY_DIR \
      --protected-before FILE --git-before FILE
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
FIN = ROOT / "phase2_v1" / "02_finalization"
RUN_A = FIN / "run_A_01"
RUN_B = FIN / "run_B_01"
RUN_C = FIN / "run_C_01"
UNITS = ROOT / "phase2_v1" / "01_units"
SOURCE = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
SOURCE_SHA = "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"
HEAD = "6cbdadd"
ALLOWED_NEW = ("?? scripts/phase2_v1_runC_", "?? scripts/phase2_v1_step3_unit_audit_recovered.py")


def sha(p: Path) -> str:
    d = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            d.update(c)
    return d.hexdigest()


def run(args, check=True):
    r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        raise RuntimeError(f"{args} failed:\n{r.stdout}\n{r.stderr}")
    return r


def xlsx(p: Path):
    return {k: v.fillna("").astype(str) for k, v in pd.read_excel(p, sheet_name=None, dtype=str).items()}


def compare_dir(stored: Path, fresh: Path, names, special=None):
    diffs = []
    for n in names:
        a, b = stored / n, fresh / n
        if not b.exists():
            diffs.append(f"missing in rerun: {n}")
            continue
        if n.endswith(".xlsx"):
            xa, xb = xlsx(a), xlsx(b)
            if xa.keys() != xb.keys() or any(not xa[k].equals(xb[k]) for k in xa):
                diffs.append(f"workbook content differs: {n}")
        elif special and n in special:
            if not special[n](a, b):
                diffs.append(f"content differs: {n}")
        elif sha(a) != sha(b):
            diffs.append(f"bytes differ: {n}")
    return diffs


def verify_manifest(folder: Path, manifest: str):
    bad = []
    for line in (folder / manifest).read_text("utf-8").splitlines():
        if not line.strip():
            continue
        h, p = line.split(None, 1)
        p = p.strip().lstrip("*")
        if sha(folder / p) != h:
            bad.append(p)
    return bad


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--protected-before", required=True)
    ap.add_argument("--git-before", required=True)
    a = ap.parse_args()
    scratch = Path(a.scratch).resolve()
    out = RUN_C / "validation"
    if out.exists():
        print(f"REFUSING: {out} exists")
        return 1
    if scratch.exists() and any(scratch.iterdir()):
        print(f"REFUSING: scratch not empty: {scratch}")
        return 1
    res = []

    def check(section, name, ok, detail=""):
        res.append((section, name, bool(ok), str(detail)))

    # ---- source and manifests
    check("Integrity", "Phase 2 source dataset hash unchanged", sha(SOURCE) == SOURCE_SHA)
    r = run(["scripts/phase2_v1_step1_provenance_manifest.py", "--verify"], check=False)
    check("Manifests", "Phase 2 v0 provenance manifest (315 files)", "VERIFICATION PASSED" in r.stdout)
    for name, folder, man in (("Run A", RUN_A, "RUN_A_OUTPUT_HASHES.sha256"),
                              ("Run B", RUN_B, "RUN_B_OUTPUT_HASHES.sha256"),
                              ("Strategy F run 02", RUN_A / "strategy_f_reproducible_run_02",
                               "OUTPUT_HASHES_PROVISIONAL.sha256")):
        bad = verify_manifest(folder, man)
        check("Manifests", f"{name} hash manifest", not bad, bad[:5])
    backup = Path(r"D:\Beyond_Entropy_Backups\phase2_v0\phase2_v0_backup_20261121T062615Z.zip")
    onedrive = Path.home() / "OneDrive" / "Beyond_Entropy_Backups" / "phase2_v0" / backup.name
    expected = "1045fdf7426d41497feb3a0c4bbcced0e80a9f32277fc9e26011d864a6651ee8"
    for label, p in (("D: backup", backup), ("OneDrive backup", onedrive)):
        check("Manifests", f"{label} archive hash", p.exists() and sha(p) == expected, str(p))

    # ---- Step 2
    s2 = scratch / "step2"
    run(["scripts/phase2_v1_step2_canonical_units.py", "--out", str(s2)])
    names = ["canonical_unit_table.csv", "near_duplicate_candidate_pairs.csv", "candidate_group_diagnostics.csv",
             "threshold_consequences.csv", "THRESHOLD_CONSEQUENCES_REPORT.md", "pair_review_key.csv",
             "RUN_RECORD.md", "pair_review_sheet_BLIND.xlsx"]
    d = compare_dir(UNITS, s2, names)
    check("Reproducibility", "Step 2 rerun matches stored outputs (8 files)", not d, d)

    # ---- Step 3 (recovered audit script): compare key numbers with the audit report
    s3 = scratch / "step3"
    run(["-I", "scripts/phase2_v1_step3_unit_audit_recovered.py", str(s3)])
    summ = json.loads((s3 / "summary.json").read_text("utf-8"))
    strat = pd.read_csv(s3 / "strategy_comparison.csv").set_index("strategy").units.to_dict()
    sf = pd.read_csv(s3 / "strategy_F.csv").set_index("strategy").units.to_dict()
    expect = {"links_B": 93, "links_D": 87, "links_B_unreviewed": 53, "quality_flagged_clusters": 26}
    got = {k: summ[k] for k in expect}
    units_expect = {"A_exact_only": 517, "B_cc_con050_same_event": 463, "C_complete_linkage_con050": 465,
                    "D_cc_con050_quality_excluded": 468}
    ok = got == expect and all(strat[k] == v for k, v in units_expect.items()) and \
        sf.get("F_content_containment_complete_linkage") == 467
    check("Reproducibility", "Step 3 audit rerun reproduces the audit report's figures",
          ok, {"links": got, "units": strat, "F": sf})

    # ---- Step 4 (run 01)
    s4 = scratch / "run01"
    run(["scripts/phase2_v1_step4_strategy_f_units.py", "--out", str(s4)])
    r01 = UNITS / "strategy_f_reproducible_run_01"
    d = compare_dir(r01, s4, sorted(p.name for p in r01.iterdir()))
    check("Reproducibility", "Step 4 run 01 rerun byte-identical (10 files)", not d, d)

    # ---- Run A
    ra = scratch / "runA"
    r02 = ra / "strategy_f_reproducible_run_02"
    run(["scripts/phase2_v1_runA_strategy_f_run02.py", "--out", str(r02)])
    run(["scripts/phase2_v1_runA_review_package.py", "--run02", str(r02), "--out", str(ra)])
    sr02 = RUN_A / "strategy_f_reproducible_run_02"
    d = compare_dir(sr02, r02, sorted(p.name for p in sr02.iterdir()))
    check("Reproducibility", "Run A Strategy F run 02 rerun byte-identical (13 files)", not d, d)

    def same_summary(x, y):
        jx, jy = json.loads(x.read_text("utf-8")), json.loads(y.read_text("utf-8"))
        for j in (jx, jy):
            j["input_hashes"] = {k: v for k, v in j["input_hashes"].items() if not k.startswith("<run02>")}
        return jx == jy
    pkg_files = [str(p.relative_to(RUN_A)) for sub in ("review_packets", "review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE",
                                                       "analysis", "dataset", "sampling")
                 for p in sorted((RUN_A / sub).iterdir())]
    d = compare_dir(RUN_A, ra, pkg_files, {str(Path("analysis") / "runA_package_summary.json"): same_summary})
    check("Reproducibility", f"Run A review package rerun identical ({len(pkg_files)} files)", not d, d)

    # ---- Run B
    rb = scratch / "runB"
    run(["scripts/phase2_v1_runB_annotation_audit.py", "--out", str(rb)])
    gen = ["ANNOTATION_COMPLETENESS_AUDIT.csv", "ANNOTATION_PROVENANCE_AUDIT.csv", "DUPLICATE_LABEL_CONFLICTS.csv",
           "ANNOTATION_ISSUES_REGISTER.csv", "CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv", "run_B_audit_summary.json"]
    d = compare_dir(RUN_B, rb, gen)
    check("Reproducibility", "Run B audit rerun byte-identical (6 generated files)", not d, d)

    # ---- overwrite refusal (every generator)
    for script, args in (("scripts/phase2_v1_step2_canonical_units.py", []),
                         ("scripts/phase2_v1_step4_strategy_f_units.py", []),
                         ("scripts/phase2_v1_runA_strategy_f_run02.py", []),
                         ("scripts/phase2_v1_runA_review_package.py", []),
                         ("scripts/phase2_v1_runB_annotation_audit.py", [])):
        r = run([script, *args], check=False)
        check("Safety", f"{Path(script).name} refuses to overwrite existing output",
              r.returncode == 1 and "REFUSING" in r.stdout)

    # ---- reliability tool
    r = run(["scripts/phase2_v1_runC_krippendorff_alpha.py", "--selftest"], check=False)
    check("Reliability tool", "self-test (published example, cross-check, edge cases, deterministic bootstrap)",
          r.returncode == 0 and "SELF-TEST PASSED" in r.stdout, r.stdout.strip().splitlines()[-1] if r.stdout else "")
    bad_csv = scratch / "ai_labels_should_be_refused.csv"
    with bad_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["canonical_unit_id", "annotator_id", "construct", "value", "annotation_provenance"])
        for u in range(5):
            for ann in ("a1", "a2"):
                w.writerow([f"U{u}", ann, "S", u % 3, "AI_ASSISTED"])
    r = run(["scripts/phase2_v1_runC_krippendorff_alpha.py", "--data", str(bad_csv), "--construct", "S",
             "--metric", "ordinal"], check=False)
    check("Reliability tool", "refuses non-independent (AI-assisted) input", r.returncode == 1 and "REFUSING" in r.stdout)
    check("Reliability tool", "no reliability statistic computed on Phase 2 data",
          not any((RUN_C / n).exists() for n in ("alpha_results.csv", "reliability_results.csv")))

    # ---- dataset-level integrity across outputs
    src = pd.read_csv(SOURCE, low_memory=False, dtype={"record_id": str})
    ids = sorted(src.record_id)
    for label, p, col in (("Step 2 unit table", UNITS / "canonical_unit_table.csv", "record_id"),
                          ("Run A review-pending dataset", RUN_A / "dataset" / "CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", "record_id"),
                          ("Run B completeness audit", RUN_B / "ANNOTATION_COMPLETENESS_AUDIT.csv", "record_id")):
        t = pd.read_csv(p, dtype={col: str}, keep_default_na=False)
        check("Integrity", f"{label}: all 759 source IDs exactly once", sorted(t[col]) == ids and t[col].is_unique)
    ds = pd.read_csv(RUN_A / "dataset" / "CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", dtype={"record_id": str},
                     keep_default_na=False).set_index("record_id")
    s = src.set_index("record_id")
    check("Integrity", "source text, events, v0 eligibility preserved in the review-pending dataset", all(
        (("" if pd.isna(s.at[i, "full_article_text"]) else s.at[i, "full_article_text"]) == ds.at[i, "source_text_unmodified"]
        and s.at[i, "event_id"] == ds.at[i, "event_id"]
        and s.at[i, "final_eligibility_decision"] == ds.at[i, "v0_final_eligibility_decision"]) for i in s.index))
    check("Integrity", "no researcher decision fabricated in the review-pending dataset",
          ds.researcher_unit_decision.eq("").all() and ds.researcher_decision_source.eq("NONE").all())
    for wb, cols in (("01_PAIR_REVIEW_BLIND.xlsx", ["decision", "rationale", "confidence", "reviewer", "review_date"]),
                     ("02_TEXT_QUALITY_REVIEW.xlsx", ["quality_decision", "rationale"]),
                     ("03_EVENT_RELEVANCE_REVIEW.xlsx", ["relevance_decision", "rationale"])):
        sh = xlsx(RUN_A / "review_packets" / wb)["Review"]
        check("Integrity", f"{wb}: all researcher decision fields still blank", all(sh[c].eq("").all() for c in cols))

    # ---- preservation and repository
    before = {}
    for line in Path(a.protected_before).read_text("utf-8").splitlines():
        if line.strip():
            h, p = line.split(None, 1)
            before[p.strip().lstrip("*").lstrip("./")] = h
    changed = [p for p, h in before.items() if not (ROOT / p).exists() or sha(ROOT / p) != h]
    check("Preservation", f"all {len(before)} files in the start-of-Run-C snapshot unchanged", not changed, changed[:10])
    head = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check("Repository", "git HEAD unchanged (no commit)", head == HEAD, head)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    st0 = Path(a.git_before).read_text("utf-8").splitlines()
    check("Repository", "tracked-file changes identical to start of Run C",
          sorted(l for l in st if not l.startswith("??")) == sorted(l for l in st0 if not l.startswith("??")))
    check("Repository", "nothing staged", not any(l[0] not in " ?" for l in st))
    new = sorted(set(st) - set(st0))
    check("Repository", "new untracked entries are only Run C scripts and the recovered Step 3 script",
          all(l.startswith(ALLOWED_NEW) for l in new), new)

    # ---- write
    out.mkdir()
    n_fail = sum(not x[2] for x in res)
    lines = ["# Phase 2 v1 — Final Validation (Run C)", "",
             "Generated by `scripts/phase2_v1_runC_final_validation.py`. Workbooks are compared by cell content "
             "(.xlsx files embed save times); all other files byte-for-byte unless noted.", "",
             "| Section | Check | Result | Detail |", "|---|---|---|---|"]
    lines += [f"| {s_} | {n} | {'PASS' if ok else 'FAIL'} | {'' if ok else d_.replace('|', '/')[:300]} |"
              for s_, n, ok, d_ in res]
    lines += ["", f"**{len(res) - n_fail} of {len(res)} checks passed.**", ""]
    with (out / "PHASE2_FINAL_VALIDATION_RESULTS.md").open("x", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    with (out / "protected_files_snapshot_before_run_C.sha256").open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(Path(a.protected_before).read_text("utf-8"))
    for s_, n, ok, d_ in res:
        print(f"{'PASS' if ok else 'FAIL'} [{s_}] {n} {'' if ok else d_}")
    print(f"{len(res) - n_fail}/{len(res)} passed")
    return 0 if n_fail == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
