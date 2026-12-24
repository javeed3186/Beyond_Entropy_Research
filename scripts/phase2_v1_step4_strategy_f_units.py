"""Phase 2 v1 - Step 4: reproducible provisional canonical units (Strategy F).

PROVISIONAL — NOT YET APPROVED FOR ANALYSIS.

Implements the provisional methodology approved after the Step 3 read-only audit
(phase2_v1/01_units/CANONICAL_UNIT_READ_ONLY_AUDIT.md):

  1. All 759 source records are preserved and accounted for.
  2. Exact-body duplicates (identical normalized body) always form one base cluster.
  3. Boilerplate lines are detected from the corpus and removed for similarity
     measurement only; original text is never altered.
  4. Content containment >= CONTAINMENT_THRESHOLD is the provisional duplicate criterion.
  5. Comparisons that can lead to a merge are within the same event only.
  6. Connected components are NOT used.
  7. Units are formed by complete linkage: every member pair must satisfy the
     qualifying rule.
  8. Short, live-blog, paywall/teaser, boilerplate-heavy and corrupted texts are
     flagged and never merged automatically; their candidate relationships go to
     the manual-review queue.
  9. The short-text threshold is a configurable, provisional value.
 10. Strongly asymmetric pairs (one text much shorter than the other) are treated as
     possible quotation/embedding and routed to manual review rather than merged.
     This operationalization of rule 10 is an implementation choice that needs
     researcher confirmation.
 11. Shared facts or quotes alone cannot produce a merge: a merge requires that at
     least CONTAINMENT_THRESHOLD of the shorter text's 5-token sequences, after
     boilerplate removal, also occur in the other text, plus the length-ratio rule.
 12. Cross-event merges are prohibited (cross-event pairs are recorded as evidence only).
 13. No Phase 3 or Phase 4 outcome and no S/F/D score is read by this script.

The script reads the Phase 2 source dataset and the Step 2 unit table (for an ID
cross-check). It writes only to a NEW output directory and refuses to run if that
directory already exists. Outputs contain no timestamps, so repeated runs are
byte-identical.

Usage:
    python scripts/phase2_v1_step4_strategy_f_units.py [--out DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

# --------------------------------------------------------------------- configuration
CONFIG = {
    "status": "PROVISIONAL — NOT YET APPROVED FOR ANALYSIS",
    "shingle_tokens": 5,
    "containment_threshold": 0.50,          # provisional duplicate criterion (content containment)
    "borderline_low": 0.40,                 # same-event pairs in [borderline_low, threshold) -> manual review
    "evidence_floor": 0.30,                 # pairs at or above this (raw or content) are recorded as evidence
    "min_length_ratio": 0.50,               # smaller/larger content shingles; below -> possible embedding -> manual review
    "boilerplate_min_line_chars": 30,
    "boilerplate_min_events": 2,            # line in clusters from >= 2 events -> boilerplate
    "boilerplate_min_same_domain_clusters": 3,  # or in >= 3 clusters of one domain -> boilerplate
    "short_content_tokens": 150,            # PROVISIONAL, configurable; not a validated boundary
    "boilerplate_heavy_share": 0.50,        # >= 50% of tokens are boilerplate lines -> contamination flag
    "corruption_replacement_char_share": 0.02,
    "live_blog_title_pattern": (r"\blive\s*(updates?|blog|coverage)\b|\[\s*live\s*\]|\blive\s*:|"
                                r"updating\s+live|\blive\s*$|\bhighlights\b|as it happened|minute-by-minute"),
    "paywall_line_pattern": (r"to continue reading|ad-free access|already a subscriber|"
                             r"subscribe to (continue|read)|sign in to (continue|read)|subscribe now to read"),
    "linkage_method": "complete",
}
STATUS = CONFIG["status"]

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
STEP2_TABLE = ROOT / "phase2_v1" / "01_units" / "canonical_unit_table.csv"
DEFAULT_OUT = ROOT / "phase2_v1" / "01_units" / "strategy_f_reproducible_run_01"
EXPECTED_RECORDS = 759
TOKEN_RE = re.compile(r"[a-z0-9']+")


# --------------------------------------------------------------------- helpers
def normalize(value) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return re.sub(r"\s+", " ", str(value).lower()).strip()


def h(text: str, n: int = 16) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:n]


def sha256_file(path: Path) -> str:
    d = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            d.update(chunk)
    return d.hexdigest()


def tokens(norm_text: str) -> list[str]:
    return TOKEN_RE.findall(norm_text)


def shingles(norm_text: str) -> frozenset:
    k = CONFIG["shingle_tokens"]
    t = tokens(norm_text)
    if len(t) < k:
        return frozenset([" ".join(t)]) if t else frozenset()
    return frozenset(" ".join(t[i:i + k]) for i in range(len(t) - k + 1))


def containment(a: frozenset, b: frozenset) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def jaccard(a: frozenset, b: frozenset) -> float:
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def raw_lines(text) -> list[str]:
    return [] if pd.isna(text) else str(text).splitlines()


def to_csv(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue()


# --------------------------------------------------------------------- main
def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    out = Path(parser.parse_args().out).resolve()
    if out.exists():
        print(f"REFUSING: output directory already exists: {out}")
        return 1
    if not SOURCE.exists():
        print(f"ERROR: source dataset missing: {SOURCE}")
        return 1

    input_hashes = {SOURCE: sha256_file(SOURCE)}
    if STEP2_TABLE.exists():
        input_hashes[STEP2_TABLE] = sha256_file(STEP2_TABLE)
    script_hash = sha256_file(Path(__file__).resolve())

    # ---------------- load (only identity, metadata and text columns) ----------------
    src = pd.read_csv(SOURCE, low_memory=False, dtype={"record_id": str})
    df = src[["record_id", "event_id", "domain", "url", "title", "full_article_text",
              "final_eligibility_decision"]].copy()
    df["included_in_v0"] = df["final_eligibility_decision"].ne("excluded")
    df["_nbody"] = df["full_article_text"].map(normalize)
    df["exact_cluster_id"] = "C_" + df["_nbody"].map(h)
    df["_order"] = df["record_id"].astype(int)
    df = df.sort_values("_order").reset_index(drop=True)

    # ---------------- exact-body clusters ----------------
    cl = (df.groupby("exact_cluster_id", sort=True)
            .agg(event_id=("event_id", "first"), n_events=("event_id", "nunique"),
                 domain=("domain", "first"), rep_record_id=("record_id", "first"),
                 rep_title=("title", "first"), raw=("full_article_text", "first"),
                 norm=("_nbody", "first"), n_records=("record_id", "size"),
                 n_records_included=("included_in_v0", "sum")))
    cids = list(cl.index)

    # ---------------- boilerplate detection ----------------
    min_chars = CONFIG["boilerplate_min_line_chars"]
    line_events, line_dom = defaultdict(set), defaultdict(lambda: defaultdict(set))
    line_example = {}
    for cid in cids:
        r = cl.loc[cid]
        for line in raw_lines(r.raw):
            nl = normalize(line)
            if len(nl) < min_chars:
                continue
            line_events[nl].add(r.event_id)
            line_dom[nl][r.domain].add(cid)
            line_example.setdefault(nl, line.strip())
    boiler = {}
    for nl, evs in line_events.items():
        max_dom = max(len(s) for s in line_dom[nl].values())
        by_event = len(evs) >= CONFIG["boilerplate_min_events"]
        by_domain = max_dom >= CONFIG["boilerplate_min_same_domain_clusters"]
        if by_event or by_domain:
            boiler[nl] = {"criterion": "both" if (by_event and by_domain) else
                          ("cross_event" if by_event else "same_domain"),
                          "n_events": len(evs), "max_same_domain_clusters": max_dom,
                          "n_clusters": sum(len(s) for s in line_dom[nl].values())}
    paywall_re = re.compile(CONFIG["paywall_line_pattern"], re.IGNORECASE)

    content_norm, removed_count, removed_paywall = {}, {}, {}
    for cid in cids:
        kept, n_removed, pw = [], 0, False
        for line in raw_lines(cl.at[cid, "raw"]):
            nl = normalize(line)
            if nl in boiler:
                n_removed += 1
                pw = pw or bool(paywall_re.search(line))
            else:
                kept.append(line)
        content_norm[cid] = normalize("\n".join(kept))
        removed_count[cid] = n_removed
        removed_paywall[cid] = pw

    SH = {c: shingles(cl.at[c, "norm"]) for c in cids}
    SC = {c: shingles(content_norm[c]) for c in cids}

    # ---------------- text-quality flags ----------------
    live_re = re.compile(CONFIG["live_blog_title_pattern"], re.IGNORECASE)
    titles_by_cluster = df.groupby("exact_cluster_id")["title"].apply(list)
    flag_rows = []
    for cid in cids:
        tok_all = len(tokens(cl.at[cid, "norm"]))
        tok_content = len(tokens(content_norm[cid]))
        share = 1 - tok_content / tok_all if tok_all else 1.0
        raw = "" if pd.isna(cl.at[cid, "raw"]) else str(cl.at[cid, "raw"])
        repl_share = raw.count("�") / max(len(raw), 1)
        reasons = []
        if tok_content < CONFIG["short_content_tokens"]:
            reasons.append("SHORT_CONTENT")
        if share >= CONFIG["boilerplate_heavy_share"]:
            reasons.append("BOILERPLATE_HEAVY_EXTRACTION")
        if removed_paywall[cid]:
            reasons.append("PAYWALL_OR_TEASER_BLOCK")
        if any(live_re.search(str(t)) for t in titles_by_cluster[cid]):
            reasons.append("LIVE_BLOG_OR_ROUNDUP_TITLE")
        if repl_share >= CONFIG["corruption_replacement_char_share"]:
            reasons.append("CORRUPTED_TEXT")
        flag_rows.append({"exact_cluster_id": cid, "rep_record_id": cl.at[cid, "rep_record_id"],
                          "event_id": cl.at[cid, "event_id"], "domain": cl.at[cid, "domain"],
                          "n_records": int(cl.at[cid, "n_records"]),
                          "tokens_original": tok_all, "tokens_content": tok_content,
                          "boilerplate_token_share": round(share, 4),
                          "boilerplate_lines_removed": removed_count[cid],
                          "replacement_char_share": round(repl_share, 4),
                          "flagged": bool(reasons), "flag_reasons": ";".join(reasons),
                          "status": STATUS})
    flags = pd.DataFrame(flag_rows).set_index("exact_cluster_id", drop=False)
    flagged = set(flags.index[flags.flagged])

    # ---------------- pairwise evidence ----------------
    index = defaultdict(set)
    for c in cids:
        for s in SH[c] | SC[c]:
            index[s].add(c)
    cand_pairs = set()
    for members in index.values():
        if len(members) > 1:
            cand_pairs.update(combinations(sorted(members), 2))

    T = CONFIG["containment_threshold"]
    pair_rows, qualifying = [], {}
    for a, b in sorted(cand_pairs):
        cc = containment(SC[a], SC[b])
        rc = containment(SH[a], SH[b])
        if max(cc, rc) < CONFIG["evidence_floor"]:
            continue
        same_event = cl.at[a, "event_id"] == cl.at[b, "event_id"]
        la, lb = len(SC[a]), len(SC[b])
        ratio = min(la, lb) / max(la, lb) if max(la, lb) else 0.0
        reasons = []
        if not same_event:
            decision = "CROSS_EVENT_PROHIBITED"
        elif cc >= T:
            if a in flagged:
                reasons.append(f"A_FLAGGED:{flags.at[a, 'flag_reasons']}")
            if b in flagged:
                reasons.append(f"B_FLAGGED:{flags.at[b, 'flag_reasons']}")
            if ratio < CONFIG["min_length_ratio"]:
                reasons.append(f"LENGTH_ASYMMETRY_POSSIBLE_EMBEDDING(ratio={ratio:.3f})")
            decision = "MANUAL_REVIEW" if reasons else "QUALIFYING"
        elif cc >= CONFIG["borderline_low"]:
            decision = "BORDERLINE_MANUAL_REVIEW"
            reasons.append(f"CONTENT_CONTAINMENT_IN_[{CONFIG['borderline_low']},{T})")
        else:
            decision = "BELOW_THRESHOLD"
        if decision == "QUALIFYING":
            qualifying[(a, b)] = cc
        pair_rows.append({"cluster_a": a, "cluster_b": b,
                          "rep_record_a": cl.at[a, "rep_record_id"], "rep_record_b": cl.at[b, "rep_record_id"],
                          "event_a": cl.at[a, "event_id"], "event_b": cl.at[b, "event_id"],
                          "same_event": same_event,
                          "content_containment": round(cc, 6), "raw_containment": round(rc, 6),
                          "content_jaccard": round(jaccard(SC[a], SC[b]), 6),
                          "content_shingles_a": la, "content_shingles_b": lb,
                          "length_ratio": round(ratio, 6),
                          "shared_content_shingles": len(SC[a] & SC[b]),
                          "decision": decision, "decision_reasons": ";".join(reasons)})
    pairs = pd.DataFrame(pair_rows)

    # ---------------- complete-linkage unit formation (per event) ----------------
    unit_of = {}
    for ev in sorted(cl.event_id.unique()):
        members = sorted(c for c in cids if cl.at[c, "event_id"] == ev)
        if len(members) == 1:
            unit_of[members[0]] = (ev, 0, members)
            continue
        n = len(members)
        pos = {c: i for i, c in enumerate(members)}
        D = np.ones((n, n))
        np.fill_diagonal(D, 0.0)
        for (a, b), cc in qualifying.items():
            if a in pos and b in pos:
                D[pos[a], pos[b]] = D[pos[b], pos[a]] = 1.0 - cc
        labels = fcluster(linkage(squareform(D, checks=False), method=CONFIG["linkage_method"]),
                          t=1.0 - T, criterion="distance")
        groups = defaultdict(list)
        for c, lab in zip(members, labels):
            groups[lab].append(c)
        for g in groups.values():
            g = sorted(g)
            for c in g:
                unit_of[c] = (ev, None, g)
    unit_members = {}
    for c, (_, _, g) in unit_of.items():
        unit_members[tuple(g)] = g
    unit_id = {}
    for g in unit_members.values():
        uid = "U_" + h("|".join(g), 12)
        for c in g:
            unit_id[c] = uid

    # ---------------- conflicts / ambiguity ----------------
    pairs["same_unit"] = [unit_id[a] == unit_id[b] for a, b in zip(pairs.cluster_a, pairs.cluster_b)]
    split_mask = (pairs.decision == "QUALIFYING") & ~pairs.same_unit
    pairs.loc[split_mask, "decision"] = "QUALIFYING_SPLIT_BY_COMPLETE_LINK"
    conflict_units = set()
    for r in pairs[split_mask].itertuples():
        conflict_units.update([unit_id[r.cluster_a], unit_id[r.cluster_b]])
    pairs["status"] = STATUS

    # ---------------- unit table ----------------
    unit_rows = []
    for g in sorted(unit_members.values(), key=lambda x: x[0]):
        uid = unit_id[g[0]]
        mp = [(a, b) for a, b in combinations(g, 2)]
        sims = [containment(SC[a], SC[b]) for a, b in mp]
        n_rec = int(sum(cl.at[c, "n_records"] for c in g))
        unit_rows.append({
            "unit_id": uid, "event_id": cl.at[g[0], "event_id"],
            "n_exact_clusters": len(g), "n_records": n_rec,
            "n_records_included_in_v0": int(sum(cl.at[c, "n_records_included"] for c in g)),
            "unit_type": ("MULTI_CLUSTER_PROPOSED_MERGE" if len(g) > 1 else
                          ("EXACT_DUPLICATE_CLUSTER" if n_rec > 1 else "SINGLE_RECORD")),
            "member_pairs": len(mp),
            "min_member_content_containment": round(min(sims), 6) if sims else None,
            "mean_member_content_containment": round(float(np.mean(sims)), 6) if sims else None,
            "has_flagged_cluster": any(c in flagged for c in g),
            "conflict_with_other_unit": uid in conflict_units,
            "member_clusters": ";".join(g),
            "member_rep_records": ";".join(cl.at[c, "rep_record_id"] for c in g),
            "status": STATUS})
    units = pd.DataFrame(unit_rows)

    # ---------------- membership table ----------------
    df["unit_id"] = df["exact_cluster_id"].map(unit_id)
    umap = units.set_index("unit_id")
    df["unit_type"] = df["unit_id"].map(umap["unit_type"])
    df["unit_n_exact_clusters"] = df["unit_id"].map(umap["n_exact_clusters"])
    df["unit_n_records"] = df["unit_id"].map(umap["n_records"])
    df["exact_cluster_size"] = df.groupby("exact_cluster_id")["record_id"].transform("size")
    df["cluster_flag_reasons"] = df["exact_cluster_id"].map(flags["flag_reasons"])
    involved = defaultdict(set)
    for r in pairs[pairs.decision.isin(["MANUAL_REVIEW", "BORDERLINE_MANUAL_REVIEW",
                                        "QUALIFYING_SPLIT_BY_COMPLETE_LINK"])].itertuples():
        involved[r.cluster_a].add(r.decision)
        involved[r.cluster_b].add(r.decision)

    def review_reasons(c):
        rs = []
        if c in flagged:
            rs.append("TEXT_QUALITY_FLAG")
        rs += sorted(involved.get(c, []))
        if unit_id[c] in conflict_units:
            rs.append("UNIT_CONFLICT")
        return ";".join(dict.fromkeys(rs))

    df["manual_review_reasons"] = df["exact_cluster_id"].map(review_reasons)
    df["manual_review"] = df["manual_review_reasons"].ne("")
    df["status"] = STATUS
    membership = df[["record_id", "event_id", "domain", "url", "title", "final_eligibility_decision",
                     "included_in_v0", "exact_cluster_id", "exact_cluster_size", "unit_id", "unit_type",
                     "unit_n_exact_clusters", "unit_n_records", "cluster_flag_reasons",
                     "manual_review", "manual_review_reasons", "status"]]

    # ---------------- manual-review queue ----------------
    queue = []
    for r in pairs[pairs.decision.isin(["MANUAL_REVIEW", "BORDERLINE_MANUAL_REVIEW",
                                        "QUALIFYING_SPLIT_BY_COMPLETE_LINK"])].itertuples():
        queue.append({"item_type": "PAIR", "item_category": r.decision, "event_id": r.event_a,
                      "cluster_a": r.cluster_a, "cluster_b": r.cluster_b,
                      "rep_record_a": r.rep_record_a, "rep_record_b": r.rep_record_b,
                      "content_containment": r.content_containment, "length_ratio": r.length_ratio,
                      "reasons": r.decision_reasons or "Qualifying pair left in different units by complete linkage",
                      "status": STATUS})
    for c in sorted(flagged):
        queue.append({"item_type": "CLUSTER", "item_category": "TEXT_QUALITY_FLAG",
                      "event_id": cl.at[c, "event_id"], "cluster_a": c, "cluster_b": "",
                      "rep_record_a": cl.at[c, "rep_record_id"], "rep_record_b": "",
                      "content_containment": None, "length_ratio": None,
                      "reasons": flags.at[c, "flag_reasons"], "status": STATUS})
    queue = pd.DataFrame(queue)
    if len(queue):
        queue.insert(0, "queue_item_id", [f"Q{i:04d}" for i in range(1, len(queue) + 1)])

    # ---------------- boilerplate log ----------------
    bl = pd.DataFrame([{"line_hash": h(nl, 12), "criterion": v["criterion"], "n_events": v["n_events"],
                        "max_same_domain_clusters": v["max_same_domain_clusters"],
                        "n_clusters_containing": v["n_clusters"],
                        "paywall_pattern": bool(paywall_re.search(line_example[nl])),
                        "line_text": line_example[nl], "status": STATUS}
                       for nl, v in sorted(boiler.items())])
    cleaned = pd.DataFrame([{"exact_cluster_id": c, "rep_record_id": cl.at[c, "rep_record_id"],
                             "event_id": cl.at[c, "event_id"],
                             "original_text_unmodified": cl.at[c, "raw"],
                             "content_text_for_similarity_only": content_norm[c],
                             "status": STATUS} for c in cids])

    # ---------------- validation (all must pass before anything is written) ----------------
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    check("759 records, unique IDs", len(membership) == EXPECTED_RECORDS
          and membership.record_id.nunique() == EXPECTED_RECORDS, f"{len(membership)} rows")
    check("every record has a unit", membership.unit_id.notna().all())
    check("no unit spans more than one event",
          (membership.groupby("unit_id").event_id.nunique() == 1).all())
    check("every exact cluster lies in exactly one unit",
          (membership.groupby("exact_cluster_id").unit_id.nunique() == 1).all())
    bad_pairs = 0
    for g in unit_members.values():
        for a, b in combinations(g, 2):
            key = (a, b) if a < b else (b, a)
            if key not in qualifying:
                bad_pairs += 1
    check("complete link: every member pair of every multi-cluster unit is QUALIFYING",
          bad_pairs == 0, f"{bad_pairs} non-qualifying member pairs")
    check("flagged clusters are never merged with another cluster",
          all(len(unit_members_g) == 1 for unit_members_g in unit_members.values()
              if any(c in flagged for c in unit_members_g)))
    check("no qualifying pair involves a flagged cluster",
          not any(a in flagged or b in flagged for a, b in qualifying))
    check("no cross-event qualifying pair",
          all(cl.at[a, "event_id"] == cl.at[b, "event_id"] for a, b in qualifying))
    if STEP2_TABLE.exists():
        s2 = pd.read_csv(STEP2_TABLE, dtype={"record_id": str})[["record_id", "exact_cluster_id"]]
        mm = membership.merge(s2, on="record_id", suffixes=("", "_step2"))
        check("exact-cluster IDs identical to Step 2 table",
              len(mm) == EXPECTED_RECORDS and (mm.exact_cluster_id == mm.exact_cluster_id_step2).all())
    leak = [c for frame in (membership, units, pairs, queue, flags)
            for c in frame.columns if re.search(r"(^|_)(S|F|D)$|score|sensational|framing|misalign|rationale",
                                                c, re.IGNORECASE)]
    check("no S/F/D or score columns in outputs", not leak, ",".join(leak))
    if not all(c[1] for c in checks):
        print("VALIDATION FAILED — nothing written.")
        for name, ok, detail in checks:
            print(f"  {'PASS' if ok else 'FAIL'} {name} {detail}")
        return 1

    # ---------------- summary numbers ----------------
    inc = membership[membership.included_in_v0]
    size = units.set_index("unit_id").n_records
    multi = units[units.unit_type == "MULTI_CLUSTER_PROPOSED_MERGE"]
    q_counts = queue.groupby("item_category").size().to_dict() if len(queue) else {}
    flag_reason_counts = defaultdict(int)
    for rs in flags.loc[flags.flagged, "flag_reasons"]:
        for r in rs.split(";"):
            flag_reason_counts[r] += 1
    rec_review_reasons = defaultdict(int)
    for rs in membership.manual_review_reasons:
        for r in filter(None, rs.split(";")):
            rec_review_reasons[r] += 1
    summary = {
        "status": STATUS,
        "records": len(membership), "records_included_in_v0": int(membership.included_in_v0.sum()),
        "exact_clusters": len(cids), "units_all_records": len(units),
        "units_included_records": int(inc.unit_id.nunique()),
        "multi_cluster_proposed_merges": len(multi),
        "records_in_multi_cluster_merges": int(multi.n_records.sum()),
        "exact_duplicate_cluster_units": int((units.unit_type == "EXACT_DUPLICATE_CLUSTER").sum()),
        "single_record_units": int((units.unit_type == "SINGLE_RECORD").sum()),
        "boilerplate_lines": len(bl), "clusters_with_boilerplate_removed": int(sum(v > 0 for v in removed_count.values())),
        "flagged_clusters": len(flagged), "flagged_records": int(membership.exact_cluster_id.isin(flagged).sum()),
        "flag_reason_counts_clusters": dict(sorted(flag_reason_counts.items())),
        "manual_review_records": int(membership.manual_review.sum()),
        "manual_review_records_included_in_v0": int(inc.manual_review.sum()),
        "manual_review_reason_counts_records": dict(sorted(rec_review_reasons.items())),
        "queue_items_by_category": q_counts,
        "pair_decisions": pairs.decision.value_counts().sort_index().to_dict(),
        "units_with_conflict": len(conflict_units),
        "unit_size_distribution_records": {str(k): int(v) for k, v in size.value_counts().sort_index().items()},
        "units_included_by_event": {k: int(v) for k, v in inc.groupby("event_id").unit_id.nunique().items()},
    }

    # ---------------- write ----------------
    out.mkdir(parents=True, exist_ok=False)

    def w(name, text):
        with (out / name).open("x", encoding="utf-8", newline="") as fh:
            fh.write(text)

    w("canonical_unit_membership_PROVISIONAL.csv", to_csv(membership))
    w("proposed_units_PROVISIONAL.csv", to_csv(units))
    w("proposed_merge_groups_PROVISIONAL.csv", to_csv(multi))
    w("pairwise_evidence_PROVISIONAL.csv", to_csv(pairs))
    w("manual_review_queue_PROVISIONAL.csv", to_csv(queue))
    w("text_quality_flags_PROVISIONAL.csv", to_csv(flags.reset_index(drop=True)))
    w("boilerplate_lines_removed_PROVISIONAL.csv", to_csv(bl))
    w("cluster_texts_original_and_content_PROVISIONAL.csv", to_csv(cleaned))
    w("run_summary_PROVISIONAL.json", json.dumps(summary, indent=2, ensure_ascii=False) + "\n")

    largest = multi.sort_values(["n_records", "unit_id"], ascending=[False, True]).head(10)
    largest_all = units.sort_values(["n_records", "unit_id"], ascending=[False, True]).head(5)

    def md(frame):
        return frame.to_markdown(index=False) if len(frame) else "_None._"

    hash_lines = "\n".join(f"| `{p.relative_to(ROOT).as_posix()}` | `{v}` |" for p, v in input_hashes.items())
    cfg_lines = "\n".join(f"| `{k}` | `{v}` |" for k, v in CONFIG.items())
    check_lines = "\n".join(f"| {n} | {'PASS' if ok else 'FAIL'} | {d} |" for n, ok, d in checks)
    report = f"""# Strategy F — Provisional Canonical Units (Run Report)

