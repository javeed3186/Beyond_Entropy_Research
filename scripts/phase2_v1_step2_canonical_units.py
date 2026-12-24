"""Phase 2 v1 - Step 2: canonical unit table and near-duplicate candidate evidence.

Read-only with respect to all existing project files. Creates new files only,
in phase2_v1/01_units/ (or --out), and refuses to run if any output exists.

What it produces
----------------
canonical_unit_table.csv
    One row per Phase 2 record (all 759, including excluded records) with
    exact-body cluster ID, headline+body input-group ID, group sizes, and one
    CANDIDATE near-duplicate group ID per (measure, threshold). No candidate
    column is a final grouping. No S/F/D scores are included.
near_duplicate_candidate_pairs.csv
    Every pair of distinct exact-body clusters with Jaccard or containment
    >= PAIR_FLOOR, within and across events.
candidate_group_diagnostics.csv
    Every multi-cluster candidate group per (measure, threshold), with chaining
    and suspicion diagnostics.
threshold_consequences.csv / THRESHOLD_CONSEQUENCES_REPORT.md
    What each threshold would do to the number of independent units.
pair_review_sheet_BLIND.xlsx / pair_review_key.csv
    A stratified random sample of pairs for researcher judgement. The sheet
    shows headlines and bodies only: no scores, domains, similarity values or
    bands. The key maps each review item back to its clusters and similarity.
RUN_RECORD.md
    Inputs with SHA-256, definitions, parameters and integrity-check results.

Definitions
-----------
Normalization (identical to scripts/reconcile_phase4_labels.py and
check_article_quality.py): lowercase, collapse all whitespace, strip.
Exact-body cluster:  "C_" + sha256(normalized body)[:16]
Input group:         "I_" + sha256(normalized title + "\n" + normalized body)[:16]
Shingles:            contiguous 5-token sequences of [a-z0-9'] tokens of the
                     normalized body.
Jaccard:             |A & B| / |A | B|
Containment:         |A & B| / min(|A|, |B|)   (catches trimmed copies)
Candidate groups:    single-linkage connected components of exact-body
                     clusters linked at similarity >= threshold.
Chaining:            a candidate group in which at least one member pair is
                     below the threshold (it is held together only through
                     intermediate members).
Common shingle:      a shingle occurring in exact clusters from >= 3 distinct
                     events. Shared text made mostly of common shingles is a
                     boilerplate signal, not evidence of shared authorship.

Usage
-----
    python scripts/phase2_v1_step2_canonical_units.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import random
import re
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
PILOT_TEXT = ROOT / "data" / "processed" / "pilot_text_dataset_review_ready.csv"
PHASE4_XWALK = ROOT / "data" / "processed" / "phase4_reconciliation" / "phase4_reconciliation_record_crosswalk.csv"
DEFAULT_OUT = ROOT / "phase2_v1" / "01_units"

SHINGLE_K = 5
PAIR_FLOOR = 0.30
MEASURES = ("jaccard", "containment")
THRESHOLDS = (0.50, 0.60, 0.70, 0.80, 0.90)
COMMON_EVENT_MIN = 3
BOILERPLATE_SHARE = 0.50
SHORT_TOKENS = 100
LARGE_GROUP_RECORDS = 20
REVIEW_SEED = 20261121
REVIEW_PER_BAND = 8
REVIEW_BANDS = [(0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.0001)]
EXCEL_CELL_LIMIT = 32000

# Integrity expectations established in the read-only audits.
EXPECT = {
    "records": 759,
    "included": 733,
    "clusters_all": 542,
    "clusters_included": 517,
    "input_groups_all": 573,
    "input_groups_included": 548,
    "largest_cluster": 80,
    "largest_cluster_event": "E001",
}

OUTPUT_NAMES = [
    "canonical_unit_table.csv",
    "near_duplicate_candidate_pairs.csv",
    "candidate_group_diagnostics.csv",
    "threshold_consequences.csv",
    "THRESHOLD_CONSEQUENCES_REPORT.md",
    "pair_review_sheet_BLIND.xlsx",
    "pair_review_key.csv",
    "RUN_RECORD.md",
]

SCORE_PATTERN = re.compile(r"(^|_)(S|F|D)$|score|sensational|framing|misalign|rationale",
                           re.IGNORECASE)


def normalize(value) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return re.sub(r"\s+", " ", str(value).lower()).strip()


def h16(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def shingles(norm_text: str) -> frozenset:
    tokens = re.findall(r"[a-z0-9']+", norm_text)
    if len(tokens) < SHINGLE_K:
        return frozenset([" ".join(tokens)]) if tokens else frozenset()
    return frozenset(" ".join(tokens[i:i + SHINGLE_K]) for i in range(len(tokens) - SHINGLE_K + 1))


def col_name(measure: str, threshold: float) -> str:
    return f"cand_{measure[:3]}_{int(round(threshold * 100)):03d}"


class UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            self.parent[rb] = ra


def to_csv_text(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    out = Path(args.out).resolve()

    existing = [n for n in OUTPUT_NAMES if (out / n).exists()]
    if existing:
        print(f"REFUSING: outputs already exist in {out}: {existing}")
        return 1
    for p in (DATASET, PILOT_TEXT):
        if not p.exists():
            print(f"ERROR: missing input {p}")
            return 1

    input_hashes = {p: sha256_file(p) for p in (DATASET, PILOT_TEXT, PHASE4_XWALK) if p.exists()}

    # ------------------------------------------------------------------ load
    src = pd.read_csv(DATASET, low_memory=False, dtype={"record_id": str})
    keep = ["record_id", "event_id", "domain", "url", "title", "full_article_text",
            "final_eligibility_decision", "duplicate_text", "suspicious_title"]
    df = src[keep].copy()
    df["included"] = df["final_eligibility_decision"].ne("excluded")

    pilot = pd.read_csv(PILOT_TEXT, low_memory=False)
    pilot = pilot.drop_duplicates("url")[["url", "date", "text"]]
    df = df.merge(pilot.rename(columns={"text": "_pilot_text"}), on="url", how="left")
    df["text_source_mismatch"] = (df["full_article_text"].map(normalize)
                                  != df["_pilot_text"].map(normalize))

    df["_nbody"] = df["full_article_text"].map(normalize)
    df["_ntitle"] = df["title"].map(normalize)
    df["exact_cluster_id"] = "C_" + df["_nbody"].map(h16)
    df["input_group_id"] = "I_" + (df["_ntitle"] + "\n" + df["_nbody"]).map(h16)
    df["body_char_len"] = df["full_article_text"].fillna("").str.len()
    df["body_token_len"] = df["_nbody"].map(lambda t: len(re.findall(r"[a-z0-9']+", t)))

    inc = df[df["included"]]
    df["exact_cluster_size_all"] = df.groupby("exact_cluster_id")["record_id"].transform("size")
    df["exact_cluster_size_included"] = df["exact_cluster_id"].map(
        inc.groupby("exact_cluster_id").size()).fillna(0).astype(int)
    df["input_group_size_all"] = df.groupby("input_group_id")["record_id"].transform("size")
    df["input_group_size_included"] = df["input_group_id"].map(
        inc.groupby("input_group_id").size()).fillna(0).astype(int)
    df["is_exact_body_duplicate"] = df["exact_cluster_size_all"] > 1
    df["headlines_differ_within_cluster"] = df["exact_cluster_id"].map(
        df.groupby("exact_cluster_id")["input_group_id"].nunique() > 1)

    # ------------------------------------------------- integrity checks (IDs)
    checks = []

    def check(name, observed, expected):
        checks.append((name, observed, expected, observed == expected))

    biggest = df.groupby("exact_cluster_id").agg(n=("record_id", "size"), ev=("event_id", "first")) \
        .sort_values("n", ascending=False).iloc[0]
    check("records", len(df), EXPECT["records"])
    check("unique record_id", df["record_id"].nunique(), EXPECT["records"])
    check("included records", int(df["included"].sum()), EXPECT["included"])
    check("exact clusters (all)", df["exact_cluster_id"].nunique(), EXPECT["clusters_all"])
    check("exact clusters (included)", inc_c := df.loc[df["included"], "exact_cluster_id"].nunique(),
          EXPECT["clusters_included"])
    check("input groups (all)", df["input_group_id"].nunique(), EXPECT["input_groups_all"])
    check("input groups (included)", df.loc[df["included"], "input_group_id"].nunique(),
          EXPECT["input_groups_included"])
    check("largest exact cluster size", int(biggest["n"]), EXPECT["largest_cluster"])
    check("largest exact cluster event", biggest["ev"], EXPECT["largest_cluster_event"])
    check("exact clusters spanning >1 event",
          int((df.groupby("exact_cluster_id")["event_id"].nunique() > 1).sum()), 0)

    xwalk_note = "Phase 4 crosswalk not found; ID cross-check skipped."
    if PHASE4_XWALK.exists():
        xw = pd.read_csv(PHASE4_XWALK, dtype={"record_id": str})
        m = xw.merge(df[["record_id", "exact_cluster_id", "input_group_id", "text_source_mismatch"]],
                     on="record_id", how="inner", suffixes=("_p4", ""))
        m = m[~m["text_source_mismatch"]]
        c_ok = int((m["content_cluster_id"] == m["exact_cluster_id"]).sum())
        i_ok = int((m["input_group_id_p4"] == m["input_group_id"]).sum())
        check("Phase 4 crosswalk: cluster IDs match", c_ok, len(m))
        check("Phase 4 crosswalk: input-group IDs match", i_ok, len(m))
        xwalk_note = (f"Compared {len(m)} records present in the Phase 4 crosswalk "
                      f"(text-mismatch records excluded): cluster IDs {c_ok}/{len(m)}, "
                      f"input-group IDs {i_ok}/{len(m)} identical.")

    if not all(c[3] for c in checks):
        print("INTEGRITY CHECK FAILED; no outputs written.")
        for c in checks:
            print(f"  {'OK ' if c[3] else 'BAD'} {c[0]}: observed {c[1]}, expected {c[2]}")
        return 1

    # --------------------------------------------- cluster-level representation
    clusters = (df.sort_values("record_id", key=lambda s: s.astype(int))
                  .groupby("exact_cluster_id", sort=True)
                  .agg(event_id=("event_id", "first"),
                       records_all=("record_id", "size"),
                       records_included=("included", "sum"),
                       nbody=("_nbody", "first"),
                       title=("title", "first"),
                       body=("full_article_text", "first"),
                       tokens=("body_token_len", "first")))
    cids = list(clusters.index)
    sh = {c: shingles(clusters.at[c, "nbody"]) for c in cids}

    # Common shingles: present in clusters from >= COMMON_EVENT_MIN events.
    shingle_events = defaultdict(set)
    for c in cids:
        ev = clusters.at[c, "event_id"]
        for s in sh[c]:
            shingle_events[s].add(ev)
    common = {s for s, evs in shingle_events.items() if len(evs) >= COMMON_EVENT_MIN}

    # Candidate pairs via inverted index (only pairs sharing >= 1 shingle).
    index = defaultdict(list)
    for c in cids:
        for s in sh[c]:
            index[s].append(c)
    shared_counts = defaultdict(int)
    for s, members in index.items():
        if len(members) > 1:
            for a, b in combinations(sorted(members), 2):
                shared_counts[(a, b)] += 1

    pair_rows = []
    for (a, b), _ in sorted(shared_counts.items()):
        A, B = sh[a], sh[b]
        inter = A & B
        n_inter = len(inter)
        jac = n_inter / len(A | B)
        con = n_inter / min(len(A), len(B))
        if max(jac, con) < PAIR_FLOOR:
            continue
        n_common = len(inter & common)
        ta, tb = int(clusters.at[a, "tokens"]), int(clusters.at[b, "tokens"])
        pair_rows.append({
            "cluster_a": a, "cluster_b": b,
            "event_a": clusters.at[a, "event_id"], "event_b": clusters.at[b, "event_id"],
            "same_event": clusters.at[a, "event_id"] == clusters.at[b, "event_id"],
            "records_a": int(clusters.at[a, "records_all"]),
            "records_b": int(clusters.at[b, "records_all"]),
            "tokens_a": ta, "tokens_b": tb,
            "shingles_a": len(A), "shingles_b": len(B), "shared_shingles": n_inter,
            "jaccard": round(jac, 6), "containment": round(con, 6),
            "shared_common_shingle_share": round(n_common / n_inter, 6) if n_inter else 0.0,
            "boilerplate_flag": (n_common / n_inter) >= BOILERPLATE_SHARE if n_inter else False,
            "short_body_flag": min(ta, tb) < SHORT_TOKENS,
        })
    pairs = pd.DataFrame(pair_rows)
    sim = {(r.cluster_a, r.cluster_b): {"jaccard": r.jaccard, "containment": r.containment}
           for r in pairs.itertuples()}

    def pair_sim(a, b, measure):
        key = (a, b) if a < b else (b, a)
        return sim.get(key, {}).get(measure, 0.0)  # below PAIR_FLOOR => treated as < any threshold

    # ------------------------------------------------ candidate groups
    cluster_records = df.groupby("exact_cluster_id")["record_id"].size()
    cluster_records_inc = df[df["included"]].groupby("exact_cluster_id")["record_id"].size()
    diag_rows, conseq_rows = [], []
    cluster_to_group = {}

    for measure in MEASURES:
        for th in THRESHOLDS:
            name = col_name(measure, th)
            uf = UnionFind(cids)
            links = pairs[pairs[measure] >= th]
            for r in links.itertuples():
                uf.union(r.cluster_a, r.cluster_b)
            comps = defaultdict(list)
            for c in cids:
                comps[uf.find(c)].append(c)
            mapping = {}
            for members in comps.values():
                members = sorted(members)
                gid = "N_" + h16("|".join(members))[:12] if len(members) > 1 else "N_" + members[0][2:14]
                for c in members:
                    mapping[c] = gid
                if len(members) == 1:
                    continue
                member_pairs = list(combinations(members, 2))
                below = [p for p in member_pairs if pair_sim(*p, measure) < th]
                min_internal = min(pair_sim(*p, measure) for p in member_pairs)
                events = sorted({clusters.at[c, "event_id"] for c in members})
                n_rec = int(sum(cluster_records[c] for c in members))
                n_links = len(links[links["cluster_a"].isin(members)])
                bp_links = int(links[links["cluster_a"].isin(members)]["boilerplate_flag"].sum())
                chained = len(below) > 0
                diag_rows.append({
                    "candidate_column": name, "measure": measure, "threshold": th,
                    "candidate_group_id": gid,
                    "n_exact_clusters": len(members), "n_records_all": n_rec,
                    "n_records_included": int(sum(cluster_records_inc.get(c, 0) for c in members)),
                    "events": ";".join(events), "cross_event": len(events) > 1,
                    "member_pairs": len(member_pairs),
                    "member_pairs_below_threshold": len(below),
                    "pair_coverage": round(1 - len(below) / len(member_pairs), 6),
                    "min_internal_similarity": round(min_internal, 6),
                    "chained": chained,
                    "links": n_links, "boilerplate_links": bp_links,
                    "large_group": n_rec >= LARGE_GROUP_RECORDS,
                    "suspicious": chained or len(events) > 1 or bp_links > 0,
                    "member_clusters": ";".join(members),
                })
            cluster_to_group[name] = mapping

            # consequences
            grp = df["exact_cluster_id"].map(mapping)
            row = {"candidate_column": name, "measure": measure, "threshold": th,
                   "linked_pairs": len(links),
                   "cross_event_links": int((~links["same_event"]).sum()),
                   "boilerplate_flagged_links": int(links["boilerplate_flag"].sum()),
                   "short_body_links": int(links["short_body_flag"].sum()),
                   "units_all": grp.nunique(),
                   "units_included": grp[df["included"]].nunique()}
            gsize = df[df["included"]].groupby(grp[df["included"]]).size()
            row["largest_group_records_included"] = int(gsize.max())
            d = [x for x in diag_rows if x["candidate_column"] == name]
            row["multi_cluster_groups"] = len(d)
            row["chained_groups"] = sum(x["chained"] for x in d)
            row["cross_event_groups"] = sum(x["cross_event"] for x in d)
            for ev, sub in df[df["included"]].groupby("event_id"):
                row[f"units_included_{ev}"] = grp[sub.index].nunique()
            conseq_rows.append(row)

    # exact-only baseline row first
    base = {"candidate_column": "exact_body_only", "measure": "exact", "threshold": 1.0,
            "linked_pairs": 0, "cross_event_links": 0, "boilerplate_flagged_links": 0,
            "short_body_links": 0, "units_all": df["exact_cluster_id"].nunique(),
            "units_included": inc_c,
            "largest_group_records_included": int(df[df["included"]].groupby("exact_cluster_id").size().max()),
            "multi_cluster_groups": 0, "chained_groups": 0, "cross_event_groups": 0}
    for ev, sub in df[df["included"]].groupby("event_id"):
        base[f"units_included_{ev}"] = sub["exact_cluster_id"].nunique()
    conseq = pd.DataFrame([base] + conseq_rows)
    diag = pd.DataFrame(diag_rows)

    # ------------------------------------------------ unit table
    for name, mapping in cluster_to_group.items():
        df[name] = df["exact_cluster_id"].map(mapping)
    unit_cols = ["record_id", "event_id", "domain", "date", "url", "title",
                 "final_eligibility_decision", "included",
                 "body_char_len", "body_token_len",
                 "exact_cluster_id", "exact_cluster_size_all", "exact_cluster_size_included",
                 "input_group_id", "input_group_size_all", "input_group_size_included",
                 "is_exact_body_duplicate", "headlines_differ_within_cluster",
                 "duplicate_text", "suspicious_title", "text_source_mismatch"] + \
                list(cluster_to_group)
    units = df[unit_cols].rename(columns={"duplicate_text": "source_duplicate_text_flag",
                                          "suspicious_title": "source_suspicious_title_flag"})
    units = units.sort_values("record_id", key=lambda s: s.astype(int)).reset_index(drop=True)

    # ------------------------------------------------ blind review sample
    rng = random.Random(REVIEW_SEED)
    review = []
    used = set()
    pair_list = pairs.sort_values(["cluster_a", "cluster_b"]).to_dict("records")
    strata = [(f"containment_{lo:.1f}_{min(hi, 1.0):.1f}",
               [p for p in pair_list if lo <= p["containment"] < hi]) for lo, hi in REVIEW_BANDS]
    strata.append(("cross_event_any", [p for p in pair_list if not p["same_event"]]))
    for stratum, pool in strata:
        pool = [p for p in pool if (p["cluster_a"], p["cluster_b"]) not in used]
        take = pool if len(pool) <= REVIEW_PER_BAND else rng.sample(pool, REVIEW_PER_BAND)
        for p in take:
            used.add((p["cluster_a"], p["cluster_b"]))
            review.append({**p, "stratum": stratum, "stratum_pool_size": len(pool)})
    rng.shuffle(review)  # hide stratum order from the reviewer
    for i, r in enumerate(review, 1):
        r["review_item_id"] = f"R{i:03d}"
        if rng.random() < 0.5:  # randomize left/right placement
            r["side_1"], r["side_2"] = r["cluster_a"], r["cluster_b"]
        else:
            r["side_1"], r["side_2"] = r["cluster_b"], r["cluster_a"]

    def clip(text):
        t = "" if pd.isna(text) else str(text)
        return t if len(t) <= EXCEL_CELL_LIMIT else t[:EXCEL_CELL_LIMIT] + " [TRUNCATED FOR EXCEL]"

    sheet = pd.DataFrame([{
        "review_item_id": r["review_item_id"],
        "headline_1": clusters.at[r["side_1"], "title"],
        "body_1": clip(clusters.at[r["side_1"], "body"]),
        "headline_2": clusters.at[r["side_2"], "title"],
        "body_2": clip(clusters.at[r["side_2"], "body"]),
        "judgement": "",
        "notes": "",
    } for r in review])
    key = pd.DataFrame([{k: r[k] for k in (
        "review_item_id", "stratum", "stratum_pool_size", "side_1", "side_2",
        "event_a", "event_b", "same_event", "jaccard", "containment",
        "shared_common_shingle_share", "boilerplate_flag", "short_body_flag")} for r in review])

    # Leakage guard: nothing score-like may appear in review materials or the unit table.
    for label, frame in (("pair review sheet", sheet), ("pair review key", key), ("unit table", units)):
        leaked = [c for c in frame.columns if SCORE_PATTERN.search(c)]
        if leaked:
            print(f"ERROR: score-like columns in {label}: {leaked}")
            return 1

    # ------------------------------------------------ write
    out.mkdir(parents=True, exist_ok=True)

    def write_text(name, text):
        with (out / name).open("x", encoding="utf-8", newline="") as fh:
            fh.write(text)

    write_text("canonical_unit_table.csv", to_csv_text(units))
    write_text("near_duplicate_candidate_pairs.csv", to_csv_text(pairs))
    write_text("candidate_group_diagnostics.csv", to_csv_text(diag))
    write_text("threshold_consequences.csv", to_csv_text(conseq))
    write_text("pair_review_key.csv", to_csv_text(key))

    instructions = pd.DataFrame({"Field": [
        "Purpose", "What to judge", "SAME_TEXT_EDITED", "SAME_EVENT_INDEPENDENT",
        "DIFFERENT", "UNCLEAR", "Rules"], "Guidance": [
        "Decide, for each pair, whether the two bodies are copies of the same underlying text.",
        "Read both headlines and bodies. Ignore page clutter (subscribe prompts, station branding, related links).",
        "Same underlying written text, possibly trimmed, re-headlined, lightly edited, or with different clutter.",
        "Same event or topic, written independently, even if they share quotes or official statements.",
        "Different stories.",
        "Cannot tell from the supplied text; explain in notes.",
        "Judge text only. Similarity values, outlets and article scores are deliberately hidden. "
        "Do not look them up before finishing all items."]})
    with pd.ExcelWriter(out / "pair_review_sheet_BLIND.xlsx", engine="openpyxl", mode="w") as xw:
        instructions.to_excel(xw, sheet_name="Instructions", index=False)
        sheet.to_excel(xw, sheet_name="Pairs", index=False)
        ws = xw.sheets["Pairs"]
        for col, width in zip("ABCDEFG", (12, 40, 80, 40, 80, 24, 40)):
            ws.column_dimensions[col].width = width
        from openpyxl.worksheet.datavalidation import DataValidation
        from openpyxl.styles import Alignment
        dv = DataValidation(type="list", allow_blank=True,
                            formula1='"SAME_TEXT_EDITED,SAME_EVENT_INDEPENDENT,DIFFERENT,UNCLEAR"')
        ws.add_data_validation(dv)
        dv.add(f"F2:F{len(sheet) + 1}")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        xw.sheets["Instructions"].column_dimensions["A"].width = 26
        xw.sheets["Instructions"].column_dimensions["B"].width = 110

    # ------------------------------------------------ report
    ev_cols = [c for c in conseq.columns if c.startswith("units_included_E")]
    show = conseq[["candidate_column", "linked_pairs", "units_included",
                   "largest_group_records_included", "multi_cluster_groups",
                   "chained_groups", "cross_event_groups", "boilerplate_flagged_links"]]
    per_event = conseq[["candidate_column"] + ev_cols].rename(
        columns={c: c.replace("units_included_", "") for c in ev_cols})
    susp = diag[diag["suspicious"] | diag["large_group"]] if len(diag) else diag
    susp_show = susp[["candidate_column", "candidate_group_id", "n_exact_clusters",
                      "n_records_included", "events", "chained", "pair_coverage",
                      "min_internal_similarity", "boilerplate_links"]] \
        .sort_values(["candidate_column", "n_records_included"], ascending=[True, False]) \
        if len(susp) else susp

    def md(frame):
        return frame.to_markdown(index=False) if len(frame) else "_None._"

    band_counts = key.groupby("stratum").size().rename("sampled").to_frame().join(
        key.groupby("stratum")["stratum_pool_size"].first().rename("pool")).reset_index()

    report = f"""# Near-Duplicate Threshold Consequences (Phase 2 v1, Step 2)

