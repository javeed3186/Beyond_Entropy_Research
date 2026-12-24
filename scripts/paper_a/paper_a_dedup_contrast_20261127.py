"""Paper A: deduplication contrast by measure (V1, 6 events). Implements the pre-specified plan as amended.

Plan:   reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN.md               (sha256 37fb9696...)
A1:     reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN_AMENDMENT_A1.md  (sha256 f1a00477...)
A2:     reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN_AMENDMENT_A2.md  (sha256 9656f9ef...)
The plan documents are hash-checked at start; any change aborts the run.

Run from the repository root with .venv (numpy, pandas, scipy; no other dependencies; no network):
    .venv/Scripts/python.exe -I -B scripts/paper_a/paper_a_dedup_contrast_20261127.py --dry-run   # checks only
    .venv/Scripts/python.exe -I -B scripts/paper_a/paper_a_dedup_contrast_20261127.py             # full run
The full run writes ONLY to reports/paper_a/week2_20261127/results/ (created with exist_ok=False).
All inputs are read-only. S/F/D are AI-assisted labels; RS features are automatic text features.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy.stats import kruskal

REPO = Path(__file__).resolve().parents[2]
DOCS = REPO / "reports" / "paper_a" / "week2_20261127"
OUT = DOCS / "results"

# ---------------------------------------------------------------- inputs and expected hashes (plan §0; A2 §2)
INPUTS = {
    "v1_dataset": ("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv",
                   "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"),
    "texts": ("data/processed/pilot_text_dataset_review_ready.csv",
              "6cebb5b054e8df4622c676a2c5a49e3325108e09e0d7a7bbef2227c3eff7f730"),
    "rs_features": ("models/phase5_rs_v1/run_20261123/rs_features.csv",
                    "ab698f4f1be9c97c10603e7d7a816749c969a29e7d1e8f69554a95476e09cd53"),
    "canonical_units": ("phase2_v1/01_units/canonical_unit_table.csv",
                        "c665db8ed1a0f20a9f59b4ee92142f1cf49ab6492540ab0cf3b468f756c5203a"),
    "reconcile_script": ("scripts/reconcile_phase4_labels.py",
                         "2c70a537ecdb0d3133c196dc9cfa2d4a5f8177632232c868c765782ed48256ba"),
}
PLAN_DOCS = {
    "plan": ("reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN.md",
             "37fb969613009b19c896401ec5a3bf1c260919a19d15de7afb4db0649bf9d8fd"),
    "amendment_A1": ("reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN_AMENDMENT_A1.md",
                     "f1a00477a4be9703f72e93757b27e27ed6859dcf930e677384d7098539106c57"),
    "amendment_A2": ("reports/paper_a/week2_20261127/PAPER_A_ANALYSIS_PLAN_AMENDMENT_A2.md",
                     "9656f9ef5e3a5d3c14f32d053ba06f353231f279304547a7004f8859ac052f77"),
}
EVENTS = ["E001", "E002", "E005", "E006", "E008", "E009"]
ELIGIBLE = {"eligible", "eligible_with_quality_caveat"}
LABELS = ["final_S", "final_F", "final_D"]
R1 = ["attribution_verbs_per_1k_words", "according_to_per_1k_words", "quoted_spans_per_1k_words",
      "attributed_sentence_share", "named_attribution_sentence_share"]
RS = R1 + ["numeric_sentence_share", "hedged_sentence_share", "causal_connectives_per_1k_words",
           "contrastive_connectives_per_1k_words", "inferential_connectives_per_1k_words"]
MEASURES = LABELS + RS                      # 13 measures; S = final_S (plan P-1)
S_IDX = 0
CLUSTERINGS = {"exact": "exact_cluster_id", "jac050": "cand_jac_050", "jac060": "cand_jac_060",
               "jac070": "cand_jac_070"}    # A2 §1: Jaccard columns only
DECISION_CLUSTERINGS = ["exact", "jac060"]  # A1 §1
EXPECTED = {"records": 702, "records_D": 701, "input_groups": 517, "exact": 486, "jac050": 446, "jac060": 453,
            "jac070": 458, "cross_event_components": 0}
B_DRAW, B_BOOT, MASTER_SEED = 1000, 2000, 20261127
STREAMS = [f"draws_{c}" for c in CLUSTERINGS] + [f"boot_{c}" for c in CLUSTERINGS]   # spawn order (plan §7)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def abort(msg: str):
    raise SystemExit(f"ABORT: {msg}")


# ---------------------------------------------------------------- §0 checks and data assembly
def check_hashes() -> dict:
    got = {}
    for name, (rel, expected) in {**INPUTS, **PLAN_DOCS}.items():
        p = REPO / rel
        if not p.is_file():
            abort(f"missing input {rel}")
        h = sha(p)
        if h != expected:
            abort(f"hash mismatch for {rel}: {h} != {expected}")
        got[name] = {"path": rel, "sha256": h}
    return got


def load_reconcile():
    spec = importlib.util.spec_from_file_location("rec", REPO / INPUTS["reconcile_script"][0])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)            # defines normalize() and digest() at import
    return mod


def assemble() -> tuple[pd.DataFrame, dict]:
    rec = load_reconcile()
    v1 = pd.read_csv(REPO / INPUTS["v1_dataset"][0], low_memory=False, dtype={"record_id": str})
    v1 = v1[v1["final_eligibility_decision"].isin(ELIGIBLE) & v1["event_id"].isin(EVENTS)].copy()
    for c in LABELS:
        v1[c] = pd.to_numeric(v1[c], errors="coerce")
    tx = pd.read_csv(REPO / INPUTS["texts"][0], dtype=str).fillna("")
    if tx["url"].duplicated().any():
        abort("duplicate url in the text file (url match would be ambiguous)")
    df = v1.merge(tx[["url", "text"]].rename(columns={"text": "article_text"}), on="url", how="left",
                  validate="one_to_one")
    if df["article_text"].isna().any() or df["article_text"].str.strip().eq("").any():
        abort("records without article text after the url match")
    df["cluster_from_text"] = df["article_text"].map(lambda t: "C_" + rec.digest(rec.normalize(t))[:16])

    cu = pd.read_csv(REPO / INPUTS["canonical_units"][0], dtype=str)
    keep = ["record_id", "event_id", "exact_cluster_id", "input_group_id"] + [CLUSTERINGS[c] for c in CLUSTERINGS
                                                                            if c != "exact"]
    df = df.merge(cu[keep].rename(columns={"event_id": "cu_event_id"}), on="record_id", how="left",
                  validate="one_to_one")
    if df["exact_cluster_id"].isna().any():
        abort("records missing from canonical_unit_table.csv")
    if (df["cu_event_id"] != df["event_id"]).any():
        abort("event_id differs between the V1 dataset and canonical_unit_table.csv")
    mism = int((df["cluster_from_text"] != df["exact_cluster_id"]).sum())
    if mism:
        abort(f"{mism} records: exact cluster recomputed from `text` differs from canonical_unit_table.csv")

    rs = pd.read_csv(REPO / INPUTS["rs_features"][0], dtype={"input_group_id": str, "content_cluster_id": str})
    rs6 = rs[rs["event_id"].isin(EVENTS)]
    if set(rs6["input_group_id"]) != set(df["input_group_id"]):
        abort("input groups in rs_features.csv (6 events) differ from canonical_unit_table.csv")
    df = df.merge(rs[["input_group_id", "content_cluster_id"] + RS], on="input_group_id", how="left",
                  validate="many_to_one")
    if (df["content_cluster_id"] != df["exact_cluster_id"]).any():
        abort("rs_features content_cluster_id differs from the record's exact cluster")
    if df[RS].isna().any().any():
        abort("missing RS feature values")

    counts = {"records": len(df), "records_D": int(df["final_D"].notna().sum()),
              "input_groups": df["input_group_id"].nunique()}
    for c, col in CLUSTERINGS.items():
        # within-event rule (plan §3; A2 §2b): a component spanning events is split by event
        counts[c] = len(df.drop_duplicates(["event_id", col]))
    counts["cross_event_components"] = int(sum((df.groupby(CLUSTERINGS[c])["event_id"].nunique() > 1).sum()
                                               for c in CLUSTERINGS))
    for c in CLUSTERINGS:          # each exact cluster must lie inside one component
        if (df.groupby(["event_id", "exact_cluster_id"])[CLUSTERINGS[c]].nunique() > 1).any():
            abort(f"exact clusters not nested in {c} components")
    for k, v in EXPECTED.items():
        if counts[k] != v:
            abort(f"expected {k} = {v}, found {counts[k]}")
    counts["text_vs_full_article_text_cluster_mismatches"] = int(
        (df["full_article_text"].fillna("").map(lambda t: "C_" + rec.digest(rec.normalize(t))[:16])
         != df["exact_cluster_id"]).sum())          # plan P-5, reported only
    return df.reset_index(drop=True), counts


# ---------------------------------------------------------------- structures
class Structure:
    """Records -> input groups (L1) -> L2 units for one clustering (all within event)."""

    def __init__(self, df: pd.DataFrame, col: str):
        self.ev = pd.Categorical(df["event_id"], categories=EVENTS).codes.astype(int)
        self.X = df[MEASURES].to_numpy(float)
        ig_key = df["event_id"] + "|" + df["input_group_id"]
        u_key = df["event_id"] + "|" + df[col]
        self.ig_of = pd.factorize(ig_key, sort=True)[0]
        self.u_of = pd.factorize(u_key, sort=True)[0]
        self.n_ig, self.n_u = self.ig_of.max() + 1, self.u_of.max() + 1
        self.ig_recs = [np.flatnonzero(self.ig_of == g) for g in range(self.n_ig)]
        self.u_igs = [np.unique(self.ig_of[self.u_of == u]) for u in range(self.n_u)]
        self.ig_ev = np.array([self.ev[r[0]] for r in self.ig_recs])
        self.u_ev = np.array([self.ig_ev[g[0]] for g in self.u_igs])
        self.u_recs = [np.concatenate([self.ig_recs[g] for g in gs]) for gs in self.u_igs]


def eta2_h(values: np.ndarray, events: np.ndarray) -> float:
    """eta^2_H = max(0, (H - k + 1)/(n - k)), k = 6 (plan §0). NaN if any event is empty or H undefined."""
    ok = ~np.isnan(values)
    v, e = values[ok], events[ok]
    groups = [v[e == k] for k in range(len(EVENTS))]
    if any(len(g) == 0 for g in groups):
        return np.nan
    try:
        H = kruskal(*groups).statistic
    except ValueError:
        return np.nan
    if not np.isfinite(H):
        return np.nan
    n, k = len(v), len(groups)
    return max(0.0, (H - k + 1) / (n - k))


def pick(members: list, rng) -> np.ndarray:
    return np.array([m[int(rng.random() * len(m))] for m in members])


def unit_values(X, chosen_rec: np.ndarray, unit_recs: list) -> np.ndarray:
    """Values of all measures for one chosen record per unit. If the chosen record lacks a measure (D: 1 record),
    the first member with a value is used for that measure (deterministic fallback; same draw otherwise)."""
    vals = X[chosen_rec].copy()
    bad = np.argwhere(np.isnan(vals))
    for u, m in bad:
        alt = [r for r in unit_recs[u] if not np.isnan(X[r, m])]
        vals[u, m] = X[alt[0], m] if alt else np.nan
    return vals


def draw_L1(st: Structure, ig_ids: np.ndarray, rng) -> np.ndarray:
    chosen = pick([st.ig_recs[g] for g in ig_ids], rng)
    return unit_values(st.X, chosen, [st.ig_recs[g] for g in ig_ids])


def draw_L2(st: Structure, u_ids: np.ndarray, rng) -> np.ndarray:
    """Two-stage draw (plan §1): a member input group uniformly, then a record uniformly within it.
    Labels use the record; RS uses that record's input-group value (identical within the group)."""
    igs = pick([st.u_igs[u] for u in u_ids], rng)
    chosen = pick([st.ig_recs[g] for g in igs], rng)
    return unit_values(st.X, chosen, [st.u_recs[u] for u in u_ids])