**{STATUS}**

Generator: `scripts/phase2_v1_step4_strategy_f_units.py` (SHA-256 `{script_hash}`)

## Inputs (read-only)

| File | SHA-256 |
|---|---|
{hash_lines}

No Phase 3 or Phase 4 output, and no S/F/D score, is read.

## Configuration (provisional values)

| Key | Value |
|---|---|
{cfg_lines}

## Method

1. **Exact-body clusters.** Body text is lowercased and whitespace-collapsed; identical
   normalized bodies form one cluster (`C_` + SHA-256 prefix), identical to Step 2.
2. **Boilerplate.** A text line of at least {CONFIG['boilerplate_min_line_chars']} characters is boilerplate if it
   occurs in clusters from at least {CONFIG['boilerplate_min_events']} events, or in at least
   {CONFIG['boilerplate_min_same_domain_clusters']} clusters of the same domain. Boilerplate lines are removed
   **for similarity measurement only**; `cluster_texts_original_and_content_PROVISIONAL.csv`
   keeps the original text unmodified next to the content text. Every removed line is logged in
   `boilerplate_lines_removed_PROVISIONAL.csv`.
3. **Text-quality flags.** SHORT_CONTENT (< {CONFIG['short_content_tokens']} content tokens; provisional),
   BOILERPLATE_HEAVY_EXTRACTION (>= {CONFIG['boilerplate_heavy_share']:.0%} of tokens are boilerplate),
   PAYWALL_OR_TEASER_BLOCK (a removed boilerplate line matches the paywall pattern),
   LIVE_BLOG_OR_ROUNDUP_TITLE (title pattern), CORRUPTED_TEXT (>= {CONFIG['corruption_replacement_char_share']:.0%}
   replacement characters). Flagged clusters are never merged automatically.
