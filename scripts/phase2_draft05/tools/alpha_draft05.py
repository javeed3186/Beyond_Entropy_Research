"""Hardened Krippendorff's alpha for Phase 2 draft-0.5 annotation data (new tool; does not replace or modify
scripts/phase2_v1_runC_krippendorff_alpha.py).

What it computes (codebook draft-0.5 Part B §3, §5; protocol §5.3, §8)
  * alpha per construct: ordinal for S_head, S_body, D, F5; nominal for F1-F4 (metric fixed by construct,
    not selectable); any number of annotators; blanks are missing values.
  * 95% percentile bootstrap CI, resampling pairable units with replacement (numpy PCG64, recorded seed).
  * scorability alpha per construct (nominal; scored = 1, blank = 0), reported separately (Part B §5.5).
  * rule A2 (point >= 0.800 and CI lower >= 0.667) for the primary constructs S_head, S_body, D; F items get
    an informational A2/floor classification (protocol §8).
  * every point estimate is cross-checked by an independent pure-Python pairwise formulation.

It REFUSES (exit code 2, nothing written) when the input file
  * is named like an adjudication file (contains 'ADJUDICATED') or its header is not exactly the long template
    (templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv) - adjudicated labels are never used for alpha;
  * has any row whose annotation_provenance is not INDEPENDENT_HUMAN_BLIND, or ai_tools_used is not NONE;
  * has an unknown construct, an empty unit/annotator id, a value that is not a canonical integer within the
    construct's scale (e.g. '2.0', 'nan', '1.5', '7'), a blank value without an insufficient-evidence code or a
    value with a code, a quote_affected outside YES/NO (or set on a non-S construct);
  * has duplicate (canonical_unit_id, annotator_id, construct) rows;
  * mixes codebook versions or annotation rounds;
  * is asked for a construct that is unknown or has no rows.

Usage
  python -I -B alpha_draft05.py --selftest [--reference-tool PATH_TO_phase2_v1_runC_krippendorff_alpha.py]
  python -I -B alpha_draft05.py --data LONG.csv [--constructs S_head,S_body,D] [--boot 10000]
      [--seed 20261121] [--out-json RESULT.json]
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from collections import defaultdict
from pathlib import Path


def _load_common():
    p = Path(__file__).resolve().with_name("p2common_draft05.py")
    spec = importlib.util.spec_from_file_location("p2common_draft05", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load_common()


# --------------------------------------------------------------------------------------- loading
def load_long(paths, allow_pending=False):
    """Validate one or more long-format files (e.g. one per annotator) as ONE alpha input.
    Returns (rows, meta). Raises C.Refusal on any problem.
    allow_pending (researcher decision 2026-11-23): also accept rows with provenance
    INDEPENDENT_HUMAN_BLIND_DECLARATION_PENDING / ai_tools_used UNDECLARED, for CALIBRATION rounds only;
    meta['provisional'] is then True and every output must carry the PROVISIONAL label."""
    if isinstance(paths, (str, Path)):
        paths = [paths]
    paths = [Path(p) for p in paths]
    if len({p.resolve() for p in paths}) != len(paths):
        raise C.Refusal("the same file was given more than once")
    rows = []
    for path in paths:
        if "ADJUDICATED" in path.name.upper():
            raise C.Refusal(f"{path.name}: file name marks adjudicated labels; alpha is never computed on "
                            "adjudicated scores (protocol §1, §9)")
        header, rr = C.read_csv_rows(path)
        if header != C.LONG_COLUMNS:
            raise C.Refusal(f"{path.name}: header is not exactly the long template columns {C.LONG_COLUMNS}; got "
                            f"{header}")
        if not rr:
            raise C.Refusal(f"{path.name}: no data rows")
        rows += [dict(r, _file=path.name) for r in rr]
    errors = []
    seen = {}
    versions, rounds = set(), set()
    parsed = []
    for i, r in enumerate(rows, start=1):
        if None in r or any(v is None for v in r.values()):
            errors.append(f"{r.get('_file')} row {i}: wrong number of fields")
            continue
        prov = r["annotation_provenance"]
        pend = allow_pending and prov == C.PENDING_PROVENANCE
        if prov != C.INDEPENDENT_PROVENANCE and not pend:
            errors.append(f"row {i}: annotation_provenance {prov!r} is not {C.INDEPENDENT_PROVENANCE}")
        if r["ai_tools_used"] != ("UNDECLARED" if pend else "NONE"):
            errors.append(f"row {i}: ai_tools_used {r['ai_tools_used']!r} is not "
                          f"{'UNDECLARED (pending declaration)' if pend else 'NONE'}")
        con = r["construct"]
        if con not in C.CONSTRUCTS:
            errors.append(f"row {i}: unknown construct {con!r}")
            continue
        if not r["canonical_unit_id"].strip() or not r["annotator_id"].strip():
            errors.append(f"row {i}: empty canonical_unit_id or annotator_id")
        try:
            v = C.parse_long_value(r["value"], con)
        except ValueError as e:
            errors.append(f"row {i}: {e}")
            continue
        code = r["insufficient_evidence_code"]
        if v is None and code not in C.CODES:
            errors.append(f"row {i}: blank value without a valid insufficient_evidence_code (got {code!r})")
        if v is not None and code != "":
            errors.append(f"row {i}: value {v} given together with code {code!r}")
        q = r["quote_affected"]
        if con in C.QUOTE_CONSTRUCTS:
            if q not in ("YES", "NO", ""):
                errors.append(f"row {i}: quote_affected {q!r} not YES/NO")
        elif q != "":
            errors.append(f"row {i}: quote_affected set for non-S construct {con}")
        key = (r["canonical_unit_id"], r["annotator_id"], con)
        if key in seen:
            errors.append(f"row {i}: duplicate (unit, annotator, construct) {key} (first at line {seen[key]})")
            continue
        seen[key] = i
        versions.add(r["codebook_version"])
        rounds.add(r["annotation_round"])
        parsed.append({**r, "_value": v})
    if len(versions) > 1:
        errors.append(f"mixed codebook versions {sorted(versions)}: reliability only within one frozen version "
                      "(protocol §7)")
    if len(rounds) > 1:
        errors.append(f"mixed annotation rounds {sorted(rounds)}: compute alpha per round")
    if errors:
        shown = errors[:25]
        more = f"\n  ... and {len(errors) - 25} more" if len(errors) > 25 else ""
        raise C.Refusal(f"{len(errors)} problem(s) (row = data row counted across all input files):\n  "
                        + "\n  ".join(shown) + more)
    rnd = next(iter(rounds))
    try:
        rinfo = C.parse_round(rnd)
    except ValueError as e:
        raise C.Refusal(str(e))
    if not rinfo["independent"]:
        raise C.Refusal(f"round {rnd} is not an independent scoring round")
    provisional = any(r["annotation_provenance"] == C.PENDING_PROVENANCE for r in parsed)
    if provisional and not rinfo["base"].startswith("CALIBRATION"):
        raise C.Refusal("pending-declaration data are accepted for CALIBRATION rounds only (never RELIABILITY)")
    meta = {"provisional": provisional, "label": C.PROVISIONAL_LABEL if provisional else "",
            "file": "; ".join(str(p) for p in paths),
            "sha256": C.sha256_file(paths[0]) if len(paths) == 1 else
            C.sha256_bytes("".join(C.sha256_file(p) for p in paths).encode()),
            "files": [{"path": str(p), "sha256": C.sha256_file(p)} for p in paths], "rows": len(parsed),
            "codebook_version": next(iter(versions)), "annotation_round": rnd,
            "synthetic": rinfo["synthetic"],
            "annotators": sorted({r["annotator_id"] for r in parsed}),
            "units": len({r["canonical_unit_id"] for r in parsed}),
            "constructs_present": [c for c in C.CONSTRUCTS if any(r["construct"] == c for r in parsed)]}
    return parsed, meta


def units_for(rows, construct, unit_filter=None):
    """{unit: [values]} with blanks removed (missing), and {unit: [scored 0/1]} for scorability."""
    vals, scor = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["construct"] != construct:
            continue
        if unit_filter is not None and r["canonical_unit_id"] not in unit_filter:
            continue
        scor[r["canonical_unit_id"]].append(0 if r["_value"] is None else 1)
        if r["_value"] is not None:
            vals[r["canonical_unit_id"]].append(r["_value"])
    return vals, scor


def classify(construct, point, lo):
    if construct in C.PRIMARY:
        return "rule A2: " + C.rule_a2(point, lo)
    if math.isnan(point):
        return "not estimable"
    a2 = C.rule_a2(point, lo)
    if a2 == "PASS":
        return "meets rule A2"
    return "meets 0.667 floor only (descriptive use)" if point >= C.FLOOR else "below 0.667 floor"


def analyse(rows, constructs, n_boot, seed, unit_filter=None):
    out = []
    for con in constructs:
        vals, scor = units_for(rows, con, unit_filter)
        if not scor:
            raise C.Refusal(f"construct {con}: no rows in the data")
        cats = list(C.SCALES[con])
        metric = C.METRIC[con]
        ul = [vals[u] for u in sorted(vals)]
        point = C.kalpha(ul, cats, metric)
        check = C.kalpha_pairwise(ul, metric)
        if not (math.isnan(point) and math.isnan(check)) and abs(point - check) > 1e-9:
            raise RuntimeError(f"{con}: coincidence ({point}) and pairwise ({check}) formulations disagree")
        bs = C.bootstrap_alpha(ul, cats, metric, n_boot, seed)
        sl = [scor[u] for u in sorted(scor)]
        s_point = C.kalpha(sl, [0, 1], "nominal")
        s_bs = C.bootstrap_alpha(sl, [0, 1], "nominal", n_boot, seed)
        n_blank = sum(v.count(0) for v in scor.values())
        out.append({
            "construct": con, "metric": metric, "scale": cats,
            "units_with_rows": len(scor), "pairable_units": sum(len(v) >= 2 for v in vals.values()),
            "pairable_values": sum(len(v) for v in vals.values() if len(v) >= 2),
            "blank_values": n_blank,
            "alpha": point, "alpha_pairwise_check": check,
            "ci95_lo": bs["lo"], "ci95_hi": bs["hi"], "boot_valid": bs["valid"], "boot_requested": n_boot,
            "seed": seed, "decision": classify(con, point, bs["lo"]),
            "scorability_alpha_nominal": s_point, "scorability_ci95_lo": s_bs["lo"],
            "scorability_ci95_hi": s_bs["hi"], "scorability_boot_valid": s_bs["valid"]})
    return out


# --------------------------------------------------------------------------------------- self-test
# Krippendorff, K. (2011). Computing Krippendorff's Alpha-Reliability. Annenberg School for Communication,
# University of Pennsylvania. Values below were checked against the PDF text (examples A, B, C/D).
K_A = {"Meg": [0, 1, 0, 0, 0, 0, 0, 0, 1, 0], "Owen": [1, 1, 1, 0, 0, 1, 0, 0, 0, 0]}          # alpha 0.095
K_B = {"Ben": "a a b b d c c c e d d a".split(), "Gerry": "b a b b b c c c e d d d".split()}  # alpha 0.692
K_C = {"A": [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
       "B": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
       "C": [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
       "D": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None]}
K_C_EXPECTED = {"nominal": 0.743, "ordinal": 0.815, "interval": 0.849, "ratio": 0.797}


def _cols_to_units(coders):
    n = len(next(iter(coders.values())))
    return [[c[u] for c in coders.values() if c[u] is not None] for u in range(n)]


def selftest(reference_tool=None) -> bool:
    ok = True

    def check(name, got, exp, tol=0.0005):
        nonlocal ok
        good = (math.isnan(got) and math.isnan(exp)) if isinstance(exp, float) and math.isnan(exp) \
            else abs(got - exp) <= tol
        ok &= good
        print(f"  {'OK  ' if good else 'FAIL'} {name}: got {got:.6f} expected {exp}")

    print("1. Krippendorff (2011) example A - binary, 2 observers, published 0.095")
    check("A nominal", C.kalpha(_cols_to_units(K_A), [0, 1], "nominal"), 0.095)
    print("2. Krippendorff (2011) example B - nominal, 2 observers, 12 units, published 0.692")
    mp = {k: i for i, k in enumerate("abcde")}
    ub = [[mp[x] for x in u] for u in _cols_to_units(K_B)]
    check("B nominal", C.kalpha(ub, [0, 1, 2, 3, 4], "nominal"), 0.692)
    print("3. Krippendorff (2011) example C/D - 4 observers, 12 units, 7 missing")
    uc = _cols_to_units(K_C)
    for m, e in K_C_EXPECTED.items():
        check(f"C {m}", C.kalpha(uc, [1, 2, 3, 4, 5], m), e)
        a, b = C.kalpha(uc, [1, 2, 3, 4, 5], m), C.kalpha_pairwise(uc, m)
        good = abs(a - b) < 1e-12
        ok &= good
        print(f"  {'OK  ' if good else 'FAIL'} C {m}: coincidence vs pairwise differ by {abs(a - b):.2e}")
    print("4. Hand-checkable: 2 coders, no missing -> alpha = 1 - (2N-1)/(2N) * (1 - Scott's pi)")
    import random
    rng = random.Random(7)
    for t in range(3):
        N = 30
        x = [rng.randrange(3) for _ in range(N)]
        y = [v if rng.random() < 0.7 else rng.randrange(3) for v in x]
        po = sum(a == b for a, b in zip(x, y)) / N
        allv = x + y
        pe = sum((allv.count(c) / (2 * N)) ** 2 for c in range(3))
        pi = (po - pe) / (1 - pe)
        check(f"Scott relation trial {t + 1}", C.kalpha([[a, b] for a, b in zip(x, y)], [0, 1, 2], "nominal"),
              round(1 - (2 * N - 1) / (2 * N) * (1 - pi), 12), tol=1e-9)
    print("5. Hand-computed ordinal example: units (0,0),(1,1),(0,1); n0=3,n1=3; delta01=(6-3)^2=9")
    # o01=o10=1; Do=2*9=18 ; De=(2*3*3*9)/(6-1)=32.4 ; alpha=1-18/32.4=0.444444
    check("hand ordinal", C.kalpha([[0, 0], [1, 1], [0, 1]], [0, 1], "ordinal"), 1 - 18 / 32.4, tol=1e-12)
    print("6. Edge cases")
    check("perfect agreement", C.kalpha([[v, v, v] for v in [0, 1, 2, 3, 4, 0, 1]], [0, 1, 2, 3, 4], "ordinal"), 1.0,
          tol=1e-12)
    check("no variation -> nan", C.kalpha([[2, 2]] * 5, [0, 1, 2], "ordinal"), float("nan"))
    check("lone values only -> nan", C.kalpha([[1], [2]], [0, 1, 2], "ordinal"), float("nan"))
    b1 = C.bootstrap_alpha(uc, [1, 2, 3, 4, 5], "ordinal", 2000, 1)
    b2 = C.bootstrap_alpha(uc, [1, 2, 3, 4, 5], "ordinal", 2000, 1)
    good = b1 == b2
    ok &= good
    print(f"  {'OK  ' if good else 'FAIL'} bootstrap deterministic with fixed seed ({b1['lo']:.3f}-{b1['hi']:.3f})")
    if reference_tool:
        print(f"7. Agreement with existing tool {reference_tool}")
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("ref_alpha_tool", reference_tool)
        ref = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ref)
        for m in K_C_EXPECTED:
            a = C.kalpha(uc, [1, 2, 3, 4, 5], m)
            r = ref.alpha({i: v for i, v in enumerate(uc)}, m)
            good = abs(a - r) < 1e-12
            ok &= good
            print(f"  {'OK  ' if good else 'FAIL'} C {m}: new {a:.12f} existing {r:.12f}")
    print("SELF-TEST PASSED" if ok else "SELF-TEST FAILED")
    return ok


# --------------------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="run the textbook/edge-case self-test")
    ap.add_argument("--reference-tool", help="path to the existing Run C alpha script for the self-test comparison")
    ap.add_argument("--data", nargs="+", help="long-format CSV file(s) of ONE round (exactly the template columns)")
    ap.add_argument("--constructs", help="comma-separated constructs (default: all present in the data)")
    ap.add_argument("--boot", type=int, default=10000, help="bootstrap resamples (default 10000)")
    ap.add_argument("--seed", type=int, default=20261121, help="bootstrap seed (default 20261121; recorded)")
    ap.add_argument("--out-json", help="write results to this NEW JSON file (refuses to overwrite)")
    ap.add_argument("--allow-declaration-pending", action="store_true",
                    help="CALIBRATION rounds only: accept data whose self-declaration is not yet verified; output is PROVISIONAL")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest(a.reference_tool) else 1
    if not a.data:
        ap.error("--data is required (or use --selftest)")
    if a.boot < 1:
        ap.error("--boot must be >= 1")
    if a.out_json and Path(a.out_json).exists():
        print(f"REFUSING: {a.out_json} exists")
        return 2
    try:
        rows, meta = load_long(a.data, allow_pending=a.allow_declaration_pending)
        if a.constructs:
            cons = [c.strip() for c in a.constructs.split(",") if c.strip()]
            unknown = [c for c in cons if c not in C.CONSTRUCTS]
            if unknown:
                raise C.Refusal(f"unknown construct(s) {unknown}; allowed {C.CONSTRUCTS}")
        else:
            cons = meta["constructs_present"]
        res = analyse(rows, cons, a.boot, a.seed)
    except C.Refusal as e:
        print(f"REFUSING: {e}")
        return 2
    tag = (" [SYNTHETIC TEST DATA - NOT REAL]" if meta["synthetic"] else "") + (f" [{meta['label']}]" if meta["provisional"] else "")
    print(f"file {meta['file']} sha256 {meta['sha256']}{tag}")
    print(f"round {meta['annotation_round']} codebook {meta['codebook_version']} annotators {meta['annotators']} "
          f"units {meta['units']}")
    for r in res:
        print(f"{r['construct']:7s} {r['metric']:8s} units={r['pairable_units']:4d} alpha={C.fmt(r['alpha'])} "
              f"(pairwise {C.fmt(r['alpha_pairwise_check'])}) CI95 {C.fmt(r['ci95_lo'])}-{C.fmt(r['ci95_hi'])} "
              f"[{r['boot_valid']}/{r['boot_requested']} valid, seed {r['seed']}] {r['decision']} | "
              f"scorability alpha={C.fmt(r['scorability_alpha_nominal'])} blanks={r['blank_values']}")
    if a.out_json:
        C.write_json_exclusive(a.out_json, {"tool": "alpha_draft05.py", "input": meta, "results": res})
        print(f"wrote {a.out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