def means_L1(st: Structure) -> np.ndarray:
    return np.vstack([np.nanmean(st.X[r], axis=0) for r in st.ig_recs])


def means_L2(st: Structure) -> np.ndarray:
    """Cluster-mean variant: labels = mean over member records; RS = mean over member input groups."""
    out = np.empty((st.n_u, len(MEASURES)))
    nl = len(LABELS)
    for u in range(st.n_u):
        out[u, :nl] = np.nanmean(st.X[st.u_recs[u], :nl], axis=0)
        out[u, nl:] = np.mean([st.X[st.ig_recs[g][0], nl:] for g in st.u_igs[u]], axis=0)
    return out


def etas(vals: np.ndarray, events: np.ndarray) -> np.ndarray:
    return np.array([eta2_h(vals[:, m], events) for m in range(vals.shape[1])])


# ---------------------------------------------------------------- §1 representative draws
def draw_distribution(st: Structure, rng) -> dict:
    l1 = np.empty((B_DRAW, len(MEASURES)))
    l2 = np.empty((B_DRAW, len(MEASURES)))
    all_ig, all_u = np.arange(st.n_ig), np.arange(st.n_u)
    for b in range(B_DRAW):
        l1[b] = etas(draw_L1(st, all_ig, rng), st.ig_ev)
        l2[b] = etas(draw_L2(st, all_u, rng), st.u_ev)
    return {"L1": l1, "L2": l2,
            "L0_point": etas(st.X, st.ev),
            "L1_cluster_mean": etas(means_L1(st), st.ig_ev),
            "L2_cluster_mean": etas(means_L2(st), st.u_ev)}