4. **Pair decisions** (exhaustive over all cluster pairs sharing any 5-token sequence):
   - `CROSS_EVENT_PROHIBITED`: different events; never merged.
   - `QUALIFYING`: same event, content containment >= {T}, neither cluster flagged, and length ratio
     >= {CONFIG['min_length_ratio']}.
   - `MANUAL_REVIEW`: same event, content containment >= {T}, but a cluster is flagged or the length
     ratio is below {CONFIG['min_length_ratio']} (possible quotation/embedding).
   - `BORDERLINE_MANUAL_REVIEW`: same event, content containment in [{CONFIG['borderline_low']}, {T}).
   - `QUALIFYING_SPLIT_BY_COMPLETE_LINK`: qualifying, but complete linkage placed the two clusters in
     different units because some other member pair does not qualify. Reported as a conflict.
   - `BELOW_THRESHOLD`: otherwise.
5. **Units.** Within each event, complete-linkage clustering on distance `1 − content containment`
   for qualifying pairs and `1` for every other pair, cut at `1 − {T}`. Every member pair of a
   multi-cluster unit is therefore a qualifying pair. Connected components are not used.

## Results

| Measure | Value |
|---|---:|
| Records | {summary['records']} |
| Records included in v0 | {summary['records_included_in_v0']} |
| Exact-body clusters | {summary['exact_clusters']} |
| Provisional units (all records) | {summary['units_all_records']} |
| Provisional units (records included in v0) | {summary['units_included_records']} |
| Proposed multi-cluster merges | {summary['multi_cluster_proposed_merges']} (covering {summary['records_in_multi_cluster_merges']} records) |
| Exact-duplicate cluster units | {summary['exact_duplicate_cluster_units']} |
| Single-record units | {summary['single_record_units']} |
| Units with a complete-link conflict | {summary['units_with_conflict']} |
| Boilerplate lines detected | {summary['boilerplate_lines']} |
| Flagged clusters / records | {summary['flagged_clusters']} / {summary['flagged_records']} |
| Records needing manual review | {summary['manual_review_records']} ({summary['manual_review_records_included_in_v0']} included in v0) |

