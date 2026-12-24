"""Near-duplicate candidate run + stratified pair-review sheet (Command 9, 2026-11-25). No thresholds are set.

Workflow (existing Phase 1A module, unchanged): `v2_dedup.find_near_duplicates` = character 5-gram shingles,
MinHash (128 permutations, seed 1) and banded LSH (32 bands x 4 rows), exact Jaccard reported per candidate pair.

Threshold handling: the module requires tau_low/tau_high. This run passes the NO-THRESHOLD sentinels tau_low=0.0 and
tau_high=1.0 and min_chars=0, so every LSH candidate pair is kept with its similarity and no pair is proposed for a
merge (pair classes are only REVIEW_UNCERTAIN or REVIEW_CROSS_EVENT). These values are NOT thresholds and must not be
cited as such. Exact duplicates are handled separately (one item per exact content cluster), so no candidate pair
here is an exact copy.

Population: articles whose CURRENT QC state is RELEVANCE_PENDING (after checkpoint B33), latest text snapshot.

Sample for human review: Jaccard bands of width 0.1; up to PER_BAND pairs per band from 0.2 to 1.0, filled from the
lower bands if fewer exist, up to TARGET; seeded random within bands; the sheet order is shuffled and the similarity
is NOT shown in the sheet (it is kept in a separate key file) so the score cannot dictate the label.

Outputs (git-ignored, contain publisher text):  data/processed/v2_phase1_dedup_review_20261125/
Usage (.venv-v2):  python -I -B neardup_review_sheet_20261125.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts" / "v2_data"))
import v2_dedup  # noqa: E402
from v2_ids import content_cluster_id  # noqa: E402

TABLES = REPO / "data" / "processed" / "v2_phase1_collection_20261124" / "tables"
SNAPS = TABLES.parent / "text_snapshots.jsonl"
OUT = REPO / "data" / "processed" / "v2_phase1_dedup_review_20261125"
TARGET, PER_BAND = 80, 10
LABELS = ["1_EXACT_DUPLICATE", "2_SAME_SYNDICATED_OR_SUBSTANTIALLY_SAME_STORY", "3_RELATED_BUT_DISTINCT_ARTICLE",
          "4_UNCERTAIN"]


def _csv(path: Path, fields, rows, mode="x"):
    with path.open(mode, newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cur = {}
    with (TABLES / "qc_states.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cur[r["article_id"]] = r["state"]
    events = {}
    with (TABLES / "articles.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            events[r["article_id"]] = json.loads(r["event_ids"])
    snap = {}
    with SNAPS.open(encoding="utf-8") as fh:
        for line in fh:
            s = json.loads(line)
            snap[s["article_id"]] = s
    pool = sorted(a for a, st in cur.items() if st == "RELEVANCE_PENDING" and snap.get(a, {}).get("body", "").strip())
    clusters = defaultdict(list)
    for a in pool:
        clusters[content_cluster_id(snap[a]["body"])].append(a)
    items = [{"item_id": c, "event_ids": sorted({e for a in m for e in events[a]}), "body": snap[sorted(m)[0]]["body"]}
             for c, m in sorted(clusters.items())]
    t0 = time.time()
    pairs = v2_dedup.find_near_duplicates(items, tau_low=0.0, tau_high=1.0, min_chars=0)
    secs = round(time.time() - t0, 1)
    by_item = {it["item_id"]: it for it in items}
    rep = {c: sorted(m)[0] for c, m in clusters.items()}
    rows = []
    for p in pairs:
        a, b = p["item_a"], p["item_b"]
        sa, sb = v2_dedup.shingles(by_item[a]["body"]), v2_dedup.shingles(by_item[b]["body"])
        cont = len(sa & sb) / min(len(sa), len(sb)) if sa and sb else 0.0
        rows.append({**p, "containment": round(cont, 6), "events_a": "|".join(by_item[a]["event_ids"]),
                     "events_b": "|".join(by_item[b]["event_ids"]),
                     "same_event": bool(set(by_item[a]["event_ids"]) & set(by_item[b]["event_ids"])),
                     "article_a": rep[a], "article_b": rep[b],
                     "members_a": len(clusters[a]), "members_b": len(clusters[b]),
                     "band": min(int(p["similarity"] * 10), 9)})
    fields = ["pair_id", "item_a", "item_b", "article_a", "article_b", "members_a", "members_b", "events_a",
              "events_b", "same_event", "similarity", "minhash_estimate", "containment", "band", "pair_class",
              "above_threshold", "method", "params"]  # above_threshold is always False here (tau_high sentinel 1.0)
    cand_path = OUT / "NEAR_DUP_CANDIDATES_ALL.csv"
    _csv(cand_path, fields, rows)
    cand_sha = hashlib.sha256(cand_path.read_bytes()).hexdigest()

    seed = int(cand_sha[:16], 16)  # derived from the candidate file, not chosen
    rng = random.Random(seed)
    by_band = defaultdict(list)
    for r in rows:
        by_band[r["band"]].append(r)
    chosen = []
    for band in range(9, 1, -1):  # bands 0.9..0.2
        pool_b = sorted(by_band[band], key=lambda r: r["pair_id"])
        chosen += rng.sample(pool_b, min(PER_BAND, len(pool_b)))
    for band in (1, 0):  # fill from lower bands only if needed
        need = TARGET - len(chosen)
        if need <= 0:
            break
        pool_b = sorted(by_band[band], key=lambda r: r["pair_id"])
        chosen += rng.sample(pool_b, min(need, len(pool_b)))
    rng.shuffle(chosen)
    sheet, key = [], []
    for i, r in enumerate(chosen, start=1):
        rid = f"PR-{i:03d}"
        sa, sb = snap[r["article_a"]], snap[r["article_b"]]
        sheet.append({"review_id": rid, "event_a": r["events_a"], "event_b": r["events_b"],
                      "headline_a": sa.get("headline", ""), "headline_b": sb.get("headline", ""),
                      "words_a": sa.get("n_words", ""), "words_b": sb.get("n_words", ""),
                      "text_a": sa["body"][:30000], "text_b": sb["body"][:30000],
                      "label": "", "notes": "", "reviewer": "", "reviewed_utc": ""})
        key.append({"review_id": rid, "pair_id": r["pair_id"], "article_a": r["article_a"],
                    "article_b": r["article_b"], "members_a": r["members_a"], "members_b": r["members_b"],
                    "similarity": r["similarity"], "containment": r["containment"], "band": r["band"],
                    "same_event": r["same_event"]})
    _csv(OUT / "PAIR_REVIEW_SHEET.csv", list(sheet[0]) if sheet else ["review_id"], sheet)
    _csv(OUT / "PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv", list(key[0]) if key else ["review_id"], key)
    summary = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "population": "current QC state RELEVANCE_PENDING after checkpoint B33",
        "articles": len(pool), "exact_content_clusters": len(clusters),
        "multi_member_exact_clusters": sum(1 for m in clusters.values() if len(m) > 1),
        "articles_in_multi_member_exact_clusters": sum(len(m) for m in clusters.values() if len(m) > 1),
        "cross_event_exact_clusters_in_pool": sum(
            1 for m in clusters.values() if len(m) > 1 and len({e for a in m for e in events[a]}) > 1),
        "lsh_candidate_pairs": len(rows),
        "candidate_pairs_by_band": {f"{b / 10:.1f}-{(b + 1) / 10:.1f}": len(by_band[b]) for b in range(10)},
        "candidate_pairs_same_event": sum(1 for r in rows if r["same_event"]),
        "candidate_pairs_cross_event": sum(1 for r in rows if not r["same_event"]),
        "review_sample": len(sheet),
        "review_sample_by_band": dict(sorted(Counter(f"{k['band'] / 10:.1f}" for k in key).items())),
        "review_sample_cross_event": sum(1 for k in key if not k["same_event"]),
        "selection": f"up to {PER_BAND}/band for bands 0.2-1.0, fill from 0.1/0.0 bands to {TARGET}; seeded",
        "seed_derivation": "int(sha256(NEAR_DUP_CANDIDATES_ALL.csv)[:16], 16)", "seed": seed,
        "candidate_file_sha256": cand_sha, "runtime_seconds": secs,
        "module": v2_dedup.MINHASH_VERSION, "params_note": "tau_low=0.0/tau_high=1.0/min_chars=0 are no-threshold "
        "sentinels for candidate generation only; NO threshold has been set",
        "labels": LABELS,
    }
    for f in ("PAIR_REVIEW_SHEET.csv", "PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv"):
        summary[f + "_sha256"] = hashlib.sha256((OUT / f).read_bytes()).hexdigest()
    with (OUT / "NEAR_DUP_RUN_SUMMARY.json").open("x", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
