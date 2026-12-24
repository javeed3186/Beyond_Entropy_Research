"""Beyond Entropy V2 — exact and near-duplicate detection, syndication groups (Phase 1A foundation, 2026-11-24).

Why a separate module: dedup produces *proposals*; grouping is formed only from logged decisions. Keeping the
algorithm apart from the decision log (v2_schema) makes that separation enforceable and testable.

Standard library only (MinHash over character 5-gram shingles + banded LSH, architecture §F.3).

Safeguards (architecture §F.4):
  * thresholds τ_low / τ_high are REQUIRED arguments with no defaults — they are not frozen until the pilot;
  * pairs from different events are never proposed for automatic merge unless the normalised bodies are identical;
  * pairs with τ_low <= J < τ_high go to REVIEW;
  * bodies shorter than a caller-supplied minimum are not near-dup matched (REVIEW_SHORT_TEXT if they collide);
  * nothing here merges anything: syndication groups are built only from accepted MERGE_SYNDICATION decisions.

Pair classes:
  EXACT_DUPLICATE            identical normalised body (same content_cluster_id)
  NEAR_DUPLICATE_PROPOSED    J >= τ_high, same event (still needs a dedup_decision row to take effect)
  REVIEW_UNCERTAIN           τ_low <= J < τ_high
  REVIEW_CROSS_EVENT         J >= τ_low but the two items belong to different events (never auto-proposed)
  REVIEW_SHORT_TEXT          either body below min_chars, unless the shorter text's shingle containment in the
                             other is < τ_low (then DISTINCT). Containment, not Jaccard, so a teaser inside its full
                             article is still reviewed. (Fix approved 2026-11-24; before it, every short pair was
                             REVIEW_SHORT_TEXT. classify_pair without `containment` keeps that old behaviour.)
  DISTINCT                   J < τ_low
"""
from __future__ import annotations

import hashlib
import random
from itertools import combinations

from v2_ids import content_cluster_id, normalize, sha256_hex

MINHASH_VERSION = "MINHASH-char5-v0.1-2026-11-24"
_MERSENNE = (1 << 61) - 1
_MAX64 = (1 << 64) - 1


