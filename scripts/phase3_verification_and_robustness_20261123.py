"""Phase 3 verification and justified robustness checks (2026-11-23).

Usage (repository root):  python -I -B scripts/phase3_verification_and_robustness_20261123.py <NEW_OUTPUT_DIR>

Reads only. Nothing in Phase3_Analysis/ is modified. The original primary analysis is not replaced.

V  Verification: independent recomputation of every Phase 3 table the report relies on, compared with the existing CSVs,
   plus each number quoted in PHASE3_FINAL_ANALYSIS_REPORT.md.
R1 Effect-size definitions. The existing column `epsilon_squared` = (H - k + 1)/(n - k), which is eta^2_H
   (Tomczak & Tomczak 2014). Epsilon^2_H = H / (n - 1) is also reported. No test or p-value changes.
R2 Uncertainty of effect sizes. Event-stratified cluster bootstrap (B = 2000, seed 20261122): clusters are resampled
   with replacement within each event, all records of a drawn cluster are kept. Two cluster definitions:
   (a) content cluster (syndicated copies; scripts/reconcile_phase4_labels.py normalize/digest),
   (b) media domain (articles from one outlet are not independent; report §8, limitation 5).
   Percentile 95 % CIs for eta^2_H and for each pairwise rank-biserial r.
R3 Influence of single sources. Leave-one-domain-out: the omnibus test is recomputed without each domain in turn.
All outputs are exploratory and describe AI-assisted labels (not independent human annotation).
"""
import hashlib
import importlib.util
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu

R = Path.cwd()
DATA = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
DATA_SHA = "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"
TEXTS = R / "data/processed/pilot_text_dataset_review_ready.csv"
T = R / "Phase3_Analysis/tables"
EVENTS = ["E001", "E002", "E005", "E006", "E008", "E009"]
SCORES = ["final_S", "final_F", "final_D"]
SEED, B = 20261122, 2000
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P3 = load_module("p3inf", R / "phase3_event_inferential_analysis.py")      # original holm_adjust()
REC = load_module("rec", R / "scripts/reconcile_phase4_labels.py")


def eta2_h(H, n, k):
    return max(0.0, (H - k + 1) / (n - k))


def eps2_h(H, n):
    return H / (n - 1)


def omnibus(frame, score):
    g = [frame.loc[frame.event_id == e, score].dropna().to_numpy() for e in EVENTS]
    g = [x for x in g if len(x)]
    H, p = kruskal(*g)
    n = sum(len(x) for x in g)
    return H, p, n, len(g)


