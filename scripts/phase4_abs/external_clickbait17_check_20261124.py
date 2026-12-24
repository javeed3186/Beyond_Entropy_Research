"""External criterion check of ABS against Webis-Clickbait-17 human judgments (EXPLORATORY; specified 2026-11-24,
before the first run).

Usage (repository root):  python -I -B scripts/phase4_abs/external_clickbait17_check_20261124.py <NEW_OUTPUT_DIR>

Data: Webis Clickbait Corpus 2017, release clickbait17-train-170331 (Zenodo 10.5281/zenodo.5530410, CC BY 4.0;
Potthast et al., COLING 2018).
- Downloaded unchanged to data/external/webis_clickbait17/raw_download_20261124/ (SHA-256 aea6a8d0…).
- Only instances.jsonl and truth.jsonl were extracted, unchanged, to extracted_jsonl_20261124/.

What the human data are:
- five crowd judgments per post (values 0, 1/3, 2/3, 1);
- no annotator IDs, so the five values are exchangeable;
- the judged text is the Twitter post (postText), not the article headline.

Pre-specified analyses (no others):
  E1 (primary)   Spearman rho: ABS C4 headline_device_count computed on postText (as the "headline") vs truthMean.
  E2 (secondary) The same with the article headline (targetTitle).
  E3 (secondary) ABS C1 prediction (final model trained on the AI-assisted S labels of the pilot corpus), applied to
                 targetTitle + targetParagraphs, vs truthMean.
  Context        Krippendorff's alpha (ordinal, 0-3) of the five human judgments: the human-human ceiling.
95 % CIs: percentile bootstrap over posts (1,000 resamples, seed 20261122).
Posts without article paragraphs are excluded from all analyses, so E1–E3 use the same posts; the count is reported.

Construct caveat: clickbait strength of a social-media post is related to, but not the same as, S_head
(sensationalism of a news headline, codebook draft-0.5). These are criterion ASSOCIATIONS with a different human
construct, in a different population (US publishers, 2015–2017). They are not validation of S, D or ABS, and not
reliability evidence for the project codebook.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from abs_components import formatting_features  # noqa: E402

R = Path.cwd()
EXT = R / "data/external/webis_clickbait17"
ZIP_SHA = "aea6a8d0b3d2999a7eee976dcd8e692c5712ba5a1317df2822c9285225753116"
C1_MODEL = R / "models/phase4_abs_v1/run_20261122b/C1_sensationalism/final_model_all_units.joblib"
SEED, NB = 20261122, 1000
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def boot_rho(x, y, seed=SEED):
    x, y = np.asarray(x, float), np.asarray(y, float)
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(NB):
        i = rng.integers(0, len(x), len(x))
        if np.unique(x[i]).size > 1 and np.unique(y[i]).size > 1:
            v.append(spearmanr(x[i], y[i]).statistic)
    return float(spearmanr(x, y).statistic), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)), len(v)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    zp = EXT / "raw_download_20261124/clickbait17-train-170331.zip"
    if sha(zp) != ZIP_SHA:
        sys.exit("STOP: downloaded archive hash differs")
    D = EXT / "extracted_jsonl_20261124"
    T = {t["id"]: t for t in map(json.loads, open(D / "truth.jsonl", encoding="utf-8"))}
    I = {i["id"]: i for i in map(json.loads, open(D / "instances.jsonl", encoding="utf-8"))}
    if set(T) != set(I):
        sys.exit("STOP: id sets differ")
    rows, skipped = [], 0
    for pid in sorted(T):
        ins, tr = I[pid], T[pid]
        post = " ".join(ins.get("postText") or []).strip()
        title = (ins.get("targetTitle") or "").strip()
        body = "\n".join(p for p in (ins.get("targetParagraphs") or []) if p and p.strip()).strip()
        if not post or not title or not body:
            skipped += 1
            continue
        rows.append({"id": pid, "post": post, "title": title, "body": body, "truthMean": tr["truthMean"],
                     "judgments": [round(v * 3) for v in tr["truthJudgments"]]})
    import joblib
    c1 = joblib.load(C1_MODEL)
    c1_pred = c1.predict([r["title"] + "\n" + r["body"] for r in rows])
    for r, p in zip(rows, c1_pred):
        r["C4_post"] = formatting_features(r["post"], r["body"])["headline_device_count"]
        r["C4_title"] = formatting_features(r["title"], r["body"])["headline_device_count"]
        r["C1_pred"] = int(p)
    y = [r["truthMean"] for r in rows]
    res = {}
    for k, col in (("E1_C4_postText", "C4_post"), ("E2_C4_targetTitle", "C4_title"), ("E3_C1_prediction", "C1_pred")):
        rho, lo, hi, nv = boot_rho([r[col] for r in rows], y)
        res[k] = {"n_posts": len(rows), "spearman_rho": rho, "ci95_lo": lo, "ci95_hi": hi, "valid_boot": nv,
                  "distribution": {str(v): int(sum(1 for r in rows if r[col] == v)) for v in sorted({r[col] for r in rows})}}
    spec = __import__("importlib.util").util.spec_from_file_location("ka", R / "scripts/phase2_v1_runC_krippendorff_alpha.py")
    ka = __import__("importlib.util").util.module_from_spec(spec)
    spec.loader.exec_module(ka)
    units = {r["id"]: r["judgments"] for r in rows}
    res["context_human_alpha_ordinal_5_judgments"] = {"alpha": ka.alpha(units, "ordinal"), "n_posts": len(rows),
                                                       "unanimous_share": float(np.mean([len(set(r["judgments"])) == 1 for r in rows]))}
    out.mkdir(parents=True, exist_ok=False)
    meta = {"script": Path(__file__).name, "script_sha256": sha(__file__), "archive_sha256": ZIP_SHA,
            "truth_sha256": sha(D / "truth.jsonl"), "instances_sha256": sha(D / "instances.jsonl"),
            "c1_model_sha256": sha(C1_MODEL), "posts_total": len(T), "posts_used": len(rows),
            "posts_skipped_missing_post_title_or_body": skipped,
            "preprocessing": "postText list joined with spaces; targetParagraphs joined with newlines; no other changes",
            "seed": SEED, "bootstrap": NB, "status": "EXPLORATORY external criterion association; not validation",
            "results": res}
    (out / "EXTERNAL_CLICKBAIT17_RESULTS.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