def shingles(text: str, k: int = 5) -> set[str]:
    t = normalize(text)
    if len(t) <= k:
        return {t} if t else set()
    return {t[i:i + k] for i in range(len(t) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def _h64(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "big")


def _perm_params(num_perm: int, seed: int):
    rng = random.Random(seed)
    return [(rng.randrange(1, _MERSENNE), rng.randrange(0, _MERSENNE)) for _ in range(num_perm)]


def minhash(sh: set[str], num_perm: int = 128, seed: int = 1) -> tuple[int, ...]:
    params = _perm_params(num_perm, seed)
    if not sh:
        return tuple([_MAX64] * num_perm)
    hs = [_h64(s) for s in sh]
    return tuple(min(((a * h + b) % _MERSENNE) for h in hs) for a, b in params)


def minhash_similarity(sig_a, sig_b) -> float:
    return sum(x == y for x, y in zip(sig_a, sig_b)) / len(sig_a)


def lsh_candidates(signatures: dict, bands: int, rows: int) -> set[tuple[str, str]]:
    """signatures: {item_id: signature}. Returns sorted (id_a, id_b) candidate pairs."""
    out = set()
    for b in range(bands):
        buckets: dict[tuple, list[str]] = {}
        for item_id, sig in signatures.items():
            if len(sig) < bands * rows:
                raise ValueError("signature shorter than bands*rows")
            buckets.setdefault(tuple(sig[b * rows:(b + 1) * rows]), []).append(item_id)
        for ids in buckets.values():
            for x, y in combinations(sorted(ids), 2):
                out.add((x, y))
    return out


def exact_groups(items) -> dict[str, list[str]]:
    """items: iterable of dicts with item_id, body. Returns {content_cluster_id: [item_ids]} (all clusters)."""
    groups: dict[str, list[str]] = {}
    for it in items:
        groups.setdefault(content_cluster_id(it["body"]), []).append(it["item_id"])
    return {k: sorted(v) for k, v in groups.items()}


def classify_pair(j: float, *, tau_low: float, tau_high: float, same_event: bool,
                  identical: bool, short: bool, containment: float | None = None) -> str:
    if tau_low is None or tau_high is None:
        raise ValueError("tau_low and tau_high must be supplied (thresholds are not frozen)")
    if not 0.0 <= tau_low <= tau_high <= 1.0:
        raise ValueError("require 0 <= tau_low <= tau_high <= 1")
    if identical:
        return "EXACT_DUPLICATE"
    if short:
        # Short pairs: Jaccard is unreliable (a teaser inside a full article has low J), so use containment
        # |A∩B|/min(|A|,|B|) when the caller supplies it; clearly unrelated short pairs are then DISTINCT.
        if containment is not None and containment < tau_low:
            return "DISTINCT"
        return "REVIEW_SHORT_TEXT"
    if j < tau_low:
        return "DISTINCT"
    if not same_event:
        return "REVIEW_CROSS_EVENT"
    if j >= tau_high:
        return "NEAR_DUPLICATE_PROPOSED"
    return "REVIEW_UNCERTAIN"


def find_near_duplicates(items, *, tau_low: float, tau_high: float, min_chars: int,
                         num_perm: int = 128, bands: int = 32, rows: int = 4, seed: int = 1,
                         exhaustive: bool = False) -> list[dict]:
    """Propose pair classifications. items: dicts with item_id, event_ids (iterable), body.

    Candidates come from LSH (or all pairs if exhaustive=True, feasible at pilot scale); the reported similarity
    is the exact Jaccard of the shingle sets, with the MinHash estimate kept for audit. DISTINCT pairs are omitted.
    Returns rows shaped for near_dup_candidates.csv plus a `pair_class` column.
    """
    if min_chars is None:
        raise ValueError("min_chars must be supplied")
    items = list(items)
    ids = [it["item_id"] for it in items]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate item_id in input")
    by_id = {it["item_id"]: it for it in items}
    sh = {i: shingles(by_id[i]["body"]) for i in ids}
    sig = {i: minhash(sh[i], num_perm=num_perm, seed=seed) for i in ids}
    norm = {i: normalize(by_id[i]["body"]) for i in ids}
    pairs = set(combinations(sorted(ids), 2)) if exhaustive else lsh_candidates(sig, bands, rows)
    # identical bodies always pair, whatever LSH says
    for grp in exact_groups(items).values():
        pairs.update(combinations(grp, 2))
    params = f"{MINHASH_VERSION};k=5;num_perm={num_perm};bands={bands};rows={rows};seed={seed};" \
             f"tau_low={tau_low};tau_high={tau_high};min_chars={min_chars};exhaustive={exhaustive}"
    out = []
    for a, b in sorted(pairs):
        j = jaccard(sh[a], sh[b])
        ev_a, ev_b = set(by_id[a].get("event_ids", ())), set(by_id[b].get("event_ids", ()))
        short = min(len(norm[a]), len(norm[b])) < min_chars
        cont = len(sh[a] & sh[b]) / min(len(sh[a]), len(sh[b])) if short and sh[a] and sh[b] else None
        cls = classify_pair(
            j, tau_low=tau_low, tau_high=tau_high,
            same_event=bool(ev_a & ev_b),
            identical=norm[a] == norm[b],
            short=short, containment=cont,
        )
        if cls == "DISTINCT":
            continue
        out.append({
            "pair_id": "P_" + sha256_hex(f"{a}|{b}|{params}")[:16],
            "item_a": a, "item_b": b,
            "method": "MINHASH_LSH_JACCARD" if not exhaustive else "EXHAUSTIVE_JACCARD",
            "params": params,
            "similarity": round(j, 6),
            "minhash_estimate": round(minhash_similarity(sig[a], sig[b]), 6),
            "above_threshold": j >= tau_high,
            "pair_class": cls,
        })
    return out


class _UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def syndication_groups(cluster_ids, decisions, pairs) -> list[dict]:
    """Build groups from DECISIONS ONLY.

    cluster_ids: all content clusters (each is at least a singleton group).
    decisions: dedup_decisions rows (dedup_decision_id, pair_id, decision, ...) — only the latest non-superseded
               decision per pair counts; only MERGE_SYNDICATION merges.
    pairs: {pair_id: (cluster_a, cluster_b)}.
    """
    superseded = {d.get("supersedes_decision_id") for d in decisions if d.get("supersedes_decision_id")}
    current: dict[str, dict] = {}
    for d in decisions:
        if d["dedup_decision_id"] in superseded:
            continue
        if d["pair_id"] in current:
            raise ValueError(f"two current decisions for pair {d['pair_id']}; supersede one explicitly")
        current[d["pair_id"]] = d
    uf = _UnionFind()
    for c in cluster_ids:
        uf.find(c)
    formed: dict[str, list[str]] = {}
    for pid, d in sorted(current.items()):
        if d["decision"] != "MERGE_SYNDICATION":
            continue
        if pid not in pairs:
            raise ValueError(f"decision {d['dedup_decision_id']} refers to unknown pair {pid}")
        a, b = pairs[pid]
        uf.union(a, b)
        formed.setdefault(a, []).append(d["dedup_decision_id"])
    members: dict[str, list[str]] = {}
    for c in uf.parent:
        members.setdefault(uf.find(c), []).append(c)
    out = []
    for root, cs in members.items():
        cs = sorted(cs)
        dec_ids = sorted({x for c in cs for x in formed.get(c, [])})
        out.append({"group_id": "G_" + sha256_hex("|".join(cs))[:16], "cluster_ids": cs,
                    "formed_by_decision_ids": dec_ids})
    return sorted(out, key=lambda g: g["group_id"])
