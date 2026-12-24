"""Phase 5 RS feature-only prototype v1 — compute features and descriptive internal checks.
Run from the repository root:  python -I -B scripts/phase5_rs/run_phase5_rs.py OUT_DIR
OUT_DIR must not exist. Inputs read only. Uses the Phase 4 input-group definition (scripts/phase4_abs/abs_common.py)."""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "phase4_abs"))
import numpy as np
import pandas as pd

import abs_common as A
import rs_features as RS

SPEC = A.ROOT / "reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md"


def main():
    out = A.mkdir_new(sys.argv[1])
    if A.sha256_file(SPEC) != RS.SPEC_SHA256:
        raise A.ABSError("RS specification changed since it was frozen (hash mismatch)")
    started = datetime.now(timezone.utc).isoformat()
    df = A.load_records()
    g = df.sort_values("_rid").groupby("input_group_id", sort=True)
    units = pd.DataFrame([{"input_group_id": k, "content_cluster_id": x.iloc[0]["content_cluster_id"],
                           "event_id": ";".join(sorted(x.event_id.unique())), "representative_record_id": x.iloc[0]["record_id"],
                           "n_records": len(x), "body": x.iloc[0]["article_text"]} for k, x in g])
    feats = pd.DataFrame([RS.rs_features(b) for b in units.body])
    res = pd.concat([units.drop(columns="body"), feats], axis=1)
    A.write_csv(out / "rs_features.csv", res)
    desc = feats.describe(percentiles=[.25, .5, .75]).T
    desc["zero_share"] = (feats == 0).mean()
    A.write_csv(out / "rs_feature_distributions.csv", desc.reset_index().rename(columns={"index": "feature"}))
    corr = feats.drop(columns=["n_words", "n_sentences"]).corr(method="spearman")
    A.write_csv(out / "rs_feature_spearman_correlations.csv", corr.reset_index().rename(columns={"index": "feature"}))
    by_event = res[~res.event_id.str.contains(";")].groupby("event_id")[RS.FEATURES].median()
    A.write_csv(out / "rs_feature_medians_by_event.csv", by_event.reset_index())
    import sklearn, scipy
    A.write_json(out / "RUN_MANIFEST.json", {
        "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(), "status": RS.STATUS,
        "spec": {"path": str(SPEC.relative_to(A.ROOT)), "sha256": RS.SPEC_SHA256},
        "units": int(len(res)), "content_clusters": int(res.content_cluster_id.nunique()),
        "inputs": {str(A.DATA.relative_to(A.ROOT)): A.sha256_file(A.DATA), str(A.TEXTS.relative_to(A.ROOT)): A.sha256_file(A.TEXTS)},
        "code": {p.name: A.sha256_file(p) for p in sorted(HERE.glob("*.py"))} | {"abs_common.py": A.sha256_file(HERE.parent / "phase4_abs/abs_common.py")},
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
        "labels_read": "none (no S/F/D label, ABS output or event variable enters any feature)",
        "aggregate_score": "none"})
    print(f"{len(res)} units; features {len(RS.FEATURES)}; zero shares: "
          + ", ".join(f"{k}={v:.2f}" for k, v in desc["zero_share"].items() if v > 0.5))


if __name__ == "__main__":
    main()
