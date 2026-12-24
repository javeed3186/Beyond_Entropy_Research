"""Phase 4 ABS (v1, 2026-11-22) — shared data, splitting, metrics and I/O. Library module (no CLI).

Researcher decisions of 2026-11-22 implemented here (ledger P4-01 and Phase 4 scope answers):
  * P4-01 = YES, exploratory only: the v0 AI-assisted final_S/F/D labels may be used as training and evaluation
    targets; every result is EXPERIMENTAL and not validated against human labels.
  * Components only, no composite ABS.  * v0 constructs.  * 9-event pool (all eligible records).
Eligibility = the frozen Phase 2 decision (final_eligibility_decision in {eligible, eligible_with_quality_caveat}),
which predates the Phase 4 error review; the post-hoc Phase 4 S eligibility register is deliberately NOT used.
Unit = input group (identical normalised headline + body), as in scripts/reconcile_phase4_labels.py; groups whose
records carry conflicting labels for a construct are excluded for that construct (recorded, never resolved).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
DATA_SHA256 = "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"
TEXTS = ROOT / "data/processed/pilot_text_dataset_review_ready.csv"
RECONCILE = ROOT / "scripts/reconcile_phase4_labels.py"
ELIGIBLE = ("eligible", "eligible_with_quality_caveat")
CONSTRUCTS = {"S": "final_S", "F": "final_F", "D": "final_D"}
LABELS = [0, 1, 2, 3, 4]
SEED = 20261122
PROVENANCE_NOTE = ("EXPERIMENTAL — NOT VALIDATED: targets are v0 AI-assisted, researcher-approved labels "
                   "(not independent human labels); P4-01 exploratory use, researcher decision 2026-11-22")


class ABSError(Exception):
    """A documented refusal (invalid input, missing component, leakage)."""


def sha256_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _reconcile_module():
    spec = importlib.util.spec_from_file_location("reconcile_phase4_labels", RECONCILE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)            # module-level code only defines functions; main() is not called
    return m


REC = _reconcile_module()


def content_cluster_id(text: str) -> str:
    """Exactly reconcile_phase4_labels.py lines 151-153."""
    return "C_" + REC.digest(REC.normalize(text))[:16]


def input_group_id(title: str, text: str) -> str:
    """Exactly reconcile_phase4_labels.py lines 155-160."""
    return "I_" + REC.digest(REC.normalize(title) + "\n" + REC.normalize(text))[:16]


def load_records(data=DATA, texts=TEXTS, check_hash=True) -> pd.DataFrame:
    """Eligible records with article text matched by url (as reconcile_phase4_labels.py). Never modifies inputs."""
    if check_hash and sha256_file(data) != DATA_SHA256:
        raise ABSError(f"frozen dataset hash differs from {DATA_SHA256[:12]}…")
    df = pd.read_csv(data, dtype=str, keep_default_na=False, low_memory=False)
    df = df[df["final_eligibility_decision"].isin(ELIGIBLE)].copy()
    tx = pd.read_csv(texts, dtype=str, keep_default_na=False)
    if tx["url"].duplicated().any():
        raise ABSError("duplicate url in the text file")
    df = df.merge(tx[["url", "text"]].rename(columns={"text": "article_text"}), on="url", how="left", validate="one_to_one")
    if df["article_text"].isna().any() or df["article_text"].str.strip().eq("").any():
        raise ABSError("eligible record without article text")
    if df["title"].str.strip().eq("").any():
        raise ABSError("eligible record without headline")
    df["content_cluster_id"] = df["article_text"].map(content_cluster_id)
    df["input_group_id"] = [input_group_id(t, x) for t, x in zip(df["title"], df["article_text"])]
    df["_rid"] = pd.to_numeric(df["record_id"])
    for c in CONSTRUCTS.values():
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def build_units(df: pd.DataFrame, construct: str):
    """One row per input group for a construct. Returns (units, exclusions). No label is resolved or imputed."""
    col = CONSTRUCTS[construct]
    units, excl = [], []
    for gid, g in df.sort_values("_rid").groupby("input_group_id", sort=True):
        vals = sorted(g[col].dropna().unique().tolist())
        events = sorted(g["event_id"].unique())
        first = g.iloc[0]
        base = {"input_group_id": gid, "content_cluster_id": first["content_cluster_id"], "event_id": ";".join(events),
                "representative_record_id": first["record_id"], "record_ids": ";".join(g["record_id"]), "n_records": len(g)}
        if not vals:
            excl.append({**base, "reason": "no label"}); continue
        if len(vals) > 1 or g[col].isna().any():
            excl.append({**base, "reason": f"conflicting or partly missing labels {vals}"}); continue
        units.append({**base, "headline": first["title"], "body": first["article_text"], "label": int(vals[0])})
    return pd.DataFrame(units), pd.DataFrame(excl)


def cluster_folds(cluster_ids, k=5, seed=SEED) -> np.ndarray:
    """Fold index per unit: whole content clusters are assigned to folds (shuffled with `seed`, then the largest
    remaining cluster goes to the currently smallest fold). No cluster can appear in two folds."""
    ids = pd.Series(list(cluster_ids))
    sizes = ids.value_counts()
    rng = np.random.default_rng(seed)
    order = list(sizes.index); rng.shuffle(order)
    order.sort(key=lambda c: -sizes[c])                     # stable: ties keep the shuffled order
    load = [0] * k; fold_of = {}
    for c in order:
        f = int(np.argmin(load)); fold_of[c] = f; load[f] += sizes[c]
    folds = ids.map(fold_of).to_numpy()
    check_no_leakage(ids.to_numpy(), folds)
    return folds


def check_no_leakage(cluster_ids, folds):
    m = pd.DataFrame({"c": cluster_ids, "f": folds}).groupby("c")["f"].nunique()
    if (m > 1).any():
        raise ABSError(f"leakage: {int((m > 1).sum())} content cluster(s) in more than one fold")


def metrics(y, yhat, labels=LABELS) -> dict:
    from sklearn.metrics import (accuracy_score, cohen_kappa_score, confusion_matrix, f1_score,
                                 precision_recall_fscore_support)
    y, yhat = np.asarray(y), np.asarray(yhat)
    present = sorted(set(y.tolist()))
    p, r, f, s = precision_recall_fscore_support(y, yhat, labels=labels, zero_division=0)
    return {"n": int(len(y)), "accuracy": float(accuracy_score(y, yhat)),
            "macro_f1_present_classes": float(f1_score(y, yhat, labels=present, average="macro", zero_division=0)),
            "weighted_f1": float(f1_score(y, yhat, average="weighted", zero_division=0)),
            "quadratic_weighted_kappa": float(cohen_kappa_score(y, yhat, weights="quadratic", labels=labels))
            if len(set(y.tolist()) | set(yhat.tolist())) > 1 else float("nan"),
            "within_one_accuracy": float(np.mean(np.abs(y - yhat) <= 1)), "mae": float(np.mean(np.abs(y - yhat))),
            "per_class": {str(l): {"precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i]), "support": int(s[i])}
                          for i, l in enumerate(labels)},
            "confusion_matrix_rows_true_cols_pred": confusion_matrix(y, yhat, labels=labels).tolist()}


def cluster_bootstrap_ci(y, yhat, clusters, n_boot=1000, seed=SEED) -> dict:
    """95% percentile CI of macro-F1 (present classes) and QWK, resampling content clusters with replacement."""
    from sklearn.metrics import cohen_kappa_score, f1_score
    y, yhat, clusters = np.asarray(y), np.asarray(yhat), np.asarray(clusters)
    uc = np.unique(clusters); idx = {c: np.where(clusters == c)[0] for c in uc}
    rng = np.random.default_rng(seed); mf, qk = [], []
    for _ in range(n_boot):
        sel = np.concatenate([idx[c] for c in rng.choice(uc, size=len(uc), replace=True)])
        yy, pp = y[sel], yhat[sel]
        mf.append(f1_score(yy, pp, labels=sorted(set(yy.tolist())), average="macro", zero_division=0))
        if len(set(yy.tolist()) | set(pp.tolist())) > 1:
            qk.append(cohen_kappa_score(yy, pp, weights="quadratic", labels=LABELS))
    q = lambda a: [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))] if len(a) else [float("nan")] * 2
    return {"n_boot": n_boot, "seed": seed, "unit": "content cluster", "macro_f1_ci95": q(mf), "qwk_ci95": q(qk),
            "qwk_valid_resamples": len(qk)}


def mkdir_new(p) -> Path:
    p = Path(p)
    if p.exists():
        raise ABSError(f"output exists (refusing to overwrite): {p}")
    p.mkdir(parents=True)
    return p


def write_json(p, obj):
    with open(p, "x", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def write_csv(p, df: pd.DataFrame):
    with open(p, "x", encoding="utf-8", newline="") as fh:
        df.to_csv(fh, index=False)