**Status: EVIDENCE ONLY. No near-duplicate threshold has been chosen.
No record has been merged, removed or relabelled.** Every `cand_*` column in
`canonical_unit_table.csv` is a candidate, not a decision.

Unit counts below are *independent text units* under each candidate rule,
counted over the {int(df['included'].sum())} included records. The exact-body
row is the baseline already used in the audits.

## Overall consequences

{md(show)}

## Independent units per event (included records)

{md(per_event)}

## Suspicious or large candidate groups

A group is listed if it is chained (some member pair is below the threshold),
spans more than one event, contains a boilerplate-flagged link, or has at least
{LARGE_GROUP_RECORDS} records.

{md(susp_show)}

## Pair-review sample

`pair_review_sheet_BLIND.xlsx` holds {len(sheet)} pairs: up to
{REVIEW_PER_BAND} per containment band plus up to {REVIEW_PER_BAND} cross-event
pairs, drawn with seed {REVIEW_SEED}, shuffled, and with left/right placement
randomized. Only headlines and bodies are shown.

{md(band_counts)}

## How these numbers should be used

1. First complete the blind pair review (judgement column only).
2. Then compare judgements with the key: the threshold should sit where
   `SAME_EVENT_INDEPENDENT` and `DIFFERENT` judgements stop appearing above it.