**Flag reasons (clusters):** {', '.join(f'{k} {v}' for k, v in summary['flag_reason_counts_clusters'].items())}

**Manual-review reasons (records; a record can have several):**
{', '.join(f'{k} {v}' for k, v in summary['manual_review_reason_counts_records'].items())}

**Manual-review queue items:** {', '.join(f'{k} {v}' for k, v in q_counts.items())}

**Pair decisions:** {', '.join(f'{k} {v}' for k, v in summary['pair_decisions'].items())}

**Unit size distribution (records per unit: number of units):**
{', '.join(f'{k}: {v}' for k, v in summary['unit_size_distribution_records'].items())}

**Units per event (records included in v0):**
{', '.join(f'{k} {v}' for k, v in summary['units_included_by_event'].items())}

### Largest units overall

{md(largest_all[['unit_id', 'event_id', 'unit_type', 'n_exact_clusters', 'n_records', 'min_member_content_containment', 'member_rep_records']])}

### Largest proposed multi-cluster merges

{md(largest[['unit_id', 'event_id', 'n_exact_clusters', 'n_records', 'min_member_content_containment', 'conflict_with_other_unit', 'member_rep_records']])}

## Validation (performed before writing)

| Check | Result | Detail |
|---|---|---|
{check_lines}

## Limitations

- All thresholds and patterns are provisional working values. None is validated.
- The length-ratio rule is an implementation of "quotation or summary stays separate"; it may send
  genuine trimmed copies to manual review. It needs researcher confirmation.
- Complete linkage is order-independent in definition, but when a cluster qualifies with members of
  two incompatible groups the assignment is one of several valid partitions. Such cases are listed as
  conflicts and need human review.
- The live-blog and paywall patterns are lexical and can miss or over-flag pages.
- Units are proposals. **{STATUS}**
"""
    w("RUN_REPORT_PROVISIONAL.md", report)

    print(f"{STATUS}")
    for name, ok, detail in checks:
        print(f"  PASS {name} {detail}")
    print(json.dumps({k: summary[k] for k in (
        "records", "units_all_records", "units_included_records", "multi_cluster_proposed_merges",
        "flagged_clusters", "manual_review_records", "units_with_conflict")}, indent=2))
    print(f"Outputs written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