def rank_biserial(a, b):
    U = mannwhitneyu(a, b, alternative="two-sided", method="asymptotic").statistic
    return 2 * U / (len(a) * len(b)) - 1


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    if sha(DATA) != DATA_SHA:
        sys.exit("STOP: frozen dataset hash differs")
    raw = pd.read_csv(DATA, low_memory=False)
    df = raw[raw.final_eligibility_decision.isin(["eligible", "eligible_with_quality_caveat"])].copy()
    for s in SCORES:
        df[s] = pd.to_numeric(df[s], errors="coerce")
    txt = pd.read_csv(TEXTS, low_memory=False).drop_duplicates("url").set_index("url")["text"]
    df["content_cluster"] = df.url.map(lambda u: "C_" + REC.digest(REC.normalize(txt[u]))[:16] if u in txt.index and isinstance(txt[u], str) else "NA_" + str(u))
    checks = []

    def chk(name, expected, actual, tol=1e-9):
        ok = (abs(float(expected) - float(actual)) <= tol) if isinstance(expected, (int, float, np.floating, np.integer)) else expected == actual
        checks.append({"check": name, "expected_reported": expected, "recomputed": actual, "tolerance": tol, "match": bool(ok)})

    # ---------------- V: population and descriptives
    chk("records total", 759, len(raw))
    chk("included records", 733, len(df))
    vc = df.final_eligibility_decision.value_counts()
    chk("eligible", 726, int(vc.get("eligible", 0)))
    chk("eligible_with_quality_caveat", 7, int(vc.get("eligible_with_quality_caveat", 0)))
    chk("excluded", 26, int((raw.final_eligibility_decision == "excluded").sum()))
    chk("complete S/F/D triplets", 732, int(df[SCORES].notna().all(axis=1).sum()))
    desc = pd.read_csv(T / "S_F_D_descriptive_statistics.csv", encoding="utf-8-sig").set_index("score")
    for s in SCORES:
        x = df[s].dropna()
        for col, val in (("n", len(x)), ("mean", x.mean()), ("sd", x.std(ddof=1)), ("median", x.median()),
                         ("q1", x.quantile(.25)), ("q3", x.quantile(.75)), ("minimum", x.min()), ("maximum", x.max())):
            chk(f"descriptive {s} {col} (table)", float(desc.loc[s, col]), float(val), 1e-9)
        fq = pd.read_csv(T / f"{s}_frequency.csv", encoding="utf-8-sig")
        rc = x.value_counts()
        for _, r in fq.iterrows():
            chk(f"frequency {s}={int(r.score_value)} (table)", int(r["count"]), int(rc.get(r.score_value, 0)))
    chk("report: D = 0 count", 641, int((df.final_D == 0).sum()))
    chk("report: S in {0,1}", 561, int(df.final_S.isin([0, 1]).sum()))
    chk("report: F = 2", 329, int((df.final_F == 2).sum()))
    es = pd.read_csv(T / "event_sample_sizes.csv", encoding="utf-8-sig")
    ecol = [c for c in es.columns if "record" in c.lower() or c.lower() in ("n", "included")][0]
    for _, r in es.iterrows():
        chk(f"event size {r.event_id} (table)", int(r[ecol]), int((df.event_id == r.event_id).sum()))
    elig_only = df[df.final_eligibility_decision == "eligible"]
    for s, v in (("final_S", 0.979), ("final_F", 1.901), ("final_D", 0.183)):
        chk(f"report: eligible-only mean {s} (3 dp)", v, round(float(elig_only[s].mean()), 3), 0.0005)
    # domain coverage
    cov = pd.read_csv(T / "domain_comparison_coverage.csv", encoding="utf-8-sig").set_index("score")
    for s in SCORES:
        x = df[[s, "domain"]].dropna()
        dn = x.domain.value_counts()
        chk(f"domains with scores {s} (table)", int(cov.loc[s, "unique_domains_with_scores"]), int(len(dn)))
        chk(f"domains n>=5 {s} (table)", int(cov.loc[s, "domains_meeting_minimum_n"]), int((dn >= 5).sum()))
        chk(f"articles in domains n>=5 {s} (table)", int(cov.loc[s, "articles_in_domains_meeting_minimum_n"]), int(dn[dn >= 5].sum()))
    six = df[df.event_id.isin(EVENTS)]
    chk("(event, content cluster) units in six events = task3 dedup analysis", 486,
        int(six.groupby(["event_id", "content_cluster"]).ngroups))
    for e, nd, eff, top in (("E001", 161, 152.73, 1.8), ("E002", 37, 15.47, 13.2)):
        x = six.loc[six.event_id == e, "domain"].value_counts(normalize=True)
        chk(f"report: {e} domains", nd, int(len(x)))
        chk(f"report: {e} effective number of domains (2 dp)", eff, round(float(1 / (x ** 2).sum()), 2), 0.005)
        chk(f"report: {e} largest domain share % (1 dp)", top, round(float(100 * x.max()), 1), 0.05)

    # ---------------- V + R1: omnibus
    ko = pd.read_csv(T / "event_kruskal_wallis_tests.csv", encoding="utf-8-sig").set_index("score")
    om_rows = []
    for s in SCORES:
        H, p, n, k = omnibus(six, s)
        om_rows.append({"score": s, "n": n, "k": k, "H": H, "p": p, "eta2_H_(existing_column_epsilon_squared)": eta2_h(H, n, k),
                        "epsilon2_H=H/(n-1)": eps2_h(H, n)})
        chk(f"omnibus {s} H (table)", float(ko.loc[s, "kruskal_H"]), H, 1e-8)
        chk(f"omnibus {s} n (table)", int(ko.loc[s, "total_n"]), n)
        chk(f"omnibus {s} existing epsilon_squared == eta2_H formula", float(ko.loc[s, "epsilon_squared"]), eta2_h(H, n, k), 1e-12)
    om = pd.DataFrame(om_rows)
    om["holm_p"] = P3.holm_adjust(om.p.values)
    for _, r in om.iterrows():
        chk(f"omnibus {r.score} Holm p (table, relative)", 1.0, float(r.holm_p / ko.loc[r.score, "holm_adjusted_p"]), 1e-9)
    # pairwise
    pw_t = pd.read_csv(T / "event_pairwise_mann_whitney_tests.csv", encoding="utf-8-sig")
    pw = []
    for s in SCORES:
        for a, b in combinations(EVENTS, 2):
            xa, xb = six.loc[six.event_id == a, s].dropna().to_numpy(), six.loc[six.event_id == b, s].dropna().to_numpy()
            res = mannwhitneyu(xa, xb, alternative="two-sided", method="asymptotic")
            pw.append({"score": s, "event_a": a, "event_b": b, "U": res.statistic, "p": res.pvalue, "r_rb": 2 * res.statistic / (len(xa) * len(xb)) - 1})
    pw = pd.DataFrame(pw)
    pw["holm_p"] = P3.holm_adjust(pw.p.values)
    m = pw.merge(pw_t, on=["score", "event_a", "event_b"])
    chk("pairwise rows matched", 45, len(m))
    chk("pairwise max |U diff|", 0.0, float((m.U - m.mann_whitney_U).abs().max()), 1e-9)
    chk("pairwise max |r diff|", 0.0, float((m.r_rb - m.rank_biserial_effect).abs().max()), 1e-12)
    chk("pairwise significance flags identical", True, bool(((m.holm_p < .05) == m.adjusted_significant_0_05).all()))
    for s, nsig in (("final_S", 9), ("final_F", 8), ("final_D", 4)):
        chk(f"report: significant pairs {s}", nsig, int((pw[pw.score == s].holm_p < .05).sum()))

    # ---------------- R2: stratified cluster bootstrap
    rng = np.random.default_rng(SEED)
    boot = {"content_cluster": {}, "domain": {}}
    for ctype, ccol in (("content_cluster", "content_cluster"), ("domain", "domain")):
        groups = {e: [g.index.to_numpy() for _, g in six[six.event_id == e].groupby(ccol)] for e in EVENTS}
        eta = {s: [] for s in SCORES}
        rrb = {(s, a, b): [] for s in SCORES for a, b in combinations(EVENTS, 2)}
        for _ in range(B):
            idx = np.concatenate([np.concatenate([groups[e][j] for j in rng.integers(0, len(groups[e]), len(groups[e]))]) for e in EVENTS])
            bs = six.loc[idx]
            for s in SCORES:
                g = {e: bs.loc[bs.event_id == e, s].dropna().to_numpy() for e in EVENTS}
                allv = np.concatenate(list(g.values()))
                if len(np.unique(allv)) < 2:
                    eta[s].append(np.nan)
                else:
                    H, _ = kruskal(*g.values())
                    eta[s].append(eta2_h(H, len(allv), len(EVENTS)))
                for a, b in combinations(EVENTS, 2):
                    rrb[(s, a, b)].append(rank_biserial(g[a], g[b]) if len(np.unique(np.r_[g[a], g[b]])) > 1 else 0.0)
        boot[ctype] = {"eta": eta, "rrb": rrb, "n_clusters": {e: len(groups[e]) for e in EVENTS}}
    rows = []
    for _, r in om.iterrows():
        row = {"score": r.score, "n": r.n, "H": r.H, "holm_p": r.holm_p, "eta2_H": r["eta2_H_(existing_column_epsilon_squared)"],
               "epsilon2_H": r["epsilon2_H=H/(n-1)"]}
        for ct in ("content_cluster", "domain"):
            v = np.asarray(boot[ct]["eta"][r.score], float)
            v = v[~np.isnan(v)]
            row[f"eta2_H_CI95_lo_{ct}"], row[f"eta2_H_CI95_hi_{ct}"] = np.percentile(v, [2.5, 97.5])
            row[f"valid_boot_{ct}"] = len(v)
        rows.append(row)
    omnibus_ci = pd.DataFrame(rows)
    prow = []
    for _, r in pw.iterrows():
        row = {"score": r.score, "event_a": r.event_a, "event_b": r.event_b, "r_rank_biserial": r.r_rb, "holm_p": r.holm_p,
               "significant_holm_0_05": r.holm_p < .05}
        for ct in ("content_cluster", "domain"):
            v = np.asarray(boot[ct]["rrb"][(r.score, r.event_a, r.event_b)])
            lo, hi = np.percentile(v, [2.5, 97.5])
            row[f"r_CI95_lo_{ct}"], row[f"r_CI95_hi_{ct}"] = lo, hi
            row[f"CI_excludes_0_{ct}"] = bool(lo > 0 or hi < 0)
        prow.append(row)
    pairwise_ci = pd.DataFrame(prow)

    # ---------------- R3: leave-one-domain-out
    lodo = []
    for s in SCORES:
        base = eta2_h(*[omnibus(six, s)[i] for i in (0, 2, 3)])
        for d in sorted(six.domain.dropna().unique()):
            sub = six[six.domain != d]
            H, p, n, k = omnibus(sub, s)
            lodo.append({"score": s, "dropped_domain": d, "articles_dropped": int((six.domain == d).sum()), "n": n, "H": H, "p": p,
                         "eta2_H": eta2_h(H, n, k), "delta_eta2_H": eta2_h(H, n, k) - base})
    lodo = pd.DataFrame(lodo)
    lodo_sum = lodo.groupby("score").apply(lambda g: pd.Series({
        "domains_tested": len(g), "eta2_H_min": g.eta2_H.min(), "eta2_H_max": g.eta2_H.max(),
        "domain_with_largest_drop": g.loc[g.delta_eta2_H.idxmin(), "dropped_domain"],
        "largest_drop": g.delta_eta2_H.min(), "max_p": g.p.max()}), include_groups=False).reset_index()

    # ---------------- write
    pd.DataFrame(checks).to_csv(out / "V_verification_checks.csv", index=False)
    omnibus_ci.to_csv(out / "R1_R2_omnibus_effect_sizes_and_CIs.csv", index=False)
    pairwise_ci.to_csv(out / "R2_pairwise_rank_biserial_CIs.csv", index=False)
    lodo.to_csv(out / "R3_leave_one_domain_out_all.csv", index=False)
    lodo_sum.to_csv(out / "R3_leave_one_domain_out_summary.csv", index=False)
    meta = {"script": Path(__file__).name, "script_sha256": sha(__file__), "dataset_sha256": DATA_SHA,
            "texts_sha256": sha(TEXTS), "seed": SEED, "bootstrap_resamples": B, "events": EVENTS,
            "clusters_per_event": {ct: boot[ct]["n_clusters"] for ct in boot},
            "unmatched_text_records": int(df.content_cluster.str.startswith("NA_").sum()),
            "checks": len(checks), "checks_failed": int(sum(not c["match"] for c in checks)),
            "note": "Exploratory; AI-assisted labels; original Phase 3 outputs unchanged"}
    (out / "RUN_METADATA.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("checks", "checks_failed", "unmatched_text_records", "clusters_per_event")}, indent=1))
    print(omnibus_ci.round(4).to_string(index=False))
    print(lodo_sum.round(4).to_string(index=False))
    for ct in ("content_cluster", "domain"):
        print(ct, "pairs significant (Holm) whose CI excludes 0:",
              pairwise_ci.groupby("score").apply(lambda g: f"{int((g.significant_holm_0_05 & g[f'CI_excludes_0_{ct}']).sum())}/{int(g.significant_holm_0_05.sum())} sig; {int(g[f'CI_excludes_0_{ct}'].sum())}/15 CI excl 0", include_groups=False).to_dict())
    bad = [c for c in checks if not c["match"]]
    for c in bad:
        print("MISMATCH:", c)


if __name__ == "__main__":
    main()
