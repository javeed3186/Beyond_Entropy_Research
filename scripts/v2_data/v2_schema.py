"""Beyond Entropy V2 — pilot table schemas, validator and append-only writer (Phase 1A foundation, 2026-11-24).

Why a separate module: the schema is the contract between collection, QC, dedup and later phases. The validator
(the architecture §G "validator") must be runnable on its own, before every freeze, without importing collection
or dedup code. Standard library only.

Scope: the Pilot-1A tables of the architecture §C/§D (L1 registry, L2 QC, L3 dedup). Later-layer tables (frame,
splits, annotations, predictions) are not defined yet — that would exceed the approved Phase 1A scope.

Extensions to the architecture, both proposed in the QC protocol ("Contradictions and alignment notes" 1 and §16):
  * `qc_states.csv` — append-only QC state rows with the §16 state machine; `articles.status` stays derived;
  * `lang_qc.csv`   — one row per language-ID run (v2_lang output), a QC flag, never an exclusion.
Deviation to note: near_dup_candidates uses `item_a`/`item_b` (an item may be a content cluster or an article)
instead of `cluster_a`/`cluster_b`, and adds `minhash_estimate` and `pair_class`.

CLI:  python -I -B v2_schema.py validate <table_dir>      -> JSON report; exit code 0 = valid, 1 = errors
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from datetime import datetime

SCHEMA_VERSION = "V2-PILOT1A-SCHEMA-v0.1-2026-11-24"

# ----------------------------------------------------------------------------- vocabularies
SOURCES = ["GDELT_DOC", "GDELT_GKG", "MEDIACLOUD", "MANUAL_SEED", "SYNTHETIC"]
QC_STATES = ["DISCOVERED", "URL_CANONICAL", "FETCH_PENDING", "TEXT_OK", "TEXT_PARTIAL", "RECOVERY_PENDING",
             "TEXT_FAILED", "AUTO_QC", "RELEVANCE_PENDING", "ELIGIBLE", "INELIGIBLE", "HOLD", "DEDUP_ASSIGNED",
             "FRAME_ELIGIBLE", "FRAME_EXCLUDED"]
# QC protocol §16. TEXT_PARTIAL has no outgoing transition in the protocol; it can only be left by an explicit
# superseding row. That gap is reported, not filled here.
QC_TRANSITIONS = {
    "DISCOVERED": {"URL_CANONICAL"},
    "URL_CANONICAL": {"FETCH_PENDING"},
    "FETCH_PENDING": {"TEXT_OK", "TEXT_PARTIAL", "RECOVERY_PENDING"},
    "RECOVERY_PENDING": {"TEXT_OK", "TEXT_FAILED"},
    "TEXT_OK": {"AUTO_QC"},
    "AUTO_QC": {"RELEVANCE_PENDING"},
    "RELEVANCE_PENDING": {"ELIGIBLE", "INELIGIBLE", "HOLD"},
    "HOLD": {"ELIGIBLE", "INELIGIBLE"},
    "ELIGIBLE": {"DEDUP_ASSIGNED"},
    "DEDUP_ASSIGNED": {"FRAME_ELIGIBLE", "FRAME_EXCLUDED"},
}
REASON_CODES = [  # QC protocol §16 exclusion reason codes (verbatim) + REL_PRE_EVENT (researcher decision D-D,
    # Command 9, 2026-11-25; screening protocol SP-v1). Additive only: no existing code changed or removed.
    "REL_OFF_EVENT", "REL_PASSING_MENTION", "REL_MULTI_STORY", "REL_PRE_EVENT",
    "TYPE_PRESS_RELEASE", "TYPE_NON_NEWS", "TYPE_SPONSORED", "TYPE_TRANSCRIPT", "NOT_AN_ARTICLE",
    "DATE_OUT_OF_WINDOW", "DATE_UNRESOLVED",
    "TEXT_FAILED_PAYWALL", "TEXT_FAILED_HTTP", "TEXT_FAILED_ROBOTS", "TEXT_FAILED_NO_ARCHIVE",
    "TEXT_PARTIAL_TEASER", "BODY_MISMATCH", "UNREADABLE", "CONTAM_SEVERE",
    "LANG_NON_ENGLISH", "LANG_UNCERTAIN",
    "DUPLICATE_URL",
]
QC_FLAGS = ["OPINION", "LIVE_BLOG", "AGGREGATOR", "OUTLET_UNRESOLVED", "TRANSLATION_PUBLISHER", "MULTI_EVENT",
            "TRUNCATED", "CONTAM_ADS", "DATE_CONFLICT", "SHORT_TEXT"]
STATES_REQUIRING_REASON = {"TEXT_FAILED", "INELIGIBLE", "HOLD", "FRAME_EXCLUDED"}
PAIR_CLASSES = ["EXACT_DUPLICATE", "NEAR_DUPLICATE_PROPOSED", "REVIEW_UNCERTAIN", "REVIEW_CROSS_EVENT",
                "REVIEW_SHORT_TEXT"]
LANG_QC_STATUSES = ["LANG_OK", "HOLD_LANG_UNCERTAIN", "HOLD_LANG_NON_TARGET"]


def C(name, typ="str", required=True, enum=None):
    return {"name": name, "type": typ, "required": required, "enum": enum}


# ----------------------------------------------------------------------------- tables
TABLES = {
    "events": {"pk": "event_id", "fk": {}, "cols": [
        C("event_id"), C("name"), C("category"), C("anchor_utc", "utc"), C("window_start_utc", "utc"),
        C("window_end_utc", "utc"), C("collection_mode", "enum", enum=["RETROSPECTIVE", "PROSPECTIVE"]),
        C("register_version"), C("preregistered_sha256", "sha256", required=False)]},
    "query_specs": {"pk": "query_spec_id", "fk": {"event_id": "events"}, "cols": [
        C("query_spec_id"), C("event_id"), C("source", "enum", enum=SOURCES), C("query_string"),
        C("params_json", "json"), C("slicing", "enum", enum=["NONE", "DAY", "HOUR"]),
        C("language_filter", required=False), C("spec_version"), C("created_utc", "utc")]},
    "discovery_requests": {"pk": "request_id", "fk": {"query_spec_id": "query_specs"}, "cols": [
        C("request_id"), C("query_spec_id"), C("slice_start_utc", "utc"), C("slice_end_utc", "utc"),
        C("request_utc", "utc"), C("http_status", "int", required=False), C("n_returned", "int", required=False),
        C("hit_cap", "bool"), C("rate_limited", "bool"), C("attempt_no", "int"), C("raw_path"),
        C("raw_sha256", "sha256"), C("collector_git_hash", required=False)]},
    "discovery_hits": {"pk": "hit_id", "fk": {"request_id": "discovery_requests", "article_id": "articles"},
                       "cols": [
        C("hit_id"), C("request_id"), C("rank_in_response", "int"), C("url_raw"), C("url_canonical"),
        C("title_discovered", required=False), C("domain_discovered", required=False),
        C("lang_discovered", required=False), C("pubdate_discovered_utc", "utc", required=False),
        C("article_id")]},
    "articles": {"pk": "article_id", "fk": {}, "cols": [
        C("article_id"), C("url_canonical"), C("urls_seen", "list"), C("outlet_id", required=False),
        C("event_ids", "list"), C("first_discovered_utc", "utc"), C("discovery_sources", "list"),
        C("pubdate_best_utc", "utc", required=False),
        C("pubdate_basis", "enum", required=False, enum=["PAGE_META", "DISCOVERY", "ARCHIVE"]),
        C("current_snapshot_id", required=False), C("canon_rules_version")]},
    "qc_states": {"pk": "qc_row_id", "fk": {"article_id": "articles"}, "cols": [
        C("qc_row_id"), C("article_id"), C("state", "enum", enum=QC_STATES),
        C("reason_code", "enum", required=False, enum=REASON_CODES), C("flags", "list"),
        C("rule_id", required=False), C("decided_by", "enum", enum=["RULE", "HUMAN"]),
        C("reviewer_role", required=False), C("decided_utc", "utc"),
        C("supersedes_qc_row_id", required=False), C("note", required=False)]},
    "lang_qc": {"pk": "lang_qc_id", "fk": {"article_id": "articles"}, "cols": [
        C("lang_qc_id"), C("article_id"), C("snapshot_id", required=False), C("lang_detected", required=False),
        C("lang_prob", "float", required=False), C("lang_detector"), C("lang_detector_version"),
        C("lang_seed", "int"), C("lang_target"), C("lang_min_prob", "float"), C("lang_min_chars", "int"),
        C("lang_qc_status", "enum", enum=LANG_QC_STATUSES),
        C("lang_hold_reason", "enum", required=False, enum=["LANG_UNCERTAIN", "LANG_NON_ENGLISH"]),
        C("lang_hold_detail", "enum", required=False, enum=["TOO_SHORT", "DETECTOR_ERROR", "LOW_PROBABILITY"]),
        C("n_chars", "int"), C("created_utc", "utc")]},
    # Added 2026-11-24 for Phase 1 collection (architecture §D retrieval_attempts; outcome enum extended for the
    # approved T3 workflow). Additive: no existing table changed.
    "retrieval_attempts": {"pk": "attempt_id", "fk": {"article_id": "articles"}, "cols": [
        C("attempt_id"), C("article_id"), C("method", "enum", enum=["PUBLISHER", "WAYBACK", "CCNEWS"]),
        C("attempt_utc", "utc"), C("url_requested"), C("final_url", required=False),
        C("http_status", "int", required=False), C("capture_id", required=False),
        C("robots_allowed", "bool", required=False),
        C("outcome", "enum", enum=["OK", "HTTP_ERROR", "PAYWALL", "EMPTY", "BLOCKED", "BLOCKED_ROBOTS", "RATE_LIMITED",
                                    "NETWORK_ERROR", "NO_ARCHIVE", "ARCHIVE_TOO_LATE", "NOT_ATTEMPTED_RESTRICTED"]),
        C("recovery_reason", required=False), C("html_path", required=False),
        C("html_sha256", "sha256", required=False), C("n_words", "int", required=False), C("note", required=False)]},
    "near_dup_candidates": {"pk": "pair_id", "fk": {}, "cols": [
        C("pair_id"), C("item_a"), C("item_b"), C("method"), C("params"), C("similarity", "float"),
        C("minhash_estimate", "float"), C("above_threshold", "bool"), C("pair_class", "enum", enum=PAIR_CLASSES)]},
    "dedup_decisions": {"pk": "dedup_decision_id", "fk": {"pair_id": "near_dup_candidates"}, "cols": [
        C("dedup_decision_id"), C("pair_id"), C("decision", "enum", enum=["MERGE_SYNDICATION", "KEEP_SEPARATE"]),
        C("basis", "enum", enum=["RULE", "HUMAN"]), C("rule", required=False), C("reviewer_role", required=False),
        C("evidence", required=False), C("decided_utc", "utc"), C("supersedes_decision_id", required=False)]},
    "syndication_groups": {"pk": "group_id", "fk": {}, "cols": [
        C("group_id"), C("cluster_ids", "list"), C("formed_by_decision_ids", "list")]},
}
APPEND_ONLY_TABLES = {"discovery_requests", "discovery_hits", "qc_states", "lang_qc", "near_dup_candidates",
                      "dedup_decisions", "retrieval_attempts"}

_SHA = re.compile(r"^[0-9a-f]{64}$")
_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


def header(table: str) -> list[str]:
    return [c["name"] for c in TABLES[table]["cols"]]


# ----------------------------------------------------------------------------- value checks
def check_value(col: dict, raw: str):
    """Return an error message or None. `raw` is the CSV string."""
    if raw is None or raw == "":
        return f"{col['name']}: required value missing" if col["required"] else None
    t = col["type"]
    try:
        if t == "int":
            int(raw)
        elif t == "float":
            float(raw)
        elif t == "bool":
            if raw not in ("true", "false"):
                return f"{col['name']}: bool must be 'true' or 'false', got {raw!r}"
        elif t == "utc":
            if not _UTC.match(raw):
                return f"{col['name']}: not ISO-8601 UTC 'YYYY-MM-DDTHH:MM:SSZ': {raw!r}"
            datetime.strptime(raw[:19], "%Y-%m-%dT%H:%M:%S")
        elif t == "sha256":
            if not _SHA.match(raw):
                return f"{col['name']}: not a lowercase 64-hex sha256"
        elif t == "enum":
            if raw not in col["enum"]:
                return f"{col['name']}: {raw!r} not in enum"
        elif t == "list":
            v = json.loads(raw)
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                return f"{col['name']}: must be a JSON list of strings"
        elif t == "json":
            json.loads(raw)
    except (ValueError, json.JSONDecodeError):
        return f"{col['name']}: cannot parse {raw!r} as {t}"
    return None


def to_csv_value(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return json.dumps(list(v), ensure_ascii=False)
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    return str(v)


# ----------------------------------------------------------------------------- append-only writer
def append_rows(path: str, table: str, rows: list[dict]) -> int:
    """Validate rows, then append them. Never rewrites existing content.

    New file: created exclusively ('x') with the header. Existing file: its header must match exactly.
    All rows are validated before any byte is written (all-or-nothing). Returns rows written.
    """
    spec = TABLES[table]
    cols = header(table)
    encoded = []
    for i, r in enumerate(rows):
        extra = set(r) - set(cols)
        if extra:
            raise ValueError(f"row {i}: unknown columns {sorted(extra)}")
        rec = {c: to_csv_value(r.get(c)) for c in cols}
        errs = [e for c in spec["cols"] if (e := check_value(c, rec[c["name"]]))]
        if errs:
            raise ValueError(f"row {i}: {errs}")
        encoded.append(rec)
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            existing = next(csv.reader(f), None)
        if existing != cols:
            raise ValueError(f"{path}: existing header does not match schema {table}")
        mode = "a"
    else:
        mode = "x"
    with open(path, mode, newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        if mode == "x":
            w.writeheader()
        w.writerows(encoded)
    return len(encoded)


# ----------------------------------------------------------------------------- validator
def read_table(path: str):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def _validate_qc_chain(rows, errors):
    """QC state machine per article, in file (append) order."""
    by_id = {}
    current: dict[str, list[dict]] = {}  # article -> stack of effective rows
    for n, r in enumerate(rows, start=2):
        rid, art, st = r["qc_row_id"], r["article_id"], r["state"]
        if st in STATES_REQUIRING_REASON and not r["reason_code"]:
            errors.append(f"qc_states line {n}: state {st} requires a reason_code")
        for fl in json.loads(r["flags"] or "[]"):
            if fl not in QC_FLAGS:
                errors.append(f"qc_states line {n}: unknown flag {fl!r}")
        if r["decided_by"] == "HUMAN" and not r["reviewer_role"]:
            errors.append(f"qc_states line {n}: HUMAN decision without reviewer_role")
        stack = current.setdefault(art, [])
        sup = r["supersedes_qc_row_id"]
        if sup:
            if not r["note"]:
                errors.append(f"qc_states line {n}: superseding row needs a note giving the reason")
            if sup not in by_id or by_id[sup]["article_id"] != art:
                errors.append(f"qc_states line {n}: supersedes unknown/foreign row {sup!r}")
            elif not stack or stack[-1]["qc_row_id"] != sup:
                errors.append(f"qc_states line {n}: may only supersede the article's current row")
            else:
                # QC protocol §16: "any state may be superseded with a reason". A superseding row (append-only,
                # mandatory note, current row only) may therefore set any valid state; the superseded row stays in
                # the file as history. Forward transitions after the correction are validated normally.
                # (Aligned 2026-11-24, researcher decision Command 7; previously restricted to legal transitions.)
                stack.pop()
                prev = stack[-1]["state"] if stack else None
                if prev is None and st != "DISCOVERED":
                    errors.append(f"qc_states line {n}: first effective state must be DISCOVERED")
        else:
            prev = stack[-1]["state"] if stack else None
            if prev is None:
                if st != "DISCOVERED":
                    errors.append(f"qc_states line {n}: first state for {art} must be DISCOVERED, got {st}")
            elif st not in QC_TRANSITIONS.get(prev, set()):
                errors.append(f"qc_states line {n}: illegal transition {prev}->{st} for {art}")
        by_id[rid] = r
        stack.append(r)
    return {a: (s[-1]["state"] if s else None) for a, s in current.items()}


def _validate_dedup(tables, errors):
    pairs = {r["pair_id"]: r for r in tables.get("near_dup_candidates", [])}
    seen = {}
    superseded = set()
    for n, d in enumerate(tables.get("dedup_decisions", []), start=2):
        sup = d["supersedes_decision_id"]
        if sup:
            if sup not in seen:
                errors.append(f"dedup_decisions line {n}: supersedes unknown/later decision {sup!r}")
            elif seen[sup]["pair_id"] != d["pair_id"]:
                errors.append(f"dedup_decisions line {n}: supersedes a decision on a different pair")
            superseded.add(sup)
        if d["basis"] == "HUMAN" and not d["reviewer_role"]:
            errors.append(f"dedup_decisions line {n}: HUMAN decision without reviewer_role")
        p = pairs.get(d["pair_id"])
        if p and d["decision"] == "MERGE_SYNDICATION" and d["basis"] == "RULE" \
                and p["pair_class"] not in ("EXACT_DUPLICATE", "NEAR_DUPLICATE_PROPOSED"):
            errors.append(f"dedup_decisions line {n}: RULE merge on a {p['pair_class']} pair needs HUMAN basis")
        seen[d["dedup_decision_id"]] = d
    per_pair = {}
    for did, d in seen.items():
        if did not in superseded:
            per_pair.setdefault(d["pair_id"], []).append(did)
    for pid, ds in per_pair.items():
        if len(ds) > 1:
            errors.append(f"dedup_decisions: pair {pid} has {len(ds)} current decisions {ds}")


def validate_dir(table_dir: str) -> dict:
    errors, warnings, counts = [], [], {}
    tables: dict[str, list[dict]] = {}
    for t in TABLES:
        p = os.path.join(table_dir, f"{t}.csv")
        if not os.path.exists(p):
            continue
        fields, rows = read_table(p)
        counts[t] = len(rows)
        if fields != header(t):
            errors.append(f"{t}: header mismatch; expected {header(t)}, got {fields}")
            continue
        pk = TABLES[t]["pk"]
        seen = set()
        for n, r in enumerate(rows, start=2):
            for c in TABLES[t]["cols"]:
                e = check_value(c, r[c["name"]])
                if e:
                    errors.append(f"{t} line {n}: {e}")
            if r[pk] in seen:
                errors.append(f"{t} line {n}: duplicate primary key {r[pk]!r}")
            seen.add(r[pk])
        tables[t] = rows
    for t, rows in tables.items():
        for col, target in TABLES[t]["fk"].items():
            if target not in tables:
                if rows:
                    warnings.append(f"{t}.{col}: FK target table {target} absent; not checked")
                continue
            keys = {r[TABLES[target]["pk"]] for r in tables[target]}
            for n, r in enumerate(rows, start=2):
                if r[col] and r[col] not in keys:
                    errors.append(f"{t} line {n}: FK {col}={r[col]!r} not in {target}")
    if "articles" in tables:
        try:
            from v2_ids import article_id as _aid, canonicalize_url
            for n, r in enumerate(tables["articles"], start=2):
                if canonicalize_url(r["url_canonical"]) != r["url_canonical"]:
                    errors.append(f"articles line {n}: url_canonical is not in canonical form")
                elif _aid(r["url_canonical"]) != r["article_id"]:
                    errors.append(f"articles line {n}: article_id does not match url_canonical")
        except ValueError as e:
            errors.append(f"articles: {e}")
    current_states = _validate_qc_chain(tables["qc_states"], errors) if "qc_states" in tables else {}
    _validate_dedup(tables, errors)
    return {"schema_version": SCHEMA_VERSION, "table_dir": os.path.abspath(table_dir), "row_counts": counts,
            "n_errors": len(errors), "errors": errors, "warnings": warnings,
            "derived_current_qc_state": current_states, "valid": not errors}


def main(argv):
    if len(argv) != 3 or argv[1] != "validate":
        print("usage: python -I -B v2_schema.py validate <table_dir>", file=sys.stderr)
        return 2
    rep = validate_dir(argv[2])
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return 0 if rep["valid"] else 1


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main(sys.argv))
