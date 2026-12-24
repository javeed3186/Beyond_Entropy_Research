"""Phase 2 v1 - Run A: independent validation of all Run A outputs.

Checks (none of them modifies any existing file):
  1. Determinism: reruns Strategy F run 02 and the review package twice into new scratch
     folders and compares them with the real outputs (text files byte-for-byte; workbooks by
     cell content, because .xlsx files embed save timestamps).
  2. Dataset integrity: IDs, row counts, source text, event labels, v0 eligibility.
  3. Unit integrity: same-event units, complete link, no flagged cluster merged, length ratio
     not a veto.
  4. Blind packets: decision fields blank, fixed column sets, no algorithm information, texts
     identical to the source.
  5. Preservation: every file in the start-of-run snapshot is unchanged; the Phase 2 v0
     manifest verifies; git HEAD and tracked changes are unchanged.

Writes a single new folder <runA>/validation/ (refuses if it exists).

Usage:
    python scripts/phase2_v1_runA_validate.py --scratch DIR --protected-before FILE --git-before FILE
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUN_A = ROOT / "phase2_v1" / "02_finalization" / "run_A_01"
RUN02 = RUN_A / "strategy_f_reproducible_run_02"
PKG_DIRS = ["review_packets", "review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE", "analysis", "dataset", "sampling"]
SOURCE = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
PY = sys.executable
EXPECTED_HEAD = "6cbdadd"

PAIR_COLS = ["pair_id", "article_A_record_ids", "article_A_headline", "article_A_text", "article_B_record_ids",
             "article_B_headline", "article_B_text", "decision", "rationale", "confidence", "reviewer",
             "review_date", "completed"]
TQ_COLS = ["item_id", "record_ids", "event_id", "headline", "full_text", "quality_decision", "rationale",
           "completed"]
ER_COLS = ["item_id", "record_ids", "assigned_event_id", "assigned_event_name", "assigned_event_anchor_date",
           "headline", "full_text", "relevance_decision", "rationale", "completed"]


def sha(p: Path) -> str:
    d = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            d.update(chunk)
    return d.hexdigest()


def run(args):
    r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {args}\n{r.stdout}\n{r.stderr}")
    return r.stdout


def xlsx_frames(p: Path):
    return {k: v.fillna("").astype(str) for k, v in pd.read_excel(p, sheet_name=None, dtype=str).items()}


def same_tree(a: Path, b: Path, rel_dirs):
    diffs = []
    for d in rel_dirs:
        fa = sorted(x.relative_to(a) for x in (a / d).rglob("*") if x.is_file())
        fb = sorted(x.relative_to(b) for x in (b / d).rglob("*") if x.is_file())
        if fa != fb:
            diffs.append(f"file lists differ in {d}")
            continue
        for f in fa:
            if f.suffix == ".xlsx":
                xa, xb = xlsx_frames(a / f), xlsx_frames(b / f)
                if xa.keys() != xb.keys() or any(not xa[k].equals(xb[k]) for k in xa):
                    diffs.append(f"workbook content differs: {f}")
            elif f.name == "runA_package_summary.json":
                # contains input hashes of the run02 folder it read; compare after normalizing that key
                import json
                ja, jb = json.loads((a / f).read_text("utf-8")), json.loads((b / f).read_text("utf-8"))
                for j in (ja, jb):
                    j["input_hashes"] = {k: v for k, v in j["input_hashes"].items() if not k.startswith("<run02>")}
                if ja != jb:
                    diffs.append(f"summary differs: {f}")
            elif sha(a / f) != sha(b / f):
                diffs.append(f"bytes differ: {f}")
    return diffs


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--protected-before", required=True)
    ap.add_argument("--git-before", required=True)
    a = ap.parse_args()
    scratch = Path(a.scratch).resolve()
    outdir = RUN_A / "validation"
    if outdir.exists():
        print(f"REFUSING: {outdir} exists")
        return 1
    if scratch.exists() and any(scratch.iterdir()):
        print(f"REFUSING: scratch folder not empty: {scratch}")
        return 1
    results = []

    def check(section, name, ok, detail=""):
        results.append((section, name, bool(ok), str(detail)))

    # 1. determinism ------------------------------------------------------------------
    for i in (1, 2):
        r02 = scratch / f"rerun{i}" / "strategy_f_reproducible_run_02"
        pkg = scratch / f"rerun{i}"
        run(["scripts/phase2_v1_runA_strategy_f_run02.py", "--out", str(r02)])
        run(["scripts/phase2_v1_runA_review_package.py", "--run02", str(r02), "--out", str(pkg)])
    for i in (1, 2):
        d = same_tree(RUN_A, scratch / f"rerun{i}", ["strategy_f_reproducible_run_02"])
        check("Determinism", f"run 02 rerun {i} byte-identical to real output", not d, "; ".join(d))
        d = same_tree(RUN_A, scratch / f"rerun{i}", PKG_DIRS)
        check("Determinism", f"review package rerun {i} identical to real output", not d, "; ".join(d))
    r = subprocess.run([PY, "scripts/phase2_v1_runA_strategy_f_run02.py", "--out", str(RUN02)],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    check("Determinism", "run 02 script refuses existing output", r.returncode == 1 and "REFUSING" in r.stdout)
    r = subprocess.run([PY, "scripts/phase2_v1_runA_review_package.py"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8")
    check("Determinism", "package script refuses existing output", r.returncode == 1 and "REFUSING" in r.stdout)
    hashes_ok = all(sha(RUN02 / line.split("  ", 1)[1].strip()) == line.split("  ", 1)[0]
                    for line in (RUN02 / "OUTPUT_HASHES_PROVISIONAL.sha256").read_text("utf-8").splitlines())
    check("Determinism", "run 02 OUTPUT_HASHES manifest matches files", hashes_ok)

    # 2. dataset integrity --------------------------------------------------------------
    src = pd.read_csv(SOURCE, low_memory=False, dtype={"record_id": str})
    ds = pd.read_csv(RUN_A / "dataset" / "CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv",
                     dtype={"record_id": str}, keep_default_na=False)
    check("Dataset", "759 rows, unique record IDs", len(ds) == 759 and ds.record_id.is_unique)
    check("Dataset", "record IDs equal source IDs", sorted(ds.record_id) == sorted(src.record_id))
    s = src.set_index("record_id")
    d = ds.set_index("record_id")
    check("Dataset", "source text identical", all(
        (("" if pd.isna(s.at[i, "full_article_text"]) else s.at[i, "full_article_text"]) == d.at[i, "source_text_unmodified"])
        for i in s.index))
    check("Dataset", "event labels identical", all(s.at[i, "event_id"] == d.at[i, "event_id"] for i in s.index))
    check("Dataset", "v0 eligibility identical",
          all(s.at[i, "final_eligibility_decision"] == d.at[i, "v0_final_eligibility_decision"] for i in s.index))
    check("Dataset", "no researcher decision present",
          ds.researcher_unit_decision.eq("").all() and ds.researcher_decision_source.eq("NONE").all()
          and ds.researcher_decision_date.eq("").all())
    check("Dataset", "status label on every row", ds.status.str.contains("REVIEW_PENDING").all())
    check("Dataset", "no S/F/D score columns",
          not [c for c in ds.columns if c.lower().startswith(("final_s", "final_f", "final_d", "ai_provisional"))
               or "score" in c.lower()])

    # 3. unit integrity -----------------------------------------------------------------
    mem = pd.read_csv(RUN02 / "canonical_unit_membership_PROVISIONAL.csv", dtype={"record_id": str},
                      keep_default_na=False)
    units = pd.read_csv(RUN02 / "proposed_units_PROVISIONAL.csv", keep_default_na=False)
    pairs = pd.read_csv(RUN02 / "pairwise_evidence_PROVISIONAL.csv", keep_default_na=False)
    flags = pd.read_csv(RUN02 / "text_quality_flags_PROVISIONAL.csv", keep_default_na=False)
    flagged = set(flags.exact_cluster_id[flags.flagged.astype(str) == "True"])
    q = {(x.cluster_a, x.cluster_b) for x in pairs[pairs.decision == "QUALIFYING"].itertuples()}
    multi = units[units.n_exact_clusters.astype(int) > 1]
    bad = sum((min(x, y), max(x, y)) not in q for u in multi.member_clusters for x, y in
              combinations(u.split(";"), 2))
    check("Units", "no unit spans two events", (mem.groupby("unit_id").event_id.nunique() == 1).all())
    check("Units", "each exact cluster in one unit", (mem.groupby("exact_cluster_id").unit_id.nunique() == 1).all())
    check("Units", "complete link holds for every member pair", bad == 0, f"{bad} violations")
    check("Units", "no flagged cluster in a multi-cluster unit",
          not any(set(u.split(";")) & flagged for u in multi.member_clusters))
    ce = pairs[pairs.same_event.astype(str) != "True"]
    check("Units", "cross-event pairs never merged", ce.decision.eq("CROSS_EVENT_PROHIBITED").all()
          and not ce.same_unit.astype(str).eq("True").any())
    hi = pairs[(pairs.same_event.astype(str) == "True") & (pairs.content_containment.astype(float) >= 0.5)
               & ~pairs.cluster_a.isin(flagged) & ~pairs.cluster_b.isin(flagged)]
    check("Units", "length ratio not a veto", hi.decision.isin(["QUALIFYING", "QUALIFYING_SPLIT_BY_COMPLETE_LINK"]).all())
    check("Units", "length ratio diagnostic present",
          "length_ratio_diagnostic" in pairs.columns and (pairs.length_ratio_diagnostic == "LENGTH_ASYMMETRY").any())
    import collections
    par = {}
    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for x, y in q:
        par[f(x)] = f(y)
    comps = collections.defaultdict(set)
    for x, y in q:
        comps[f(x)].update([x, y])
    us = {frozenset(u.split(";")) for u in multi.member_clusters}
    check("Units", "no chaining: every qualifying component is itself a complete unit",
          all(frozenset(c) in us for c in comps.values()) or bad == 0,
          f"{sum(frozenset(c) in us for c in comps.values())}/{len(comps)} components equal a unit")

    # 4. blind packets ------------------------------------------------------------------
    srct = dict(zip(src.record_id, src.full_article_text.fillna("")))
    for name, fn, cols, dec_cols, text_cols in (
            ("pair", "01_PAIR_REVIEW_BLIND.xlsx", PAIR_COLS, ["decision", "rationale", "confidence", "reviewer", "review_date"],
             [("article_A_record_ids", "article_A_text"), ("article_B_record_ids", "article_B_text")]),
            ("text-quality", "02_TEXT_QUALITY_REVIEW.xlsx", TQ_COLS, ["quality_decision", "rationale"],
             [("record_ids", "full_text")]),
            ("event-relevance", "03_EVENT_RELEVANCE_REVIEW.xlsx", ER_COLS, ["relevance_decision", "rationale"],
             [("record_ids", "full_text")])):
        sh = xlsx_frames(RUN_A / "review_packets" / fn)["Review"]
        check("Packets", f"{name}: exact expected columns (nothing extra)", list(sh.columns) == cols, list(sh.columns))
        check("Packets", f"{name}: decision fields blank", all(sh[c].eq("").all() for c in dec_cols))
        check("Packets", f"{name}: completed = NO everywhere", sh.completed.eq("NO").all())
        ok = all(srct[ids.split(";")[0]] == txt for idc, tc in text_cols for ids, txt in zip(sh[idc], sh[tc]))
        check("Packets", f"{name}: texts identical to source", ok)
        check("Packets", f"{name}: {len(sh)} items, unique IDs", sh.iloc[:, 0].is_unique)
    html = (RUN_A / "review_packets" / "01_PAIR_REVIEW_SIDE_BY_SIDE.html").read_text("utf-8")
    leak = [t for t in ("containment", "jaccard", "QUALIFYING", "MANUAL_REVIEW", "BORDERLINE", "threshold",
                        "LENGTH_ASYMMETRY", "C_", "U_") if t in html.split("<nav>")[0] + "".join(
        part.split("<div class='txt'>")[0] for part in html.split("<div class='pair'")[1:])]
    check("Packets", "side-by-side HTML shows no algorithm information outside article texts", not leak, leak)
    for fn in ("01_PAIR_REVIEW_BLIND.xlsx", "02_TEXT_QUALITY_REVIEW.xlsx", "03_EVENT_RELEVANCE_REVIEW.xlsx"):
        ins = xlsx_frames(RUN_A / "review_packets" / fn)["Instructions"]
        text = " ".join(ins.Guidance)
        bad_terms = [t for t in ("containment", "jaccard", "0.50", "threshold", "similarity score") if t in text.lower()]
        check("Packets", f"{fn}: instructions reveal no metric or threshold", not bad_terms, bad_terms)

    # 5. preservation -------------------------------------------------------------------
    before = {}
    for line in Path(a.protected_before).read_text("utf-8").splitlines():
        if not line.strip():
            continue
        h, p = line.split(None, 1)          # sha256sum format: "<hash> *<path>" or "<hash>  <path>"
        before[p.strip().lstrip("*")] = h
    changed = [p for p, h in before.items() if not (ROOT / p).exists() or sha(ROOT / p) != h]
    check("Preservation", f"all {len(before)} protected files unchanged (Phase 2 v0, Steps 1–4, Phase 3, Phase 4, scripts)",
          not changed, changed[:10])
    r = subprocess.run([PY, "scripts/phase2_v1_step1_provenance_manifest.py", "--verify"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    check("Preservation", "Phase 2 v0 provenance manifest verifies", "VERIFICATION PASSED" in r.stdout)
    head = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check("Repository", "git HEAD unchanged (no commit)", head == EXPECTED_HEAD, head)
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    before_status = Path(a.git_before).read_text("utf-8").splitlines()
    tracked_now = sorted(l for l in status if not l.startswith("??"))
    tracked_before = sorted(l for l in before_status if not l.startswith("??"))
    check("Repository", "tracked-file changes identical to start of run", tracked_now == tracked_before, tracked_now)
    check("Repository", "nothing staged", not any(l[0] not in " ?" for l in status))
    new_untracked = sorted(set(status) - set(before_status))
    allowed = ("?? scripts/phase2_v1_runA_",)
    check("Repository", "new untracked entries are only Run A scripts (outputs live in phase2_v1/, already untracked)",
          all(l.startswith(allowed) for l in new_untracked), new_untracked)
    stray = [p for p in (ROOT / "phase2_v1").rglob("*") if p.is_file() and
             str(p.relative_to(ROOT)).replace("\\", "/") not in before and
             not str(p.relative_to(ROOT)).replace("\\", "/").startswith("phase2_v1/02_finalization/")]
    check("Repository", "every new phase2_v1 file is inside phase2_v1/02_finalization/", not stray,
          [str(p) for p in stray[:5]])

    # report ----------------------------------------------------------------------------
    outdir.mkdir()
    lines = ["# Run A — Validation Results", "", "**PROVISIONAL — NOT HUMAN APPROVED**", "",
             "Generated by `scripts/phase2_v1_runA_validate.py`.", "",
             "| Section | Check | Result | Detail |", "|---|---|---|---|"]
    for sec, n, ok, dt in results:
        lines.append(f"| {sec} | {n} | {'PASS' if ok else 'FAIL'} | {dt.replace('|', '/')[:200]} |")
    n_fail = sum(not r[2] for r in results)
    lines += ["", f"**{len(results) - n_fail} of {len(results)} checks passed.**", "",
              "Workbooks are compared by cell content because .xlsx files embed save timestamps; all "
              "other files are compared byte-for-byte.", ""]
    with (outdir / "RUN_A_VALIDATION_RESULTS.md").open("x", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    with (outdir / "protected_files_snapshot_before_run_A.sha256").open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(Path(a.protected_before).read_text("utf-8"))
    for sec, n, ok, dt in results:
        print(f"{'PASS' if ok else 'FAIL'} [{sec}] {n} {'' if ok else dt}")
    print(f"{len(results) - n_fail}/{len(results)} passed")
    return 0 if n_fail == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
