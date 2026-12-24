"""Main-round sample-size projection for rule A2 and the D-collapse threshold N (protocol §6; codebook Part B §5).

Three sub-commands, each writing into a NEW --out-dir:

  project   (protocol §6.1-6.2) From final-calibration data (long format, an independent CALIBRATION round):
            per construct alpha + 95% bootstrap CI and category prevalences; analytic projection
                n_proj = ceil(n_cal * ((alpha - ci_lo) / (alpha - 0.667))^2)   (only if alpha >= 0.800)
            i.e. the n at which the lower CI distance shrinks (by 1/sqrt(n)) to alpha - 0.667; and a bootstrap
            confirmation: for each n in the grid, R outer resamples of n calibration units (with replacement),
            each with an inner percentile bootstrap (B resamples) -> share of outer resamples meeting rule A2
            ("assurance"). The protocol does not fix the assurance needed; with --assurance-target the smallest
            grid n reaching it is reported, otherwise no n is selected.

  n-status  (protocol §6.3; Part B §5.4) Reports what the codebook specifies for N and why the power
            simulation cannot be run as specified: it lists the missing parameters and records
            N = 20 as PROVISIONAL, NOT EMPIRICALLY JUSTIFIED (the protocol's fallback). Optionally adds a
            DESCRIPTIVE projection from calibration data: P(count of D = 2 units in a main sample of n < N) for
            given n and candidate N (binomial with the D = 2 prevalence bootstrapped over calibration units).
            This descriptive projection is NOT the power simulation and does not set N.

  evaluate-collapse  (Part B §5.4) Applies the rule to the final adjudicated main sample: final label per unit =
            adjudicated value where adjudicated, otherwise the unanimous original value (all annotators scored
            and agree); any unit with an unresolved disagreement -> refusal. Collapse D to 0 vs 1-2 iff the
            number of units with final D = 2 is < N.

Usage
  python -I -B sample_size_and_N_draft05.py project --data CAL_LONG.csv [--constructs S_head,S_body,D]
      [--grid 50,100,150,200] [--outer 200] [--inner-boot 1000] [--boot 10000] [--seed 20261121]
      [--assurance-target 0.8] --out-dir DIR
  python -I -B sample_size_and_N_draft05.py n-status [--data CAL_LONG.csv --main-n 150,200 --N-candidates 10,20,30]
      [--seed 20261121] --out-dir DIR
  python -I -B sample_size_and_N_draft05.py evaluate-collapse --originals MAIN_LONG.csv --adjudicated ADJ.csv
      --item-key KEY.csv --stratum random|enriched|all --N 20 --N-status provisional|simulated --out-dir DIR
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


def _load(name):
    p = Path(__file__).resolve().with_name(name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load("p2common_draft05")
AL = _load("alpha_draft05")
ADJ = _load("adjudication_store_draft05")

PROVISIONAL_N = 20
MISSING_N_PARAMETERS = [
    "the analysis whose power is simulated (which Stage 2 hypothesis/model uses D, and which contrast between the "
    "3-level and the collapsed coding is at stake)",
    "the effect size / alternative hypothesis to be detected",
    "the significance level of that analysis",
    "the target power",
    "the criterion that maps simulated power to N (e.g. smallest count of D = 2 units at which the 3-level "
    "analysis reaches the target power), and what happens if no count reaches it",
    "how calibration data enter the simulation (D = 2 prevalence only, or also annotator noise / the "
    "coincidence structure; prevalence from pooled annotator values, unit majority or researcher reference)",
    "the main-sample size and composition used (random only or random + enriched; Part B §5.4 says 'final "
    "adjudicated main sample')",
    "the number of simulation replications and seed",
]


def _units(rows, con):
    vals, _ = AL.units_for(rows, con)
    return [vals[u] for u in sorted(vals) if len(vals[u]) >= 2]


def _flat(units, cats):
    Cm, U = C.unit_contributions(units, cats)
    return Cm.reshape(U, len(cats) ** 2), U


def assurance(units, cats, metric, n, outer, inner, seed):
    flat, U = _flat(units, cats)
    K = len(cats)
    rng = np.random.default_rng(seed)
    passes, pts, los = 0, [], []
    for _ in range(outer):
        oc = rng.multinomial(n, np.full(U, 1.0 / U))                # outer sample: counts over calibration units
        point = C.alpha_from_o((oc @ flat).reshape(K, K), cats, metric)
        ic = rng.multinomial(n, oc / n, size=inner)                 # inner bootstrap of the outer sample
        est = C.alpha_from_o((ic @ flat).reshape(inner, K, K), cats, metric)
        est = np.sort(est[~np.isnan(est)])
        lo = float(est[int(0.025 * len(est))]) if len(est) else float("nan")
        pts.append(point)
        los.append(lo)
        if C.rule_a2(point, lo) == "PASS":
            passes += 1
    pts, los = np.array(pts), np.array(los)
    return {"n": n, "outer": outer, "inner_boot": inner, "assurance": passes / outer,
            "median_point": float(np.nanmedian(pts)) if np.isfinite(pts).any() else float("nan"),
            "median_ci_lo": float(np.nanmedian(los)) if np.isfinite(los).any() else float("nan"),
            "nan_outer": int(np.isnan(pts).sum())}


def cmd_project(a):
    rows, meta = AL.load_long(a.data)
    rinfo = C.parse_round(meta["annotation_round"])
    if not rinfo["base"].startswith("CALIBRATION"):
        raise C.Refusal("projection uses calibration data: the input round must be CALIBRATION_n")
    cons = [c.strip() for c in a.constructs.split(",")]
    bad = [c for c in cons if c not in C.CONSTRUCTS]
    if bad:
        raise C.Refusal(f"unknown constructs {bad}")
    grid = sorted({int(x) for x in a.grid.split(",")}) if a.grid else [50, 75, 100, 150, 200, 300]
    res = AL.analyse(rows, cons, a.boot, a.seed)
    out = C.mkdir_new(a.out_dir)
    table, lines = [], []
    summary = {"tool": "sample_size_and_N_draft05.py project", "run_utc": datetime.now(timezone.utc).isoformat(),
               "input": meta, "boot": a.boot, "seed": a.seed, "outer": a.outer, "inner_boot": a.inner_boot,
               "assurance_target": a.assurance_target, "constructs": {}}
    for r in res:
        con = r["construct"]
        cats = list(C.SCALES[con])
        units = _units(rows, con)
        ncal = len(units)
        allv = [v for u in units for v in u]
        prev = {str(c): (allv.count(c) / len(allv) if allv else float("nan")) for c in cats}
        al, lo = r["alpha"], r["ci95_lo"]
        if math.isnan(al) or math.isnan(lo):
            n_proj, why = None, "alpha or CI not estimable from calibration data"
        elif al < C.A2_POINT:
            n_proj, why = None, "point estimate < 0.800: rule A2 cannot be met by a larger sample if alpha stays"
        elif lo >= C.A2_CI_LOWER:
            n_proj, why = ncal, "calibration CI lower bound already >= 0.667 at the calibration size"
        else:
            n_proj = math.ceil(ncal * ((al - lo) / (al - C.A2_CI_LOWER)) ** 2)
            why = "analytic 1/sqrt(n) scaling of the lower CI distance"
        g = sorted(set(grid + ([n_proj] if n_proj else [])))
        conf = [assurance(units, cats, C.METRIC[con], n, a.outer, a.inner_boot, a.seed + i)
                for i, n in enumerate(g)] if ncal >= 2 else []
        chosen = None
        if a.assurance_target is not None:
            ok = [c["n"] for c in conf if c["assurance"] >= a.assurance_target]
            chosen = min(ok) if ok else None
        summary["constructs"][con] = {"alpha": al, "ci95_lo": lo, "ci95_hi": r["ci95_hi"], "n_cal_units": ncal,
                                      "prevalence_pooled_values": prev, "n_proj": n_proj, "n_proj_basis": why,
                                      "bootstrap_confirmation": conf, "n_selected_at_target": chosen}
        for c in conf:
            table.append([con, C.fmt(al), C.fmt(lo), ncal, n_proj or "", c["n"], c["outer"], c["inner_boot"],
                          C.fmt(c["assurance"], 3), C.fmt(c["median_point"]), C.fmt(c["median_ci_lo"]),
                          c["nan_outer"]])
        lines.append(f"- {con}: alpha {C.fmt(al)} (CI lo {C.fmt(lo)}), n_cal {ncal}, n_proj "
                     f"{n_proj if n_proj else 'n/a'} ({why}); selected at target: {chosen if chosen else 'none'}")
    C.write_csv_exclusive(out / "SAMPLE_SIZE_PROJECTION.csv",
                          ["construct", "alpha_cal", "ci_lo_cal", "n_cal_units", "n_proj_analytic", "n_grid", "outer",
                           "inner_boot", "assurance_rule_A2", "median_point", "median_ci_lo", "outer_nan"], table)
    C.write_json_exclusive(out / "SAMPLE_SIZE_PROJECTION.json", summary)
    md = ["# Sample-size projection for rule A2", ""]
    if meta["synthetic"]:
        md += ["**SYNTHETIC TEST DATA - NOT REAL.**", ""]
    md += [f"Input `{meta['file']}` sha256 `{meta['sha256']}`, round {meta['annotation_round']}. Seed {a.seed}.",
           "", *lines, "",
           "Assurance = share of outer resamples (n calibration units drawn with replacement) whose point alpha >= "
           "0.800 and inner-bootstrap CI lower bound >= 0.667. The protocol does not state the assurance required; "
           f"target used: {a.assurance_target}. With small calibration samples the projection itself is uncertain."]
    C.write_text_exclusive(out / "SAMPLE_SIZE_PROJECTION.md", "\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def cmd_n_status(a):
    desc = None
    if a.data:
        rows, meta = AL.load_long(a.data)
        rinfo = C.parse_round(meta["annotation_round"])
        if not rinfo["base"].startswith("CALIBRATION"):
            raise C.Refusal("calibration data required (CALIBRATION_n round)")
        vals, _ = AL.units_for(rows, "D")
        units = [vals[u] for u in sorted(vals) if vals[u]]
        if not units:
            raise C.Refusal("no scored D values in the calibration data")
        allv = [v for u in units for v in u]
        p_hat = allv.count(2) / len(allv)
        rng = np.random.default_rng(a.seed)
        U = len(units)
        cnt2 = np.array([u.count(2) for u in units], dtype=float)
        tot = np.array([len(u) for u in units], dtype=float)
        idx = rng.integers(0, U, size=(a.boot, U))
        p_bs = cnt2[idx].sum(1) / tot[idx].sum(1)
        mains = [int(x) for x in a.main_n.split(",")] if a.main_n else []
        Ns = [int(x) for x in a.N_candidates.split(",")] if a.N_candidates else []
        grid = []
        for n in mains:
            for N in Ns:
                draws = rng.binomial(n, p_bs)
                grid.append({"main_n": n, "N": N, "P_count_D2_below_N": float((draws < N).mean())})
        desc = {"label": "DESCRIPTIVE ONLY - not the power simulation of Part B §5.4; does not set N",
                "input": meta, "prevalence_D2_pooled_values": p_hat,
                "prevalence_D2_boot_ci95": [float(np.quantile(p_bs, 0.025)), float(np.quantile(p_bs, 0.975))],
                "boot": a.boot, "seed": a.seed, "grid": grid}
    status = {"tool": "sample_size_and_N_draft05.py n-status", "date": datetime.now(timezone.utc).date().isoformat(),
              "rule": "Part B §5.4: D is analysed as aligned (0) vs misaligned (1-2) if, in the final adjudicated "
                      "main sample, fewer than N units have D = 2. N is set by a power simulation using calibration "
                      "data, before the main round. If the simulation cannot be run, N = 20 is used as a provisional "
                      "value; it is not empirically justified and is reported as such.",
              "power_simulation_run": False,
              "reason": "the codebook and protocol do not specify the parameters needed to define the simulation",
              "missing_parameters": MISSING_N_PARAMETERS,
              "N": PROVISIONAL_N, "N_status": "PROVISIONAL - NOT EMPIRICALLY JUSTIFIED",
              "descriptive_projection": desc}
    out = C.mkdir_new(a.out_dir)
    C.write_json_exclusive(out / "D_COLLAPSE_N_STATUS.json", status)
    md = ["# D collapse threshold N - status", "",
          f"**N = {PROVISIONAL_N} (PROVISIONAL, NOT EMPIRICALLY JUSTIFIED).** Power simulation not run: the rule "
          "does not specify the parameters below. Recorded " + status["date"] + ".", "", "Missing parameters:", ""]
    md += [f"{i}. {p}" for i, p in enumerate(MISSING_N_PARAMETERS, 1)]
    if desc:
        md += ["", "## Descriptive projection (not the power simulation)", "",
               ("SYNTHETIC TEST DATA - NOT REAL." if desc["input"]["synthetic"] else ""),
               f"D = 2 prevalence (pooled calibration values) {desc['prevalence_D2_pooled_values']:.4f}, bootstrap "
               f"95% {desc['prevalence_D2_boot_ci95'][0]:.4f}-{desc['prevalence_D2_boot_ci95'][1]:.4f}.", "",
               "| main n | N | P(count of D=2 < N) |", "|---|---|---|"]
        md += [f"| {g['main_n']} | {g['N']} | {g['P_count_D2_below_N']:.3f} |" for g in desc["grid"]]
    C.write_text_exclusive(out / "D_COLLAPSE_N_STATUS.md", "\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def cmd_evaluate(a):
    rows, meta = AL.load_long(a.originals)
    rinfo = C.parse_round(meta["annotation_round"])
    if rinfo["base"] != "RELIABILITY":
        raise C.Refusal("the collapse rule applies to the main (RELIABILITY) round")
    hdr, adj = C.read_csv_rows(a.adjudicated)
    if hdr != ADJ.ADJ_TEMPLATE + ADJ.EXTRA:
        raise C.Refusal("adjudicated file header is not the adjudication_store_draft05.py header")
    if any(r["annotation_provenance"] != C.ADJUDICATED_PROVENANCE or r["record_type"] != "ADJUDICATED" for r in adj):
        raise C.Refusal("adjudicated file contains rows without ADJUDICATED provenance")
    if any(r["originals_sha256"] != meta["sha256"] for r in adj):
        raise C.Refusal("adjudicated file was not made from these originals (sha256 mismatch)")
    khdr, key = C.read_csv_rows(a.item_key)
    if khdr != C.ITEM_KEY_COLUMNS:
        raise C.Refusal("item key header is not the template header")
    stratum = {k["canonical_unit_id"]: k["stratum (random/enriched)"] for k in key
               if k["round"] == meta["annotation_round"]}
    adjD = {r["canonical_unit_id"]: r["adjudicated_value"] for r in adj if r["construct"] == "D"}
    final, unresolved = {}, []
    for u in sorted({r["canonical_unit_id"] for r in rows if r["construct"] == "D"}):
        if a.stratum != "all" and stratum.get(u) != a.stratum:
            continue
        vals = [r["_value"] for r in rows if r["construct"] == "D" and r["canonical_unit_id"] == u]
        if u in adjD:
            final[u] = None if adjD[u] == "" else int(adjD[u])
        elif all(v is not None for v in vals) and len(set(vals)) == 1:
            final[u] = vals[0]
        elif all(v is None for v in vals):
            final[u] = None
        else:
            unresolved.append(u)
    if unresolved:
        raise C.Refusal(f"{len(unresolved)} unit(s) with unresolved D disagreement (adjudicate first): "
                        f"{unresolved[:5]}")
    n2 = sum(1 for v in final.values() if v == 2)
    collapse = n2 < a.N
    out = C.mkdir_new(a.out_dir)
    res = {"tool": "sample_size_and_N_draft05.py evaluate-collapse", "run_utc": datetime.now(timezone.utc).isoformat(),
           "synthetic": meta["synthetic"], "originals_sha256": meta["sha256"],
           "adjudicated_sha256": C.sha256_file(a.adjudicated), "stratum": a.stratum, "units": len(final),
           "units_final_D_eq_2": n2, "units_final_D_blank": sum(1 for v in final.values() if v is None),
           "N": a.N, "N_status": ("PROVISIONAL - NOT EMPIRICALLY JUSTIFIED" if a.N_status == "provisional"
                                  else "SET BY POWER SIMULATION"),
           "collapse": collapse,
           "decision": "D analysed as 0 vs 1-2 (collapsed)" if collapse else "D analysed on 3 levels"}
    C.write_json_exclusive(out / "D_COLLAPSE_DECISION.json", res)
    print(res)
    return 0


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("project")
    p.add_argument("--data", required=True, nargs="+")
    p.add_argument("--constructs", default="S_head,S_body,D")
    p.add_argument("--grid")
    p.add_argument("--outer", type=int, default=200)
    p.add_argument("--inner-boot", type=int, default=1000)
    p.add_argument("--boot", type=int, default=10000)
    p.add_argument("--seed", type=int, default=20261121)
    p.add_argument("--assurance-target", type=float)
    p.add_argument("--out-dir", required=True)
    q = sub.add_parser("n-status")
    q.add_argument("--data", nargs="+")
    q.add_argument("--main-n")
    q.add_argument("--N-candidates")
    q.add_argument("--boot", type=int, default=10000)
    q.add_argument("--seed", type=int, default=20261121)
    q.add_argument("--out-dir", required=True)
    e = sub.add_parser("evaluate-collapse")
    e.add_argument("--originals", required=True, nargs="+")
    e.add_argument("--adjudicated", required=True)
    e.add_argument("--item-key", required=True)
    e.add_argument("--stratum", required=True, choices=["random", "enriched", "all"])
    e.add_argument("--N", required=True, type=int)
    e.add_argument("--N-status", required=True, choices=["provisional", "simulated"])
    e.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    if Path(a.out_dir).exists():
        print(f"REFUSING: output directory exists: {a.out_dir}")
        return 2
    try:
        return {"project": cmd_project, "n-status": cmd_n_status, "evaluate-collapse": cmd_evaluate}[a.cmd](a)
    except (C.Refusal, ValueError) as ex:
        print(f"REFUSING: {ex}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