# ---------------------------------------------------------------- §2 cluster bootstrap (fresh draw per resample)
def bootstrap(st: Structure, rng) -> dict:
    by_event = [np.flatnonzero(st.u_ev == k) for k in range(len(EVENTS))]
    e0 = np.empty((B_BOOT, len(MEASURES)))
    e1 = np.empty_like(e0)
    e2 = np.empty_like(e0)
    for b in range(B_BOOT):
        drawn = np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in by_event])
        # each drawn copy is a distinct cluster; its input groups and records come with it
        recs = np.concatenate([st.u_recs[u] for u in drawn])
        ig_copies = np.concatenate([st.u_igs[u] for u in drawn])
        e0[b] = etas(st.X[recs], st.ev[recs])
        e1[b] = etas(draw_L1(st, ig_copies, rng), st.ig_ev[ig_copies])
        e2[b] = etas(draw_L2(st, drawn, rng), st.u_ev[drawn])
    return {"L0": e0, "L1": e1, "L2": e2}


def pct(a: np.ndarray) -> tuple:
    a = a[~np.isnan(a)]
    if len(a) == 0:
        return (np.nan, np.nan, np.nan, 0)
    return (float(np.percentile(a, 2.5)), float(np.median(a)), float(np.percentile(a, 97.5)), int(len(a)))


