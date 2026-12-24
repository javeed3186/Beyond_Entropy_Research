"""Round analysis for draft-0.5 calibration / main rounds (protocol §5.3-§5.4, §8; codebook Part B §5).

Input: ONE long-format file of one round (validated exactly as alpha_draft05.py validates: provenance
INDEPENDENT_HUMAN_BLIND, strict values, no duplicates, one round, one codebook version), the CONFIDENTIAL item
key of that round (unit -> item_id, stratum) and the disagreement-log template.

Outputs (in a NEW --out-dir)
  alpha_by_construct.csv        alpha (ordinal S_head/S_body/D/F5, nominal F1-F4), 95% bootstrap CI, scorability
                                alpha, rule A2 for S_head/S_body/D, F classification
  per_category_agreement.csv    per construct and category: pairable values n_c, coincidences o_cc, o_cc / n_c
  annotator_distributions.csv   per annotator and construct: count per value and blanks
  confusion_pairwise.csv        every annotator pair (any number of annotators): value_a x value_b counts
                                over shared units, 'blank' included
  missing_required_by_annotator.csv  Part A §8 missing required evidence spans (calibration errors) and
                                missing required rationales, per annotator and construct
  DISAGREEMENT_LOG.csv          template columns (+ selection, one_point_sample_seed): ALL >=2-point disagreements, ALL blank-vs-score
                                disagreements, and a seeded random sample of --one-point-sample-n 1-point
                                disagreements PER CONSTRUCT (only 1-point disagreements without another type)
  F_DROP_RULE.csv, QUOTATION_FALLBACK.csv   only with --final-calibration (Part B §5.2, §5.3)
  ROUND_ANALYSIS.json / ROUND_ANALYSIS.md

Definitions used (see INFRA_BUILD_REPORT.md for the unresolved points)
  * unit disagreement for construct X: scored values (blanks removed) of the unit are not all equal;
    spread = max - min (for binary F1-F4 a disagreement is a 1-point disagreement);
  * blank-vs-score: at least one annotator scored and at least one left X blank;
  * quotation fallback share = (#disagreement units of X where >= 1 annotator has quote_affected = YES for X)
    / (#disagreement units of X); fallback if alpha < 0.667 and share >= 1/3 (integer comparison 3k >= n).
    alpha not estimable -> 'UNDETERMINED' (not applied); the count including blank-vs-score units is shown too.
  * F drop rule: retain F item iff alpha point >= 0.667 (not estimable = failed); drop F entirely if fewer than
    two of F2-F4 are retained.

Usage
  python -I -B round_analysis_draft05.py --data LONG.csv --item-key ITEM_KEY.csv --stratum random|enriched|all
      --disagreement-template 04_DISAGREEMENT_LOG_TEMPLATE.csv --one-point-sample-n 10 --sample-seed 123
      [--final-calibration] [--boot 10000] [--seed 20261121] --out-dir DIR
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


def _load(name):
    p = Path(__file__).resolve().with_name(name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = _load("p2common_draft05")
AL = _load("alpha_draft05")
# 07 package COORDINATOR/04_DISAGREEMENT_LOG_TEMPLATE.csv as revised 2026-11-22 (sha256 56082044...dd0d)
DIS_TEMPLATE = ["round", "codebook_version", "item_id", "canonical_unit_id", "construct", "quote_affected_by_annotator",
                "annotator_scores_original", "disagreement_type (>=2 points / blank-vs-score / 1-point sampled)",
                "cause (codebook ambiguity / annotator error / text problem)", "discussion_date", "resolution",
                "change_request_id", "logged_by"]
DIS_EXTRA = ["selection", "one_point_sample_seed"]


def by_unit(rows, con):
    d = defaultdict(dict)
    for r in rows:
        if r["construct"] == con:
            d[r["canonical_unit_id"]][r["annotator_id"]] = r
    return d


def disagreement_table(rows, constructs):
    """{con: {unit: dict(types, spread, scored, blanks, quote_yes)}} for units with any disagreement."""
    out = {}
    for con in constructs:
        res = {}
        for u, anns in by_unit(rows, con).items():
            scored = [r["_value"] for r in anns.values() if r["_value"] is not None]
            blanks = [a for a, r in anns.items() if r["_value"] is None]
            types = []
            spread = (max(scored) - min(scored)) if len(scored) >= 2 else 0
            if spread >= 2:
                types.append(">=2 points")
            if scored and blanks:
                types.append("blank-vs-score")
            if spread == 1:
                types.append("1-point")
            if types:
                res[u] = {"types": types, "spread": spread, "n_scored": len(scored),
                          "quote_yes": any(r["quote_affected"] == "YES" for r in anns.values()),
                          "anns": anns}
        out[con] = res
    return out


def scores_str(anns):
    parts = []
    for a in sorted(anns):
        r = anns[a]
        parts.append(f"{a}={r['_value']}" if r["_value"] is not None else
                     f"{a}=blank({r['insufficient_evidence_code']})")
    return "; ".join(parts)


def run(a):
    rows, meta = AL.load_long(a.data, allow_pending=a.allow_declaration_pending)
    if C.read_csv_header(a.disagreement_template) != DIS_TEMPLATE:
        raise C.Refusal("disagreement-log template header differs from the one this tool implements")
    khdr, key = C.read_csv_rows(a.item_key)
    if khdr != C.ITEM_KEY_COLUMNS:
        raise C.Refusal("item key header is not the ITEM_KEY_TEMPLATE header")
    rnd = meta["annotation_round"]
    key = [k for k in key if k["round"] == rnd]
    if not key:
        raise C.Refusal(f"item key has no rows for round {rnd}")
    unit_item, unit_stratum = {}, {}
    for k in key:
        u = k["canonical_unit_id"]
        if unit_item.setdefault(u, k["item_id"]) != k["item_id"]:
            raise C.Refusal(f"unit {u} has different item IDs across annotators in the key")
        if unit_stratum.setdefault(u, k["stratum (random/enriched)"]) != k["stratum (random/enriched)"]:
            raise C.Refusal(f"unit {u} has inconsistent strata in the key")
    missing = sorted({r["canonical_unit_id"] for r in rows} - set(unit_item))
    if missing:
        raise C.Refusal(f"{len(missing)} unit(s) in the data are not in the item key: {missing[:5]}")
    pairs_in_key = {(k["annotator_id"], k["canonical_unit_id"]) for k in key}
    stray = sorted({(r["annotator_id"], r["canonical_unit_id"]) for r in rows} - pairs_in_key)
    if stray:
        raise C.Refusal(f"(annotator, unit) pairs not issued according to the key: {stray[:5]}")
    if a.stratum != "all":
        rows = [r for r in rows if unit_stratum[r["canonical_unit_id"]] == a.stratum]
        if not rows:
            raise C.Refusal(f"no rows in stratum {a.stratum}")
    subset = "all units"
    if a.units_file or a.exclude_units_file:
        if a.units_file and a.exclude_units_file:
            raise C.Refusal("give --units-file or --exclude-units-file, not both")
        f = a.units_file or a.exclude_units_file
        ids = {r["canonical_unit_id"] for r in C.read_csv_rows(f)[1]}
        unknown = ids - set(unit_item)
        if unknown:
            raise C.Refusal(f"{len(unknown)} unit(s) in {f} are not in this round's item key")
        keep = (lambda u: u in ids) if a.units_file else (lambda u: u not in ids)
        rows = [r for r in rows if keep(r["canonical_unit_id"])]
        subset = f"{'only' if a.units_file else 'excluding'} units in {Path(f).name} (sha256 {C.sha256_file(f)[:12]}…)"
        if not rows:
            raise C.Refusal("no rows left after the unit subset")
    warnings = []
    rinfo = C.parse_round(rnd)
    if rinfo["base"] == "RELIABILITY" and a.stratum != "random":
        warnings.append("protocol §8: reliability (rule A2) is computed on the RANDOM reliability sample only; "
                        f"this analysis uses stratum '{a.stratum}' and its A2 verdict is not the reliability result")
    if a.final_calibration and not rinfo["base"].startswith("CALIBRATION"):
        raise C.Refusal("--final-calibration applies to a CALIBRATION round only")
    annotators = sorted({r["annotator_id"] for r in rows})
    if len(annotators) < 2:
        raise C.Refusal("fewer than two annotators: agreement is not defined")
    cons = [c for c in C.CONSTRUCTS if any(r["construct"] == c for r in rows)]
    res = AL.analyse(rows, cons, a.boot, a.seed)
    out = C.mkdir_new(a.out_dir)

    # alpha table
    acols = ["construct", "metric", "units_with_rows", "pairable_units", "pairable_values", "blank_values",
             "alpha", "alpha_pairwise_check", "ci95_lo", "ci95_hi", "boot_valid", "boot_requested", "seed",
             "decision", "scorability_alpha_nominal", "scorability_ci95_lo", "scorability_ci95_hi"]
    C.write_csv_exclusive(out / "alpha_by_construct.csv", acols,
                          [[C.fmt(r[c], 6) if isinstance(r[c], float) else r[c] for c in acols] for r in res])

    # per-category agreement from the coincidence matrix
    pc_rows = []
    for con in cons:
        vals, _ = AL.units_for(rows, con)
        cats = list(C.SCALES[con])
        Cm, _n = C.unit_contributions([vals[u] for u in sorted(vals)], cats)
        o = Cm.sum(axis=0) if _n else None
        for i, c in enumerate(cats):
            if o is None:
                pc_rows.append([con, c, 0, 0, ""])
                continue
            nc = o[i].sum()
            pc_rows.append([con, c, f"{nc:g}", f"{o[i, i]:g}", C.fmt(o[i, i] / nc, 4) if nc > 0 else ""])
    C.write_csv_exclusive(out / "per_category_agreement.csv",
                          ["construct", "category", "pairable_values_n_c", "coincidences_o_cc",
                           "agreement_o_cc_over_n_c"], pc_rows)
    # annotator distributions (value_k columns are empty where k is outside the construct's scale)
    dist = []
    for con in cons:
        for ann in annotators:
            cnt = Counter("blank" if r["_value"] is None else r["_value"] for r in rows
                          if r["construct"] == con and r["annotator_id"] == ann)
            dist.append([con, ann] + [cnt.get(v, 0) if v in C.SCALES[con] else "" for v in range(5)]
                        + [cnt.get("blank", 0)])
    C.write_csv_exclusive(out / "annotator_distributions.csv",
                          ["construct", "annotator_id", "value_0", "value_1", "value_2", "value_3", "value_4",
                           "blank"], dist)
    # pairwise confusion
    conf = []
    for con in cons:
        bu = by_unit(rows, con)
        labels = [str(v) for v in C.SCALES[con]] + ["blank"]
        for x, y in itertools.combinations(annotators, 2):
            cnt = Counter()
            for u, anns in bu.items():
                if x in anns and y in anns:
                    vx = "blank" if anns[x]["_value"] is None else str(anns[x]["_value"])
                    vy = "blank" if anns[y]["_value"] is None else str(anns[y]["_value"])
                    cnt[(vx, vy)] += 1
            for lx in labels:
                for ly in labels:
                    conf.append([con, x, y, lx, ly, cnt.get((lx, ly), 0)])
    C.write_csv_exclusive(out / "confusion_pairwise.csv",
                          ["construct", "annotator_a", "annotator_b", "value_a", "value_b", "n_units"], conf)
    # missing required spans / rationales (Part A §8) from the long rows
    miss = []
    for ann in annotators:
        for con in cons:
            rr = [r for r in rows if r["annotator_id"] == ann and r["construct"] == con]
            ms = sum(1 for r in rr if C.span_required(con, r["_value"]) and not r["evidence_span"].strip())
            mr = sum(1 for r in rr if C.rationale_required(con, r["_value"]) and not r["rationale"].strip())
            req = sum(1 for r in rr if C.span_required(con, r["_value"]))
            miss.append([ann, con, len(rr), req, ms, mr])
    C.write_csv_exclusive(out / "missing_required_by_annotator.csv",
                          ["annotator_id", "construct", "rows", "spans_required", "missing_required_spans",
                           "missing_required_rationales"], miss)
    # disagreement log
    dt = disagreement_table(rows, cons)
    log = []
    sample_info = {}
    for con in cons:
        d = dt[con]
        listed = [u for u in sorted(d) if (">=2 points" in d[u]["types"] or "blank-vs-score" in d[u]["types"])]
        one_pop = sorted(u for u in d if d[u]["types"] == ["1-point"])
        binary = len(C.SCALES[con]) == 2                    # C11 (2026-11-22): every F1-F4 disagreement is listed
        binary_all = one_pop if binary else []
        if binary:
            one_pop = []
        k = min(a.one_point_sample_n, len(one_pop))
        sample = sorted(random.Random(f"{a.sample_seed}|{con}").sample(one_pop, k)) if k else []
        sample_info[con] = {"one_point_population": len(one_pop), "sampled": k,
                            "listed_ge2_or_blank_vs_score": len(listed), "binary_all_listed_C11": len(binary_all)}
        for u in listed + binary_all + sample:
            info = d[u]
            if u in listed:
                types = [t for t in info["types"] if t != "1-point"]
                if "1-point" in info["types"]:
                    types.append("1-point")
                sel = "all >=2-point and blank-vs-score"
            elif u in binary_all:
                types, sel = ["1-point (binary; all listed, C11)"], "all binary disagreements (C11)"
            else:
                types, sel = ["1-point sampled"], f"1-point random sample {k} of {len(one_pop)}"
            qa = "; ".join(f"{x}={info['anns'][x]['quote_affected'] or '-'}" for x in sorted(info["anns"])) \
                if con in C.QUOTE_CONSTRUCTS else ""
            log.append([rnd, meta["codebook_version"], unit_item[u], u, con, qa, scores_str(info["anns"]),
                        " + ".join(types), "", "", "", "", "", sel, a.sample_seed])
    C.write_csv_exclusive(out / "DISAGREEMENT_LOG.csv", DIS_TEMPLATE + DIS_EXTRA, log)

    resd = {r["construct"]: r for r in res}
    f_rule = q_rule = None
    if a.final_calibration:
        f_rows = []
        retained = []
        for f in ["F1", "F2", "F3", "F4", "F5"]:
            if f not in resd:
                f_rows.append([f, C.METRIC[f], "", "no data", "FAILED (no data = not estimable)"])
                continue
            al = resd[f]["alpha"]
            ok = (not math.isnan(al)) and al >= C.FLOOR
            if ok:
                retained.append(f)
            f_rows.append([f, C.METRIC[f], C.fmt(al, 6), resd[f]["pairable_units"],
                           "RETAINED" if ok else ("FAILED (alpha not estimable)" if math.isnan(al) else "FAILED")])
        n24 = len([f for f in retained if f in ("F2", "F3", "F4")])
        drop_all = n24 < 2
        f_rule = {"items": f_rows, "retained": [] if drop_all else retained, "retained_of_F2_F4": n24,
                  "F_dropped_entirely": drop_all, "threshold": C.FLOOR}
        C.write_csv_exclusive(out / "F_DROP_RULE.csv", ["item", "metric", "alpha", "pairable_units", "outcome"],
                              f_rows + [["F (construct)", "", "", f"{n24} of F2-F4 retained",
                                         "DROPPED ENTIRELY" if drop_all else "KEPT (items as listed)"]])
        q_rows = []
        q_rule = {}
        for con in C.QUOTE_CONSTRUCTS:
            if con not in resd:
                q_rows.append([con, "", "", "", "", "", "", "no data"])
                continue
            al = resd[con]["alpha"]
            d = dt[con]
            dis = [u for u in d if d[u]["spread"] >= 1]
            kq = sum(1 for u in dis if d[u]["quote_yes"])
            dis_b = list(d)
            kq_b = sum(1 for u in dis_b if d[u]["quote_yes"])
            # C09 (2026-11-22): (a) disagreement = scored values not all equal; (b) alpha not estimable counts as
            # failing the 0.667 test; (d) exact integer comparison 3k >= n
            failing = math.isnan(al) or al < C.FLOOR
            if not failing:
                outcome = "NO FALLBACK (alpha >= 0.667)"
            elif dis and 3 * kq >= len(dis):
                outcome = "FALLBACK TO OUTLET VOICE ONLY"
            elif not dis:
                outcome = ("NO FALLBACK (alpha not estimable, treated as failing; no scored disagreements)"
                           if math.isnan(al) else "NO FALLBACK (no scored disagreements)")
            else:
                outcome = "NO FALLBACK (share < 1/3)"
            q_rows.append([con, C.fmt(al, 6), len(dis), kq, C.fmt(kq / len(dis), 4) if dis else "",
                           len(dis_b), kq_b, outcome])
            q_rule[con] = {"alpha": al, "disagreement_units": len(dis), "with_quote_yes": kq,
                           "share": (kq / len(dis)) if dis else None,
                           "incl_blank_vs_score_units": len(dis_b), "incl_blank_with_quote_yes": kq_b,
                           "outcome": outcome}
        # C09 (c): Part B §5.3 governs — one quotation rule for S and F (Part A §2); a fallback is rule-wide
        fb = [c for c, v in q_rule.items() if v["outcome"] == "FALLBACK TO OUTLET VOICE ONLY"]
        verdict = ("QUOTATION RULE FALLS BACK TO OUTLET VOICE ONLY for S and F from this round onward; new codebook "
                   f"version required (Part B §5.3); triggered by {', '.join(fb)}" if fb else
                   "NO FALLBACK: the adopted-quotation rule (Part A §2) stays in force")
        q_rule["_round_level_verdict"] = {"outcome": verdict, "triggered_by": fb}
        C.write_csv_exclusive(out / "QUOTATION_FALLBACK.csv",
                              ["construct", "alpha", "disagreement_units", "with_quote_affected_YES", "share",
                               "sensitivity_units_incl_blank_vs_score", "sensitivity_with_YES", "outcome"],
                              q_rows + [["ROUND LEVEL (Part B §5.3)", "", "", "", "", "", "", verdict]])
    summary = {"tool": "round_analysis_draft05.py", "run_utc": datetime.now(timezone.utc).isoformat(),
               "input": meta, "item_key_sha256": C.sha256_file(a.item_key), "stratum": a.stratum,
               "annotators": annotators, "boot": a.boot, "seed": a.seed, "one_point_sample_n": a.one_point_sample_n,
               "sample_seed": a.sample_seed, "warnings": warnings, "alpha": res, "disagreements": sample_info,
               "subset": subset, "provisional": meta["provisional"], "label": meta["label"],
               "missing_required": miss, "f_drop_rule": f_rule, "quotation_fallback": q_rule}
    C.write_json_exclusive(out / "ROUND_ANALYSIS.json", summary)
    md = [f"# Round analysis - {rnd} (stratum: {a.stratum}; subset: {subset})", ""]
    if meta["provisional"]:
        md += [f"**{meta['label']}** — calibration analysis only; to be re-confirmed when the declarations are verified.", ""]
    if meta["synthetic"]:
        md += ["**SYNTHETIC TEST DATA - NOT REAL. These numbers mean nothing about the study.**", ""]
    md += [f"Input `{meta['file']}` sha256 `{meta['sha256']}`; codebook {meta['codebook_version']}; annotators "
           f"{', '.join(annotators)}; bootstrap {a.boot} resamples, seed {a.seed}.", ""]
    md += [f"> WARNING: {w}" for w in warnings] + ([""] if warnings else [])
    md += ["| Construct | Metric | Units | alpha | 95% CI | valid | Decision | Scorability alpha |",
           "|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['construct']} | {r['metric']} | {r['pairable_units']} | {C.fmt(r['alpha'])} | "
           f"{C.fmt(r['ci95_lo'])} - {C.fmt(r['ci95_hi'])} | {r['boot_valid']}/{r['boot_requested']} | "
           f"{r['decision']} | {C.fmt(r['scorability_alpha_nominal'])} |" for r in res]
    md += ["", "## Disagreements logged", ""]
    md += [f"- {c}: {v['listed_ge2_or_blank_vs_score']} (>=2-point or blank-vs-score, all)"
           + (f" + {v['binary_all_listed_C11']} binary (all listed, C11)" if v["binary_all_listed_C11"] else "")
           + f" + {v['sampled']} of {v['one_point_population']} 1-point (seed {a.sample_seed})" for c, v in sample_info.items()]
    if f_rule:
        md += ["", "## F drop rule (final calibration round)", ""]
        md += [f"- {r[0]} ({r[1]}): alpha {r[2]} -> {r[4]}" for r in f_rule["items"]]
        md += [f"- {f_rule['retained_of_F2_F4']} of F2-F4 retained -> F "
               f"{'DROPPED ENTIRELY' if f_rule['F_dropped_entirely'] else 'kept'}"]
    if q_rule:
        md += ["", "## Quotation fallback (final calibration round)", ""]
        md += [f"- {c}: alpha {C.fmt(v['alpha'])}, {v['with_quote_yes']} of {v['disagreement_units']} disagreement "
               f"units involve quote_affected = YES -> {v['outcome']}" for c, v in q_rule.items() if not c.startswith("_")]
        md += [f"- **Round level (Part B §5.3): {q_rule['_round_level_verdict']['outcome']}**"]
    C.write_text_exclusive(out / "ROUND_ANALYSIS.md", "\n".join(md) + "\n")
    return summary


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, nargs="+", help="long CSV file(s) of one round")
    ap.add_argument("--item-key", required=True)
    ap.add_argument("--stratum", required=True, choices=["random", "enriched", "all"])
    ap.add_argument("--disagreement-template", required=True)
    ap.add_argument("--one-point-sample-n", required=True, type=int,
                    help="1-point disagreements sampled per construct (protocol gives no size; record your choice)")
    ap.add_argument("--sample-seed", required=True, type=int)
    ap.add_argument("--final-calibration", action="store_true")
    ap.add_argument("--units-file", help="CSV with canonical_unit_id: analyse only these units (e.g. outlet-mention subset)")
    ap.add_argument("--exclude-units-file", help="CSV with canonical_unit_id: analyse all units except these")
    ap.add_argument("--allow-declaration-pending", action="store_true",
                    help="CALIBRATION rounds only: accept data whose self-declaration is not yet verified (PROVISIONAL)")
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=20261121)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    if a.one_point_sample_n < 0:
        ap.error("--one-point-sample-n must be >= 0")
    if Path(a.out_dir).exists():
        print(f"REFUSING: output directory exists: {a.out_dir}")
        return 2
    try:
        s = run(a)
    except (C.Refusal, ValueError) as e:
        print(f"REFUSING: {e}")
        return 2
    print(Path(a.out_dir, "ROUND_ANALYSIS.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
