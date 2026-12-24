"""Phase 2 v1 - Run C: Krippendorff's alpha tool for the FUTURE independent reliability study.

This tool has NOT been applied to any Phase 2 data. Phase 2 v0 contains no independent
annotations, and the tool refuses input that is not marked as independent blind human
annotation (column `annotation_provenance` must equal INDEPENDENT_HUMAN_BLIND for every row).

Features
  * Krippendorff's alpha for nominal, ordinal, interval and ratio metrics, any number of
    annotators, missing values allowed (coincidence-matrix formulation).
  * A second, independent pairwise formulation used as a cross-check.
  * Percentile bootstrap confidence interval by resampling units (fixed seed).

Usage
  python scripts/phase2_v1_runC_krippendorff_alpha.py --selftest
  python scripts/phase2_v1_runC_krippendorff_alpha.py --data FILE.csv --construct S_body \
      --metric ordinal [--boot 10000] [--seed 20261121] [--blank-as-missing]

Input format (long; one row per annotator x unit x construct), see
phase2_v1/02_finalization/run_C_01/templates/ANNOTATION_DATA_TEMPLATE.csv:
  canonical_unit_id, annotator_id, construct, value, annotation_provenance, ...
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from collections import defaultdict
from itertools import permutations

REQUIRED_PROVENANCE = "INDEPENDENT_HUMAN_BLIND"


def _delta2(metric: str, c, k, marg=None, values=None):
    if c == k:
        return 0.0
    if metric == "nominal":
        return 1.0
    if metric == "interval":
        return float(c - k) ** 2
    if metric == "ratio":
        return ((c - k) / (c + k)) ** 2 if (c + k) != 0 else 0.0
    if metric == "ordinal":
        lo, hi = (c, k) if c < k else (k, c)
        s = sum(marg[g] for g in values if lo <= g <= hi)
        return (s - (marg[c] + marg[k]) / 2.0) ** 2
    raise ValueError(f"unknown metric {metric}")


def alpha(units: dict, metric: str = "nominal") -> float:
    """units: {unit_id: [value, value, ...]} with missing values already removed.
    Units with fewer than 2 values are not pairable and are ignored."""
    pairable = {u: v for u, v in units.items() if len(v) >= 2}
    if not pairable:
        return float("nan")
    o = defaultdict(float)                      # coincidence matrix
    for vals in pairable.values():
        m = len(vals)
        for i, j in permutations(range(m), 2):
            o[(vals[i], vals[j])] += 1.0 / (m - 1)
    values = sorted({c for c, _ in o})
    marg = {c: sum(o[(c, k)] for k in values) for c in values}
    n = sum(marg.values())
    if len(values) < 2:
        return float("nan")                     # no variation: alpha undefined
    d = {(c, k): _delta2(metric, c, k, marg, values) for c in values for k in values}
    Do = sum(o[(c, k)] * d[(c, k)] for c in values for k in values)
    De = sum(marg[c] * marg[k] * d[(c, k)] for c in values for k in values) / (n - 1)
    return 1.0 - Do / De if De > 0 else float("nan")


def alpha_pairwise(units: dict, metric: str = "nominal") -> float:
    """Independent cross-check: average within-unit pair disagreement vs. all-pairs disagreement."""
    pairable = {u: v for u, v in units.items() if len(v) >= 2}
    allvals = [x for v in pairable.values() for x in v]
    n = len(allvals)
    if n < 2:
        return float("nan")
    values = sorted(set(allvals))
    if len(values) < 2:
        return float("nan")
    marg = {c: sum(1 for x in allvals if x == c) for c in values}   # pairable value frequencies
    num = 0.0
    for v in pairable.values():
        m = len(v)
        num += sum(_delta2(metric, v[i], v[j], marg, values) for i in range(m) for j in range(m) if i != j) / (m - 1)
    Do = num / n
    De = sum(_delta2(metric, a, b, marg, values) for a in allvals for b in allvals) / (n * (n - 1))
    return 1.0 - Do / De if De > 0 else float("nan")


def bootstrap_ci(units: dict, metric: str, n_boot: int = 10000, seed: int = 20261121, level: float = 0.95):
    keys = sorted(units)
    rng = random.Random(seed)
    est = []
    for _ in range(n_boot):
        sample = {i: units[keys[rng.randrange(len(keys))]] for i in range(len(keys))}
        a = alpha(sample, metric)
        if not math.isnan(a):
            est.append(a)
    est.sort()
    if not est:
        return float("nan"), float("nan"), 0
    lo = est[int((1 - level) / 2 * len(est))]
    hi = est[min(len(est) - 1, int((1 + level) / 2 * len(est)))]
    return lo, hi, len(est)


# ---------------------------------------------------------------- self-test
# Krippendorff's widely used illustration (4 coders, 12 units, missing data), as reproduced
# in his "Computing Krippendorff's Alpha-Reliability" note. Published values (rounded):
# nominal 0.743, ordinal 0.815, interval 0.849, ratio 0.797. These reference values are from
# memory of that publication and must be checked against the source before citation.
_K_EXAMPLE = {
    "A": [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
    "B": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
    "C": [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
    "D": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None],
}
_K_EXPECTED = {"nominal": 0.743, "ordinal": 0.815, "interval": 0.849, "ratio": 0.797}


def _units_from_coders(coders: dict) -> dict:
    n = len(next(iter(coders.values())))
    return {u: [c[u] for c in coders.values() if c[u] is not None] for u in range(n)}


def selftest() -> bool:
    ok = True
    units = _units_from_coders(_K_EXAMPLE)
    print("Self-test 1: Krippendorff's published 4-coder example")
    for metric, exp in _K_EXPECTED.items():
        a1, a2 = alpha(units, metric), alpha_pairwise(units, metric)
        match = round(a1, 3) == exp
        agree = abs(a1 - a2) < 1e-12
        ok &= match and agree
        print(f"  {metric:8s} coincidence={a1:.6f} pairwise={a2:.6f} published={exp:.3f} "
              f"{'MATCH' if match else 'MISMATCH'} {'cross-check OK' if agree else 'CROSS-CHECK FAILED'}")
    perfect = {u: [x, x, x] for u, x in enumerate([0, 1, 2, 3, 4, 0, 1, 2])}
    a = alpha(perfect, "ordinal")
    print(f"Self-test 2: perfect agreement -> alpha = {a:.6f} {'OK' if abs(a - 1) < 1e-12 else 'FAIL'}")
    ok &= abs(a - 1) < 1e-12
    const = {u: [2, 2] for u in range(5)}
    a = alpha(const, "ordinal")
    print(f"Self-test 3: no variation -> alpha undefined (nan): {'OK' if math.isnan(a) else 'FAIL'}")
    ok &= math.isnan(a)
    lo, hi, nb = bootstrap_ci(units, "ordinal", n_boot=2000, seed=1)
    lo2, hi2, _ = bootstrap_ci(units, "ordinal", n_boot=2000, seed=1)
    det = (lo, hi) == (lo2, hi2)
    print(f"Self-test 4: bootstrap deterministic with fixed seed: {'OK' if det else 'FAIL'} "
          f"(example CI {lo:.3f}–{hi:.3f}, {nb} valid resamples)")
    ok &= det
    print("SELF-TEST PASSED" if ok else "SELF-TEST FAILED")
    return ok


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--data")
    ap.add_argument("--construct")
    ap.add_argument("--metric", choices=["nominal", "ordinal", "interval", "ratio"])
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=20261121)
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if not (a.data and a.construct and a.metric):
        ap.error("--data, --construct and --metric are required (or use --selftest)")
    import csv
    rows = list(csv.DictReader(open(a.data, encoding="utf-8-sig")))
    bad = [r for r in rows if r.get("annotation_provenance") != REQUIRED_PROVENANCE]
    if bad:
        print(f"REFUSING: {len(bad)} rows are not marked {REQUIRED_PROVENANCE}. Reliability may only be "
              "computed from independent blind human annotations (never from AI-assisted or confirmed labels).")
        return 1
    units = defaultdict(list)
    for r in rows:
        if r["construct"] != a.construct or r["value"].strip() == "":
            continue
        units[r["canonical_unit_id"]].append(float(r["value"]))
    est = alpha(units, a.metric)
    chk = alpha_pairwise(units, a.metric)
    lo, hi, nb = bootstrap_ci(units, a.metric, a.boot, a.seed)
    print(f"construct={a.construct} metric={a.metric} units={sum(len(v) >= 2 for v in units.values())} "
          f"alpha={est:.4f} (cross-check {chk:.4f}) 95% bootstrap CI {lo:.4f}–{hi:.4f} ({nb} resamples, seed {a.seed})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