3. Check the chosen threshold against the chaining and cross-event diagnostics.
4. Record the decision, with its reason, before any sampling for annotation.
"""
    write_text("THRESHOLD_CONSEQUENCES_REPORT.md", report)

    check_lines = "\n".join(f"| {c[0]} | {c[1]} | {c[2]} | {'PASS' if c[3] else 'FAIL'} |" for c in checks)
    hash_lines = "\n".join(f"| `{p.relative_to(ROOT).as_posix()}` | `{h}` |" for p, h in input_hashes.items())
    mismatch_ids = ", ".join(df.loc[df["text_source_mismatch"], "record_id"].tolist()) or "none"
    run_record = f"""# Run Record — Phase 2 v1 Step 2

Generator: `scripts/phase2_v1_step2_canonical_units.py`

## Inputs (read-only)

| File | SHA-256 |
|---|---|
{hash_lines}

Canonical text: `full_article_text` from the Phase 2 final dataset.
`date` is taken from the pilot text dataset by URL (metadata only).
Records whose normalized text differs between the two sources: {mismatch_ids}.

## Parameters

| Parameter | Value |
|---|---|
| Normalization | lowercase, collapse whitespace, strip |
| Shingle size | {SHINGLE_K} tokens |
| Pair floor (stored pairs) | max(Jaccard, containment) >= {PAIR_FLOOR} |
| Measures | {", ".join(MEASURES)} |
| Candidate thresholds | {", ".join(f"{t:.2f}" for t in THRESHOLDS)} |
| Grouping | single-linkage connected components of exact clusters |
| Common shingle | in exact clusters from >= {COMMON_EVENT_MIN} events |
| Boilerplate flag | common-shingle share of shared shingles >= {BOILERPLATE_SHARE} |
| Short-body flag | either body < {SHORT_TOKENS} tokens |
| Review seed / per band | {REVIEW_SEED} / {REVIEW_PER_BAND} |

These parameters are working choices for generating evidence. The flags are
heuristics for review, not decision rules.

## Integrity checks

| Check | Observed | Expected | Result |
|---|---|---|---|
{check_lines}

{xwalk_note}

## Scope guarantees

- All {len(df)} records are present, including the {int((~df['included']).sum())} excluded records.
- The source dataset is not modified; no record is merged or removed.
- No S/F/D score, rationale or score-derived column appears in any output
  (checked automatically).
- No final near-duplicate grouping exists. Candidate columns are prefixed `cand_`.
"""
    write_text("RUN_RECORD.md", run_record)

    print("Integrity checks:")
    for c in checks:
        print(f"  PASS {c[0]}: {c[1]}")
    print(xwalk_note)
    print(f"Stored candidate pairs: {len(pairs)}  Review items: {len(sheet)}")
    print(f"Outputs written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