def trunc_share(*arrs) -> float:
    ok = np.all([~np.isnan(a) for a in arrs], axis=0)
    hit = np.any([a == 0 for a in arrs], axis=0) & ok
    return float(hit.sum() / ok.sum()) if ok.sum() else np.nan


# ---------------------------------------------------------------- §4 label consistency (descriptive)
def label_consistency(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for level, key in (("L1_input_group", "input_group_id"), ("L2_exact_cluster", "exact_cluster_id")):
        g = df.groupby(["event_id", key])
        multi = [grp for _, grp in g if len(grp) >= 2]
        for lab in LABELS:
            ranges = [grp[lab].max() - grp[lab].min() for grp in multi if grp[lab].notna().sum() >= 2]
            ranges = pd.Series(ranges, dtype=float)
            rows.append({"level": level, "label": lab, "multi_member_groups": len(multi),
                         "groups_with_2plus_values": int(len(ranges)),
                         "groups_with_disagreement": int((ranges > 0).sum()),
                         "share_with_disagreement": float((ranges > 0).mean()) if len(ranges) else np.nan,
                         "range_distribution": json.dumps({str(k): int(v) for k, v in
                                                           ranges.value_counts().sort_index().items()})})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="run only the input-hash and count checks")
    args = ap.parse_args()
    t0 = time.time()
    hashes = check_hashes()
    df, counts = assemble()
    print(json.dumps({"input_and_plan_hashes": "verified", "counts": counts}, indent=1))
    if args.dry_run:
        print("DRY RUN: checks passed; nothing written.")
        return
    OUT.mkdir(parents=False, exist_ok=False)
    seqs = dict(zip(STREAMS, np.random.SeedSequence(MASTER_SEED).spawn(len(STREAMS))))

    draw_rows, ci_rows, pair_rows, unit_rows, decision = [], [], [], [], {}
    for c, col in CLUSTERINGS.items():
        st = Structure(df, col)
        per_event = pd.Series(st.u_ev).value_counts().sort_index()
        unit_rows.append({"clustering": c, "column": col, "units_total": int(st.n_u),
                          "fewer_units_than_exact": EXPECTED["exact"] - int(st.n_u),
                          "components_split_by_event": 0,   # verified 0 cross-event in assemble()
                          **{EVENTS[k]: int(v) for k, v in per_event.items()},
                          "component_size_distribution": json.dumps(
                              {str(k): int(v) for k, v in pd.Series([len(r) for r in st.u_recs])
                               .value_counts().sort_index().items()})})
        dd = draw_distribution(st, np.random.default_rng(seqs[f"draws_{c}"]))
        for m, name in enumerate(MEASURES):
            draw_rows.append({"clustering": c, "measure": name, "level": "L0", "variant": "point",
                              "eta2_H": dd["L0_point"][m]})
            for lvl in ("L1", "L2"):
                lo, med, hi, n = pct(dd[lvl][:, m])
                draw_rows.append({"clustering": c, "measure": name, "level": lvl, "variant": "draws",
                                  "draw_median": med, "draw_p2_5": lo, "draw_p97_5": hi, "valid_draws": n,
                                  "truncated_share": trunc_share(dd[lvl][:, m])})
                draw_rows.append({"clustering": c, "measure": name, "level": lvl, "variant": "cluster_mean",
                                  "eta2_H": dd[f"{lvl}_cluster_mean"][m]})
        bt = bootstrap(st, np.random.default_rng(seqs[f"boot_{c}"]))
        quantities = {"eta_L0": (bt["L0"],), "eta_L1": (bt["L1"],), "eta_L2": (bt["L2"],),
                      "diff_L0_minus_L2": (bt["L0"], bt["L2"]), "diff_L1_minus_L2": (bt["L1"], bt["L2"])}
        for m, name in enumerate(MEASURES):
            for q, terms in quantities.items():
                vals = terms[0][:, m] if len(terms) == 1 else terms[0][:, m] - terms[1][:, m]
                lo, med, hi, n = pct(vals)
                ci_rows.append({"clustering": c, "measure": name, "quantity": q, "ci_lo": lo,
                                "boot_median": med, "ci_hi": hi, "valid_resamples": n,
                                "truncated_share": trunc_share(*[t[:, m] for t in terms])})
        dS = bt["L0"][:, S_IDX] - bt["L2"][:, S_IDX]
        lo_s, _, hi_s, _ = pct(dS)
        cond = {"a_S_diff_ci_excludes_0": bool(lo_s > 0 or hi_s < 0), "S_diff_ci": [lo_s, hi_s], "b": {}}
        for f in R1:
            j = MEASURES.index(f)
            delta = dS - (bt["L0"][:, j] - bt["L2"][:, j])            # same resamples (A1 §1)
            lo, med, hi, n = pct(delta)
            pair_rows.append({"clustering": c, "feature": f, "ci_lo": lo, "boot_median": med, "ci_hi": hi,
                              "valid_resamples": n, "truncated_share_any_term": trunc_share(
                                  bt["L0"][:, S_IDX], bt["L2"][:, S_IDX], bt["L0"][:, j], bt["L2"][:, j])})
            cond["b"][f] = {"ci": [lo, hi], "excludes_0": bool(lo > 0 or hi < 0), "above_0": bool(lo > 0),
                            "below_0": bool(hi < 0)}
        cond["b_all_excludes_0"] = all(v["excludes_0"] for v in cond["b"].values())
        cond["b_all_above_0"] = all(v["above_0"] for v in cond["b"].values())
        cond["b_any_below_0"] = any(v["below_0"] for v in cond["b"].values())
        decision[c] = cond

    dec = {c: decision[c] for c in DECISION_CLUSTERINGS}
    decision_out = {
        "rule": "A1 §1 (computed booleans only)",
        "per_clustering": dec,
        "measure_dependent_distortion": all(d["a_S_diff_ci_excludes_0"] and d["b_all_excludes_0"]
                                            for d in dec.values()),
        "sign_all_delta_above_0_at_both": all(d["b_all_above_0"] for d in dec.values()),
        "sign_any_delta_below_0_at_either": any(d["b_any_below_0"] for d in dec.values()),
        "sensitivity_other_clusterings": {c: decision[c] for c in CLUSTERINGS if c not in DECISION_CLUSTERINGS},
    }
    pd.DataFrame(unit_rows).to_csv(OUT / "neardup_unit_counts.csv", index=False)
    pd.DataFrame(draw_rows).to_csv(OUT / "eta2H_levels_draws_and_cluster_means.csv", index=False)
    pd.DataFrame(ci_rows).to_csv(OUT / "bootstrap_cis.csv", index=False)
    pd.DataFrame(pair_rows).to_csv(OUT / "paired_differences_S_vs_R1.csv", index=False)
    label_consistency(df).to_csv(OUT / "label_consistency.csv", index=False)
    (OUT / "decision_rule.json").write_text(json.dumps(decision_out, indent=1), encoding="utf-8")
    meta = {"script": str(Path(__file__).relative_to(REPO)), "script_sha256": sha(Path(__file__)),
            "inputs_and_plan_docs": hashes, "counts": counts, "events": EVENTS, "measures": MEASURES,
            "B_draw": B_DRAW, "B_boot": B_BOOT, "master_seed": MASTER_SEED, "seed_stream_spawn_order": STREAMS,
            "python": sys.version, "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
            "platform": platform.platform(), "runtime_seconds": round(time.time() - t0, 1),
            "outputs_sha256": {p.name: sha(p) for p in sorted(OUT.iterdir())}}
    (OUT / "RUN_METADATA.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    print(f"done in {meta['runtime_seconds']} s; outputs in {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
