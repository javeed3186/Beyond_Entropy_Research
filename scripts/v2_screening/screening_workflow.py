"""Local, append-only manual article relevance screening workflow for Beyond Entropy V2."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import threading
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TABLES = ROOT / "data" / "processed" / "v2_phase1_collection_20261124" / "tables"
DEFAULT_EVENTS = ROOT / "event_list.csv"
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "v2_phase1_screening"
APP_HTML = Path(__file__).with_name("index.html")
DECISIONS = ("RELEVANT", "NOT_RELEVANT", "UNCERTAIN")
# Screening protocol SP-v1 (DRAFT, researcher decisions D-A..D-G, Command 9, 2026-11-25; not frozen).
PROTOCOL_VERSION = "SP-v1-DRAFT"
# Step 1 (article status) exclusion code, then step 2 (event relevance) exclusion codes. All are recorded with the
# decision NOT_RELEVANT ("not eligible as a relevant article"); the code distinguishes article status from relevance.
ARTICLE_STATUS_CODES = ("NOT_AN_ARTICLE",)
RELEVANCE_CODES = ("REL_OFF_EVENT", "REL_PASSING_MENTION", "REL_MULTI_STORY", "REL_PRE_EVENT")
REASON_CODES = ARTICLE_STATUS_CODES + RELEVANCE_CODES
DATASET_FIELDS = (
    "screening_id", "original_article_id", "event_id", "event_context", "headline", "news_outlet",
    "publication_date", "original_url", "article_text", "article_text_length_chars",
    "article_text_length_words", "retrieval_status", "language_status", "data_quality",
    "duplicate_information", "syndication_group", "article_update_information",
    "discovery_hit_ids",
)
# --- Eligibility and blinding (added 2026-11-24; see README "Eligibility and blinding") -------------------------
# Screening queue = QC protocol §18 Stage 2 population: records whose CURRENT QC state is RELEVANCE_PENDING, i.e.
# text retrieved (publisher or permitted archive), automated QC run, and not excluded by a logged automated rule
# (LANG_NON_ENGLISH, TYPE_PRESS_RELEASE, NOT_AN_ARTICLE) and not a teaser or text failure — and that have body text.
# Excluded records stay in the master registry and in screening_exclusion_audit.csv with their state and reason code.
SCREENING_ELIGIBLE_STATES = ("RELEVANCE_PENDING",)
ELIGIBILITY_RULE = ("current QC state in {RELEVANCE_PENDING} (QC protocol §16 state machine; §18 Stage 1 passed) "
                    "and non-empty article body text")
# Fields the screener may see. Everything else (outlet, domain, URL, dates, retrieval provenance, language score,
# QC/duplicate metadata, discovery IDs, original article ID) is kept only in screening_master.csv.
BLIND_FIELDS = (
    "screening_id", "event_id", "event_context", "headline", "article_text", "article_text_length_chars",
    "article_text_length_words",
)
FORBIDDEN_BLIND_FIELDS = (
    "original_article_id", "news_outlet", "original_url", "publication_date", "retrieval_status",
    "language_status", "data_quality", "duplicate_information", "syndication_group", "article_update_information",
    "discovery_hit_ids", "qc_state", "qc_reason_code", "text_source_method", "text_capture_id",
    "text_snapshot_id", "text_body_norm_sha256", "eligibility_status", "eligibility_reason",
)
MASTER_FIELDS = DATASET_FIELDS + (
    "qc_state", "qc_reason_code", "text_source_method", "text_capture_id", "text_snapshot_id",
    "text_body_norm_sha256", "eligibility_status", "eligibility_reason",
)
EXCLUSION_FIELDS = (
    "screening_id", "original_article_id", "event_id", "qc_state", "qc_reason_code", "eligibility_reason",
    "retrieval_status", "text_source_method",
)
DECISION_FIELDS = (
    "screening_id", "article_id", "event_id", "relevance_decision", "reason_code", "notes",
    "reviewer", "screened_at", "audit_id",
)
AUDIT_FIELDS = (
    "audit_id", "screening_id", "article_id", "event_id", "previous_decision",
    "previous_reason_code", "previous_notes", "decision", "reason_code", "notes",
    "reviewer", "decided_utc", "supersedes_audit_id",
)
RESEARCH_FIELDS = (
    "decision_id", "article_id", "event_id", "rule_id", "rule_version", "decision", "reason",
    "decided_by", "reviewer_role", "decided_utc", "supersedes_decision_id",
)

CRITERIA_NOTICE = (
    "Protocol status: screening protocol SP-v1 is a DRAFT prepared from the researcher's decisions D-A..D-G "
    "(2026-11-25). It is NOT FROZEN; scope cards await researcher review. Do not record final screening "
    "decisions until SP-v1 is approved and frozen. Full text: scripts/v2_screening/protocol/SP-v1/."
)
RELEVANCE_GUIDE = (
    ("STEP 1 Article status", "Is this a news article? Yes if the text contains substantive news content (a "
     "reported event, development, fact, response, consequence or claim). Length never decides. Headline-only "
     "text, navigation, script/bot walls, sign-up or contact-for-full pages, link lists, captions without "
     "reporting -> NOT_RELEVANT + NOT_AN_ARTICLE."),
    ("REL-1 (decides)", "RELEVANT if the article's substantive subject is the target event or a substantive "
     "consequence, response, development or impact explicitly connected to it, within the event window. The "
     "event need NOT appear in the headline or opening paragraph."),
    ("REL-2 (aid only)", "An event mention in the headline or lead is evidence that helps you find the subject. "
     "Its absence means 'read the full text', never 'exclude'. REL-2 never overrides REL-1."),
    ("Pre-event", "Central subject is a prediction or an outcome that has not yet happened -> REL_PRE_EVENT. "
     "Post-event reporting about implications, response or recovery is NOT pre-event."),
    ("Roundups", "Target event is one item among separately developed stories -> REL_MULTI_STORY."),
    ("Passing mention", "Event mentioned incidentally or briefly, not substantively covered -> "
     "REL_PASSING_MENTION. Other subject, link to the event absent or unclear -> REL_OFF_EVENT."),
    ("REL-5", "Keyword matches and discovery queries never establish relevance."),
    ("Ambiguity", "If you cannot decide after reading the full text: UNCERTAIN, with a note."),
)

_STORE_LOCK = threading.RLock()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, start=1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path} line {line_no}: invalid JSON: {exc}") from exc
    return rows


def write_csv_atomic(path: Path, fields: tuple[str, ...], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def write_json_atomic(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def _json_value(raw: str | None, fallback):
    if not raw:
        return fallback
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return fallback


def _event_registry(path: Path) -> dict[str, dict]:
    rows = read_csv(path)
    result = {}
    for row in rows:
        event_id = row.get("event_id", "").strip()
        if not event_id:
            continue
        result[event_id] = row
    return result


def build_candidates(tables_dir: Path, event_register: Path) -> tuple[list[dict], list[dict]]:
    required = ("discovery_hits.csv", "discovery_requests.csv", "query_specs.csv")
    missing = [name for name in required if not (tables_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing collection table(s): {', '.join(missing)} in {tables_dir}")

    events = _event_registry(event_register)
    requests = {r["request_id"]: r for r in read_csv(tables_dir / "discovery_requests.csv")}
    specs = {r["query_spec_id"]: r for r in read_csv(tables_dir / "query_specs.csv")}
    hits = read_csv(tables_dir / "discovery_hits.csv")

    article_rows = {}
    if (tables_dir / "articles.csv").exists():
        article_rows = {r["article_id"]: r for r in read_csv(tables_dir / "articles.csv")}

    snapshots = {}
    snapshot_path = tables_dir.parent / "text_snapshots.jsonl"
    for snap in read_jsonl(snapshot_path):
        aid = str(snap.get("article_id", ""))
        prior = snapshots.get(aid)
        if prior is None or str(snap.get("created_utc", "")) >= str(prior.get("created_utc", "")):
            snapshots[aid] = snap

    attempts = defaultdict(list)
    attempt_path = tables_dir / "retrieval_attempts.csv"
    if attempt_path.exists():
        for row in read_csv(attempt_path):
            attempts[row.get("article_id", "")].append(row)

    language = {}
    lang_path = tables_dir / "lang_qc.csv"
    if lang_path.exists():
        for row in read_csv(lang_path):
            language[row.get("article_id", "")] = row

    qc = defaultdict(list)
    qc_path = tables_dir / "qc_states.csv"
    if qc_path.exists():
        for row in read_csv(qc_path):
            qc[row.get("article_id", "")].append(row)

    grouped = defaultdict(list)
    for hit in hits:
        request = requests.get(hit.get("request_id", ""), {})
        spec = specs.get(request.get("query_spec_id", ""), {})
        event_id = spec.get("event_id", "")
        article_id = hit.get("article_id", "").strip()
        hit_id = hit.get("hit_id", "").strip()
        if not event_id or event_id not in events:
            # Keep malformed/unmapped collection rows visible for validation rather than dropping them.
            event_id = event_id or "EVENT_UNRESOLVED"
        key_article = article_id if article_id and article_id != "UNCANONICALISABLE" else f"UNRESOLVED:{hit_id}"
        grouped[(event_id, key_article)].append(hit)

    results = []
    hit_dupes = Counter()
    for (event_id, key_article), grouped_hits in sorted(grouped.items()):
        grouped_hits.sort(key=lambda row: row.get("hit_id", ""))
        primary = grouped_hits[0]
        hit_ids = [r.get("hit_id", "") for r in grouped_hits if r.get("hit_id")]
        article_id = primary.get("article_id", "").strip()
        if article_id == "UNCANONICALISABLE":
            article_id = ""
        stable_key = article_id or (hit_ids[0] if hit_ids else key_article)
        screening_id = "SCR-" + event_id + "-" + hashlib.sha256(stable_key.encode("utf-8")).hexdigest()[:12]

        article = article_rows.get(article_id, {})
        snapshot = snapshots.get(article_id, {})
        article_text = snapshot.get("body") or ""
        headline = snapshot.get("headline") or primary.get("title_discovered") or ""
        urls_seen = _json_value(article.get("urls_seen"), [])
        original_url = primary.get("url_raw") or (urls_seen[0] if urls_seen else article.get("url_canonical", ""))
        outlet = primary.get("domain_discovered") or article.get("outlet_id", "")
        pubdate = article.get("pubdate_best_utc") or primary.get("pubdate_discovered_utc", "")

        event = events.get(event_id, {})
        keywords = event.get("keywords", "")
        context_parts = [event.get("event_name", "")]
        if keywords:
            context_parts.append("Event keywords (context only): " + keywords)
        if event.get("notes"):
            context_parts.append("Event note: " + event["notes"])
        if event.get("anchor_date"):
            context_parts.append(
                f"Anchor/window: {event['anchor_date']} through anchor + 6 days inclusive "
                "(per unchanged event register)."
            )

        latest_attempt = sorted(attempts.get(article_id, []), key=lambda r: r.get("attempt_utc", ""))[-1:] 
        if latest_attempt:
            att = latest_attempt[0]
            retrieval_status = f"{att.get('outcome') or 'UNKNOWN'} ({att.get('method') or 'method unknown'})"
        else:
            retrieval_status = "NOT_YET_RETRIEVED"

        lang_row = language.get(article_id)
        lang_status = (lang_row.get("lang_qc_status") or lang_row.get("lang_detected") or "NOT_ASSESSED") \
            if lang_row else (f"DISCOVERY_TAG:{primary['lang_discovered']}" if primary.get("lang_discovered")
                              else "NOT_ASSESSED")
        qc_rows = qc.get(article_id, [])
        latest_qc = qc_rows[-1] if qc_rows else {}
        flags = _json_value(latest_qc.get("flags"), [])
        quality = "; ".join(flags) if flags else ("QC_STATE=" + latest_qc.get("state", "") if latest_qc else
                                                   "DISCOVERY_ONLY; QC_NOT_RUN")
        if not article_id:
            quality = (quality + "; " if quality else "") + "ARTICLE_ID_UNRESOLVED"

        if len(grouped_hits) > 1:
            duplicate_information = (
                f"{len(grouped_hits)} discovery hits share this article ID and event; "
                "all source hit IDs are retained. Text duplicate/syndication review not yet available."
            )
        else:
            duplicate_information = "Text duplicate/near-duplicate review not yet available."
        word_count = len(article_text.split()) if article_text else 0
        qc_state = latest_qc.get("state", "")
        qc_reason = latest_qc.get("reason_code", "")
        if qc_state in SCREENING_ELIGIBLE_STATES and article_text.strip():
            eligibility, why = "ELIGIBLE", ""
        elif qc_state in SCREENING_ELIGIBLE_STATES:
            eligibility, why = "EXCLUDED", "no article body text"
        else:
            eligibility = "EXCLUDED"
            why = f"QC state {qc_state or 'NONE (not yet processed)'}" + (f" / {qc_reason}" if qc_reason else "")
        results.append({
            "qc_state": qc_state,
            "qc_reason_code": qc_reason,
            "text_source_method": snapshot.get("source_method", ""),
            "text_capture_id": snapshot.get("capture_id", ""),
            "text_snapshot_id": snapshot.get("snapshot_id", ""),
            "text_body_norm_sha256": snapshot.get("body_norm_sha256", ""),
            "eligibility_status": eligibility,
            "eligibility_reason": why,
            "screening_id": screening_id,
            "original_article_id": article_id,
            "event_id": event_id,
            "event_context": " | ".join(part for part in context_parts if part),
            "headline": headline,
            "news_outlet": outlet,
            "publication_date": pubdate,
            "original_url": original_url,
            "article_text": article_text,
            "article_text_length_chars": len(article_text) if article_text else "",
            "article_text_length_words": word_count if article_text else "",
            "retrieval_status": retrieval_status,
            "language_status": lang_status,
            "data_quality": quality,
            "duplicate_information": duplicate_information,
            "syndication_group": "NOT_ASSESSED",
            "article_update_information": "NOT_AVAILABLE",
            "discovery_hit_ids": json.dumps(hit_ids, ensure_ascii=False),
        })
        hit_dupes[event_id] += len(grouped_hits)

    event_rows = []
    for event_id, row in sorted(events.items()):
        event_rows.append({
            "event_id": event_id,
            "event_name": row.get("event_name", ""),
            "category": row.get("category", ""),
            "anchor_date": row.get("anchor_date", ""),
            "window_rule": "anchor date through anchor + 6 days inclusive",
            "keywords": row.get("keywords", ""),
            "notes": row.get("notes", ""),
        })
    return results, event_rows


def _safe_write_dataset(out_dir: Path, candidates: list[dict], events: list[dict], refresh: bool,
                        source_hashes: dict[str, str] | None = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / "screening_dataset.csv", out_dir / "screening_dataset.json",
             out_dir / "events.json", out_dir / "decision_template.csv", out_dir / "article_screening.xlsx",
             out_dir / "screening_master.csv", out_dir / "screening_exclusion_audit.csv"]
    existing = [p for p in paths if p.exists()]
    if existing and not refresh:
        raise FileExistsError("Derived screening outputs already exist; use --refresh to rebuild them. "
                              "Decision audit/current files are never replaced.")

    eligible = [row for row in candidates if row.get("eligibility_status") == "ELIGIBLE"]
    excluded = [row for row in candidates if row.get("eligibility_status") != "ELIGIBLE"]
    blind = [{field: row.get(field, "") for field in BLIND_FIELDS} for row in eligible]
    # master (identifiers + provenance; never served) and exclusion audit (every non-queued record with a reason)
    write_csv_atomic(out_dir / "screening_master.csv", MASTER_FIELDS, eligible)
    write_csv_atomic(out_dir / "screening_exclusion_audit.csv", EXCLUSION_FIELDS, excluded)
    # blinded screener-facing files
    write_csv_atomic(out_dir / "screening_dataset.csv", BLIND_FIELDS, blind)
    write_json_atomic(out_dir / "screening_dataset.json", blind)
    write_json_atomic(out_dir / "events.json", events)
    template = [{
        "screening_id": row["screening_id"],
        "event_id": row["event_id"],
        "relevance_decision": "",
        "reason_code": "",
        "notes": "",
        "reviewer": "",
    } for row in blind]
    write_csv_atomic(out_dir / "decision_template.csv",
                     ("screening_id", "event_id", "relevance_decision", "reason_code", "notes", "reviewer"),
                     template)
    build_workbook(out_dir / "article_screening.xlsx", blind, events)
    exclusion_counts = Counter(row.get("eligibility_reason", "") for row in excluded)
    manifest = {
        "generated_utc": utc_now(),
        "registry_article_event_rows": len(candidates),
        "candidate_count": len(blind),
        "excluded_count": len(excluded),
        "eligibility_rule": ELIGIBILITY_RULE,
        "exclusions_by_reason": dict(sorted(exclusion_counts.items())),
        "eligible_by_event": dict(sorted(Counter(row["event_id"] for row in blind).items())),
        "eligible_by_text_source": dict(sorted(Counter(row.get("text_source_method", "") for row in eligible).items())),
        "source_discovery_hit_count": sum(len(_json_value(row.get("discovery_hit_ids"), []))
                                          for row in candidates),
        "event_count": len(events),
        "source_tables": ["discovery_hits.csv", "discovery_requests.csv", "query_specs.csv", "articles.csv",
                          "retrieval_attempts.csv", "lang_qc.csv", "qc_states.csv", "text_snapshots.jsonl"],
        "source_sha256": source_hashes or {},
        "blinded_fields_served": list(BLIND_FIELDS),
        "fields_hidden_from_screener": list(FORBIDDEN_BLIND_FIELDS),
        "article_text_available": sum(bool(r["article_text"]) for r in blind),
        "model_or_downstream_fields_included": False,
        "output_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
    }
    write_json_atomic(out_dir / "screening_build_manifest.json", manifest)


def build_workbook(path: Path, candidates: list[dict], events: list[dict]) -> None:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.worksheet.datavalidation import DataValidation
        from openpyxl.worksheet.table import Table, TableStyleInfo
    except ImportError as exc:
        raise RuntimeError("Workbook generation requires openpyxl; use the local interface without it, "
                           "or install the project workbook dependency in your environment.") from exc

    wb = Workbook()
    guide = wb.active
    guide.title = "Start Here"
    guide_rows = [
        ("Beyond Entropy V2 — Article Relevance Screening", ""),
        ("Protocol status", CRITERIA_NOTICE),
        ("Use", "Screen every article–event candidate individually. This workbook is a review surface; the local "
                "interface is the authoritative audit-logged decision entry method."),
        ("RELEVANT", "The event is the article's main subject under the event definition and guide."),
        ("NOT_RELEVANT", "Use an existing protocol relevance reason code; do not infer from a keyword alone."),
        ("UNCERTAIN", "Leave unresolved until the researcher personally reviews and changes it. Add a note if useful."),
        ("No article text yet", "A non-UNCERTAIN decision requires article body text. Current discovered records "
                                "have not yet been retrieved; do not decide from headline alone."),
        ("Decision codes", "NOT_RELEVANT requires one code: " + " / ".join(REASON_CODES) + ". NOT_AN_ARTICLE "
                           "is the article-status code (step 1); the REL_ codes are relevance codes (step 2). "
                           "Leave the code blank for RELEVANT or UNCERTAIN."),
        ("Independence", "This interface excludes model predictions, ground-truth labels, entropy scores, "
                         "experimental results, and downstream analysis outputs."),
        ("Preservation", "Original collection files are read-only inputs. Decisions are stored separately and "
                         "updates are append-only in decision_audit.jsonl."),
        ("Candidates", len(candidates)),
        ("Articles with text", sum(bool(r["article_text"]) for r in candidates)),
        ("Workflow", "See scripts/v2_screening/README.md for start, save, audit, validation, progress, and export."),
    ]
    for row in guide_rows:
        guide.append(list(row))
    guide.column_dimensions["A"].width = 28
    guide.column_dimensions["B"].width = 110
    for row in guide.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    guide["A1"].font = Font(bold=True, size=16)
    guide["B2"].fill = PatternFill("solid", fgColor="FFF2CC")
    guide.freeze_panes = "A2"

    event_sheet = wb.create_sheet("Event Guide")
    event_headers = list(events[0].keys()) if events else [
        "event_id", "event_name", "category", "anchor_date", "window_rule", "keywords", "notes"
    ]
    event_sheet.append(event_headers)
    for row in events:
        event_sheet.append([row.get(key, "") for key in event_headers])
    _format_table(event_sheet, len(events) + 1, len(event_headers), Table, TableStyleInfo, "Events")

    article_sheet = wb.create_sheet("Articles")
    display_fields = [field for field in BLIND_FIELDS if field != "article_text"]
    display_fields.insert(display_fields.index("article_text_length_chars"), "article_text_preview")
    display_fields += ["relevance_decision", "reason_code", "notes", "reviewer", "screened_at"]
    article_sheet.append(display_fields)
    for row in candidates:
        values = {**row, "article_text_preview": row["article_text"][:5000] +
                  ("\n[Preview truncated; use local interface for full text.]" if len(row["article_text"]) > 5000 else ""),
                  "relevance_decision": "", "reason_code": "", "notes": "", "reviewer": "", "screened_at": ""}
        article_sheet.append([values.get(field, "") for field in display_fields])
    _format_table(article_sheet, len(candidates) + 1, len(display_fields), Table, TableStyleInfo, "ScreeningArticles")
    article_sheet.freeze_panes = "A2"
    article_sheet.row_dimensions[1].height = 36
    widths = {
        "screening_id": 28, "original_article_id": 24, "event_id": 12, "event_context": 68,
        "headline": 60, "news_outlet": 24, "publication_date": 23, "original_url": 48,
        "article_text_preview": 72, "article_text_length_chars": 14, "article_text_length_words": 14,
        "retrieval_status": 24, "language_status": 22, "data_quality": 40,
        "duplicate_information": 52, "syndication_group": 24, "article_update_information": 26,
        "discovery_hit_ids": 36, "relevance_decision": 22, "reason_code": 26, "notes": 45,
        "reviewer": 22, "screened_at": 25,
    }
    for index, name in enumerate(display_fields, start=1):
        article_sheet.column_dimensions[article_sheet.cell(1, index).column_letter].width = widths.get(name, 22)
    # no URL column: the workbook is blinded (outlet, URL and dates are kept only in screening_master.csv)
    decision_col = display_fields.index("relevance_decision") + 1
    reason_col = display_fields.index("reason_code") + 1
    dv_decision = DataValidation(type="list", formula1='"RELEVANT,NOT_RELEVANT,UNCERTAIN"',
                                 allow_blank=True)
    dv_reason = DataValidation(type="list", formula1='"' + ",".join(REASON_CODES) + '"', allow_blank=True)
    article_sheet.add_data_validation(dv_decision)
    article_sheet.add_data_validation(dv_reason)
    if candidates:
        dv_decision.add(f"{article_sheet.cell(2, decision_col).coordinate}:"
                        f"{article_sheet.cell(len(candidates) + 1, decision_col).coordinate}")
        dv_reason.add(f"{article_sheet.cell(2, reason_col).coordinate}:"
                      f"{article_sheet.cell(len(candidates) + 1, reason_col).coordinate}")
    article_sheet.auto_filter.ref = article_sheet.dimensions

    progress = wb.create_sheet("Progress")
    progress.append(["Event ID", "Event", "Candidates", "RELEVANT", "NOT_RELEVANT", "UNCERTAIN",
                     "Screened", "Remaining", "Completion", "Status"])
    by_event = Counter(row["event_id"] for row in candidates)
    for event in events:
        progress.append([event["event_id"], event["event_name"], by_event[event["event_id"]],
                         0, 0, 0, 0, by_event[event["event_id"]], 0, ""])
    progress.append(["TOTAL", "", len(candidates), 0, 0, 0, 0, len(candidates), 0])
    article_event_col = display_fields.index("event_id") + 1
    article_decision_col = display_fields.index("relevance_decision") + 1
    event_letter = article_sheet.cell(1, article_event_col).column_letter
    decision_letter = article_sheet.cell(1, article_decision_col).column_letter
    article_last = max(2, len(candidates) + 1)
    for row_index in range(2, len(events) + 2):
        progress.cell(row_index, 4, f'=COUNTIFS(Articles!${event_letter}$2:${event_letter}${article_last},A{row_index},'
                                    f'Articles!${decision_letter}$2:${decision_letter}${article_last},D$1)')
        progress.cell(row_index, 5, f'=COUNTIFS(Articles!${event_letter}$2:${event_letter}${article_last},A{row_index},'
                                    f'Articles!${decision_letter}$2:${decision_letter}${article_last},E$1)')
        progress.cell(row_index, 6, f'=COUNTIFS(Articles!${event_letter}$2:${event_letter}${article_last},A{row_index},'
                                    f'Articles!${decision_letter}$2:${decision_letter}${article_last},F$1)')
        progress.cell(row_index, 7, f"=SUM(D{row_index}:F{row_index})")
        progress.cell(row_index, 8, f"=MAX(0,C{row_index}-G{row_index})")
        progress.cell(row_index, 9, f'=IF(C{row_index}=0,0,G{row_index}/C{row_index})')
        progress.cell(row_index, 10, f'=IF(C{row_index}=0,"NO_CANDIDATES",'
                                      f'IF(G{row_index}=C{row_index},"COMPLETE",'
                                      f'IF(G{row_index}=0,"NOT_STARTED","IN_PROGRESS")))')
        progress.cell(row_index, 9).number_format = "0.0%"
    total_row = len(events) + 2
    for col in range(3, 9):
        letter = progress.cell(1, col).column_letter
        progress.cell(total_row, col, f"=SUM({letter}2:{letter}{total_row - 1})")
    progress.cell(total_row, 9, f'=IF(C{total_row}=0,0,G{total_row}/C{total_row})')
    progress.cell(total_row, 9).number_format = "0.0%"
    progress.cell(total_row, 10, f'=IF(C{total_row}=0,"NO_CANDIDATES",'
                                  f'IF(G{total_row}=C{total_row},"COMPLETE",'
                                  f'IF(G{total_row}=0,"NOT_STARTED","IN_PROGRESS")))')
    _format_table(progress, len(events) + 2, 10, Table, TableStyleInfo, "Progress")
    for column, width in enumerate((14, 58, 14, 14, 18, 14, 14, 14, 16, 20), start=1):
        progress.column_dimensions[progress.cell(1, column).column_letter].width = width
    wb.save(path)


def _format_table(ws, last_row, last_column, Table, TableStyleInfo, table_name):
    if last_row < 2:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        return
    ref = f"A1:{ws.cell(last_row, last_column).coordinate}"
    table = Table(displayName=table_name, ref=ref)
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False,
                                          showLastColumn=False, showRowStripes=True, showColumnStripes=False)
    ws.add_table(table)
    ws.freeze_panes = "A2"


def load_candidates(work_dir: Path) -> list[dict]:
    path = work_dir / "screening_dataset.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError(f"{path}: expected a JSON list")
    return rows


def load_events(work_dir: Path) -> list[dict]:
    path = work_dir / "events.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_master(work_dir: Path) -> dict[str, dict]:
    """Identifier/provenance rows keyed by screening_id (never served to the screener)."""
    path = work_dir / "screening_master.csv"
    return {row["screening_id"]: row for row in read_csv(path)} if path.exists() else {}


def _article_id(work_dir: Path, candidate: dict, master: dict | None = None) -> str:
    if candidate.get("original_article_id"):
        return candidate["original_article_id"]
    master = load_master(work_dir) if master is None else master
    return master.get(candidate.get("screening_id", ""), {}).get("original_article_id", "")


def blind_row(row: dict) -> dict:
    return {key: value for key, value in row.items() if key not in FORBIDDEN_BLIND_FIELDS}


def current_decisions(work_dir: Path) -> dict[str, dict]:
    current = {}
    for row in read_jsonl(work_dir / "decision_audit.jsonl"):
        current[row["screening_id"]] = row
    return current


def _validate_submission(candidate: dict, decision: str, reason_code: str, notes: str) -> None:
    if decision not in DECISIONS:
        raise ValueError(f"Invalid decision {decision!r}; choose one of {DECISIONS}")
    if reason_code and reason_code not in REASON_CODES:
        raise ValueError(f"Invalid reason code {reason_code!r}; allowed: {REASON_CODES}")
    if decision == "NOT_RELEVANT" and not reason_code:
        raise ValueError("NOT_RELEVANT requires an existing relevance reason code "
                         "(SP-v1: NOT_AN_ARTICLE or a REL_ code)")
    if decision != "NOT_RELEVANT" and reason_code:
        raise ValueError("SP-v1 defines exclusion reason codes only; leave reason_code blank "
                         "for RELEVANT or UNCERTAIN")
    if decision != "UNCERTAIN" and not candidate.get("article_text", "").strip():
        raise ValueError("A RELEVANT/NOT_RELEVANT decision requires retrieved article body text; "
                         "use UNCERTAIN until the full text is personally reviewed")
    if decision == "UNCERTAIN" and reason_code:
        raise ValueError("No protocol reason code is defined for UNCERTAIN; leave it blank and use notes if needed")
    if len(notes) > 10000:
        raise ValueError("Notes exceed 10,000 characters")


def append_decision(work_dir: Path, candidate: dict, decision: str, reason_code: str = "",
                    notes: str = "", reviewer: str = "reviewer") -> dict:
    if not reviewer.strip():
        raise ValueError("Reviewer is required")
    notes = notes.strip()
    reason_code = reason_code.strip()
    _validate_submission(candidate, decision, reason_code, notes)
    work_dir.mkdir(parents=True, exist_ok=True)
    with _STORE_LOCK:
        current = current_decisions(work_dir)
        previous = current.get(candidate["screening_id"], {})
        if previous and (previous.get("decision"), previous.get("reason_code", ""),
                         previous.get("notes", ""), previous.get("reviewer", "")) == (
                decision, reason_code, notes, reviewer.strip()):
            return {"status": "UNCHANGED", "current": previous}
        row = {
            "audit_id": str(uuid.uuid4()),
            "screening_id": candidate["screening_id"],
            "article_id": _article_id(work_dir, candidate),
            "event_id": candidate.get("event_id", ""),
            "previous_decision": previous.get("decision", ""),
            "previous_reason_code": previous.get("reason_code", ""),
            "previous_notes": previous.get("notes", ""),
            "decision": decision,
            "reason_code": reason_code,
            "notes": notes,
            "reviewer": reviewer.strip(),
            "decided_utc": utc_now(),
            "supersedes_audit_id": previous.get("audit_id", ""),
        }
        log_path = work_dir / "decision_audit.jsonl"
        with log_path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        refresh_current_table(work_dir)
        return {"status": "SAVED", "current": row}


def refresh_current_table(work_dir: Path) -> list[dict]:
    latest = current_decisions(work_dir)
    rows = []
    for screening_id, row in sorted(latest.items()):
        rows.append({
            "screening_id": screening_id,
            "article_id": row.get("article_id", ""),
            "event_id": row.get("event_id", ""),
            "relevance_decision": row.get("decision", ""),
            "reason_code": row.get("reason_code", ""),
            "notes": row.get("notes", ""),
            "reviewer": row.get("reviewer", ""),
            "screened_at": row.get("decided_utc", ""),
            "audit_id": row.get("audit_id", ""),
        })
    write_csv_atomic(work_dir / "decisions_current.csv", DECISION_FIELDS, rows)
    return rows


def validate_workflow(work_dir: Path) -> dict:
    candidates = load_candidates(work_dir)
    events = load_events(work_dir)
    decisions = current_decisions(work_dir)
    master = load_master(work_dir)
    errors, warnings = [], []
    screening_ids = Counter(row.get("screening_id", "") for row in candidates)
    article_event_ids = Counter((_article_id(work_dir, row, master), row.get("event_id", "")) for row in candidates)
    for screen_id, n in screening_ids.items():
        if not screen_id:
            errors.append("candidate has missing screening_id")
        elif n > 1:
            errors.append(f"duplicate screening_id {screen_id!r} ({n} rows)")
    for row in candidates:
        if not _article_id(work_dir, row, master):
            errors.append(f"{row.get('screening_id')}: missing required original_article_id (dataset or master)")
        if not row.get("event_id"):
            errors.append(f"{row.get('screening_id')}: missing required event_id")
        if not row.get("headline"):
            warnings.append(f"{row.get('screening_id')}: missing headline")
    # blinding and eligibility checks (packaged datasets have a screening_master.csv)
    exposed = sorted({field for row in candidates for field in row if field in FORBIDDEN_BLIND_FIELDS})
    if master:
        if exposed:
            errors.append("blinded dataset exposes hidden field(s): " + ", ".join(exposed))
        for row in candidates:
            m = master.get(row.get("screening_id", ""))
            if m is None:
                errors.append(f"{row.get('screening_id')}: not in screening_master.csv")
            elif m.get("eligibility_status") != "ELIGIBLE":
                errors.append(f"{row.get('screening_id')}: queued but not ELIGIBLE ({m.get('eligibility_reason')})")
        excl_path = work_dir / "screening_exclusion_audit.csv"
        if excl_path.exists():
            excluded_ids = {r["screening_id"] for r in read_csv(excl_path)}
            leaked = excluded_ids & set(screening_ids)
            if leaked:
                errors.append(f"{len(leaked)} excluded record(s) present in the screening queue")
    elif exposed:
        warnings.append("dataset is not a blinded package (no screening_master.csv); exposes: " + ", ".join(exposed))
    for (article_id, event_id), n in article_event_ids.items():
        if article_id and n > 1:
            errors.append(f"duplicate article_id/event_id {article_id!r}/{event_id!r} ({n} rows)")

    known = {row["screening_id"]: row for row in candidates if row.get("screening_id")}
    audit_latest = {}
    seen_audit_ids = set()
    for line_no, row in enumerate(read_jsonl(work_dir / "decision_audit.jsonl"), start=1):
        audit_id = row.get("audit_id", "")
        screening_id = row.get("screening_id", "")
        if not audit_id or audit_id in seen_audit_ids:
            errors.append(f"decision_audit.jsonl line {line_no}: missing or duplicate audit_id {audit_id!r}")
        seen_audit_ids.add(audit_id)
        if screening_id not in known:
            errors.append(f"decision_audit.jsonl line {line_no}: unknown screening_id {screening_id!r}")
            continue
        previous = audit_latest.get(screening_id, {})
        if row.get("previous_decision", "") != previous.get("decision", ""):
            errors.append(f"decision_audit.jsonl line {line_no}: previous_decision does not match audit history")
        if row.get("previous_reason_code", "") != previous.get("reason_code", ""):
            errors.append(f"decision_audit.jsonl line {line_no}: previous_reason_code does not match audit history")
        if row.get("previous_notes", "") != previous.get("notes", ""):
            errors.append(f"decision_audit.jsonl line {line_no}: previous_notes does not match audit history")
        if row.get("supersedes_audit_id", "") != previous.get("audit_id", ""):
            errors.append(f"decision_audit.jsonl line {line_no}: invalid supersedes_audit_id")
        try:
            _validate_submission(known[screening_id], row.get("decision", ""),
                                 row.get("reason_code", ""), row.get("notes", ""))
        except ValueError as exc:
            errors.append(f"decision_audit.jsonl line {line_no}: {exc}")
        if not row.get("reviewer") or not row.get("decided_utc"):
            errors.append(f"decision_audit.jsonl line {line_no}: missing reviewer or timestamp")
        audit_latest[screening_id] = row

    for screening_id, decision in decisions.items():
        if screening_id not in known:
            errors.append(f"decision references unknown screening_id {screening_id!r}")
            continue
        try:
            _validate_submission(known[screening_id], decision.get("decision", ""),
                                 decision.get("reason_code", ""), decision.get("notes", ""))
        except ValueError as exc:
            errors.append(f"{screening_id}: {exc}")

    article_id_links = defaultdict(list)
    for row in candidates:
        aid = _article_id(work_dir, row, master)
        if aid:
            article_id_links[aid].append(row.get("event_id", ""))
    multi_event_articles = [
        {"article_id": article_id, "event_ids": sorted(set(event_ids))}
        for article_id, event_ids in sorted(article_id_links.items())
        if len(set(event_ids)) > 1
    ]
    unknown_events = sorted({row.get("event_id", "") for row in candidates} -
                            {row.get("event_id", "") for row in events})
    if unknown_events:
        warnings.append("candidate event IDs missing from event guide: " + ", ".join(unknown_events))
    remaining = len(candidates) - len(decisions)
    unscreened_ids = sorted(set(known) - set(decisions))
    if unscreened_ids:
        warnings.append(f"{len(unscreened_ids)} candidate(s) have no screening decision")
    by_event = progress_by_event(candidates, decisions, events)
    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "candidate_count": len(candidates),
        "decision_count": len(decisions),
        "unscreened_count": remaining,
        "unscreened_screening_ids_sample": unscreened_ids[:50],
        "duplicate_article_ids_across_events": multi_event_articles,
        "duplicate_article_id_event_pairs": [
            {"article_id": aid, "event_id": eid, "count": n}
            for (aid, eid), n in sorted(article_event_ids.items()) if aid and n > 1
        ],
        "event_progress": by_event,
    }


def progress_by_event(candidates: list[dict], decisions: dict[str, dict], events: list[dict]) -> list[dict]:
    counts = defaultdict(Counter)
    for row in candidates:
        counts[row.get("event_id", "")]["candidates"] += 1
        decision = decisions.get(row.get("screening_id", ""), {}).get("decision")
        if decision:
            counts[row.get("event_id", "")][decision] += 1
    event_names = {row.get("event_id", ""): row.get("event_name", "") for row in events}
    event_ids = sorted(set(event_names) | set(counts))
    results = []
    for event_id in event_ids:
        c = counts[event_id]
        screened = sum(c[d] for d in DECISIONS)
        results.append({
            "event_id": event_id,
            "event_name": event_names.get(event_id, ""),
            "candidates": c["candidates"],
            "relevant": c["RELEVANT"],
            "not_relevant": c["NOT_RELEVANT"],
            "uncertain": c["UNCERTAIN"],
            "screened": screened,
            "remaining": max(0, c["candidates"] - screened),
            "complete": c["candidates"] > 0 and screened == c["candidates"],
            "status": ("NO_CANDIDATES" if c["candidates"] == 0 else
                       "COMPLETE" if screened == c["candidates"] else
                       "NOT_STARTED" if screened == 0 else "IN_PROGRESS"),
        })
    return results


PROPAGATION_RULE = "PROPAGATED-EXACT-v1"


def _norm_headline(text: str) -> str:
    return " ".join((text or "").lower().split())


def exact_duplicate_propagation(master_rows: list[dict], decisions: dict[str, dict]) -> dict:
    """Propose propagation of human decisions to CONFIRMED EXACT copies only (SP-v1, Part 2 rules). Writes nothing.

    A copy qualifies only if it has the same event, the same non-empty normalised-body SHA-256 AND the same
    normalised headline as a decided source record, and has no decision of its own. Never propagated:
      * near-duplicate / syndication-group membership (the `syndication_group` field is deliberately ignored);
      * identical bodies in a different event (cross-event safeguard) -> `cross_event_blocked`;
      * identical body but different headline -> `headline_differs` (human review);
      * clusters whose decided members disagree -> `conflicts`.
    """
    by_hash = defaultdict(list)
    for row in master_rows:
        body_hash = row.get("text_body_norm_sha256", "")
        if body_hash:
            by_hash[body_hash].append(row)
    out = {"rule": PROPAGATION_RULE, "propagations": [], "cross_event_blocked": [], "headline_differs": [],
           "conflicts": []}
    for body_hash, rows in sorted(by_hash.items()):
        decided = [r for r in rows if r["screening_id"] in decisions]
        if not decided or len(rows) < 2:
            continue
        for src in decided:
            for other in rows:
                if other is src or other["screening_id"] in decisions:
                    continue
                if other.get("event_id") != src.get("event_id"):
                    out["cross_event_blocked"].append({"source": src["screening_id"],
                                                       "target": other["screening_id"], "body_sha256": body_hash})
        same_event_groups = defaultdict(list)
        for r in rows:
            same_event_groups[(r.get("event_id"), _norm_headline(r.get("headline", "")))].append(r)
        for (event_id, _head), members in sorted(same_event_groups.items(), key=lambda kv: str(kv[0])):
            srcs = [m for m in members if m["screening_id"] in decisions]
            if not srcs:
                others = [r for r in rows if r.get("event_id") == event_id and r["screening_id"] in decisions]
                for src in others:
                    for m in members:
                        out["headline_differs"].append({"source": src["screening_id"], "target": m["screening_id"],
                                                        "body_sha256": body_hash})
                continue
            outcomes = {(decisions[s["screening_id"]].get("decision"), decisions[s["screening_id"]].get("reason_code", ""))
                        for s in srcs}
            if len(outcomes) > 1:
                out["conflicts"].append({"body_sha256": body_hash, "event_id": event_id,
                                         "sources": sorted(s["screening_id"] for s in srcs)})
                continue
            src = sorted(srcs, key=lambda s: s["screening_id"])[0]
            d = decisions[src["screening_id"]]
            for m in members:
                if m["screening_id"] in decisions:
                    continue
                out["propagations"].append({
                    "target_screening_id": m["screening_id"],
                    "target_article_id": m.get("original_article_id", ""),
                    "event_id": event_id,
                    "decision": d.get("decision", ""),
                    "reason_code": d.get("reason_code", ""),
                    "rule": PROPAGATION_RULE,
                    "source_screening_id": src["screening_id"],
                    "source_audit_id": d.get("audit_id", ""),
                    "body_sha256": body_hash,
                    "decided_by": "RULE",
                })
    return out


def export_research_decisions(work_dir: Path, output_dir: Path) -> dict:
    candidates = {row["screening_id"]: row for row in load_candidates(work_dir)}
    master = load_master(work_dir)
    current = current_decisions(work_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    current_rows = refresh_current_table(work_dir)
    research_rows = []
    state_map = {"RELEVANT": "INCLUDE", "NOT_RELEVANT": "EXCLUDE", "UNCERTAIN": "HOLD"}
    for screen_id, row in sorted(current.items()):
        candidate = candidates.get(screen_id)
        if candidate is None:
            raise ValueError(f"Audit log references unknown screening ID: {screen_id}")
        research_rows.append({
            "decision_id": row["audit_id"],
            "article_id": _article_id(work_dir, candidate, master),
            "event_id": candidate.get("event_id", ""),
            "rule_id": row.get("reason_code") or "REL-1/REL-2",
            "rule_version": PROTOCOL_VERSION,
            "decision": state_map[row["decision"]],
            "reason": row.get("notes", ""),
            "decided_by": "HUMAN",
            "reviewer_role": row.get("reviewer", ""),
            "decided_utc": row["decided_utc"],
            "supersedes_decision_id": row.get("supersedes_audit_id", ""),
        })
    write_csv_atomic(output_dir / "decisions_current.csv", DECISION_FIELDS, current_rows)
    write_csv_atomic(output_dir / "eligibility_decisions.csv", RESEARCH_FIELDS, research_rows)
    return {"current_decisions": len(current_rows), "eligibility_rows": len(research_rows),
            "output_dir": str(output_dir)}


def import_decisions(work_dir: Path, csv_path: Path, reviewer: str) -> dict:
    candidates = {row["screening_id"]: row for row in load_candidates(work_dir)}
    rows = read_csv(csv_path)
    prepared = []
    errors = []
    for line_no, row in enumerate(rows, start=2):
        screening_id = (row.get("screening_id") or "").strip()
        decision = (row.get("relevance_decision") or row.get("decision") or "").strip()
        if not decision:
            continue
        if screening_id not in candidates:
            errors.append(f"line {line_no}: unknown screening_id {screening_id!r}")
            continue
        code = (row.get("reason_code") or "").strip()
        notes = row.get("notes") or ""
        try:
            _validate_submission(candidates[screening_id], decision, code, notes)
        except ValueError as exc:
            errors.append(f"line {line_no}: {exc}")
            continue
        prepared.append((candidates[screening_id], decision, code, notes,
                         (row.get("reviewer") or reviewer).strip()))
    if errors:
        raise ValueError("Import aborted; no decisions written:\n" + "\n".join(errors[:50]))

    saved = unchanged = 0
    for candidate, decision, code, notes, row_reviewer in prepared:
        result = append_decision(work_dir, candidate, decision, code, notes, row_reviewer or reviewer)
        if result["status"] == "SAVED":
            saved += 1
        else:
            unchanged += 1
    return {"saved": saved, "unchanged": unchanged, "submitted": len(prepared)}


def validate_and_write_report(work_dir: Path) -> dict:
    report = validate_workflow(work_dir)
    write_json_atomic(work_dir / "validation_report.json", report)
    return report


def summary_and_write(work_dir: Path) -> dict:
    candidates = load_candidates(work_dir)
    decisions = current_decisions(work_dir)
    refresh_current_table(work_dir)
    counts = Counter(row.get("decision") for row in decisions.values())
    summary = {
        "generated_utc": utc_now(),
        "candidate_count": len(candidates),
        "screened_count": len(decisions),
        "unscreened_count": len(candidates) - len(decisions),
        "decision_counts": {choice: counts[choice] for choice in DECISIONS},
        "event_progress": progress_by_event(candidates, decisions, load_events(work_dir)),
    }
    write_json_atomic(work_dir / "progress_summary.json", summary)
    return summary


class ScreeningHandler(BaseHTTPRequestHandler):
    work_dir: Path
    reviewer: str

    def _json(self, status: int, value) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/":
            body = APP_HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif route == "/api/data":
            self._json(200, {
                "notice": CRITERIA_NOTICE,
                "guide": RELEVANCE_GUIDE,
                "reason_codes": list(REASON_CODES),
                # defence in depth: never serve identifying/provenance fields, even from an unblinded file
                "candidates": [blind_row(row) for row in load_candidates(self.work_dir)],
                "events": load_events(self.work_dir),
                "decisions": current_decisions(self.work_dir),
                "reviewer": self.reviewer,
            })
        elif route == "/api/summary":
            self._json(200, summary_and_write(self.work_dir))
        else:
            self._json(404, {"error": "Not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/api/decisions":
            self._json(404, {"error": "Not found"})
            return
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            self._json(403, {"error": "Local connections only"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 20000:
                raise ValueError("Invalid request size")
            payload = json.loads(self.rfile.read(length))
            screening_id = str(payload.get("screening_id", ""))
            candidates = {row["screening_id"]: row for row in load_candidates(self.work_dir)}
            candidate = candidates.get(screening_id)
            if candidate is None:
                raise ValueError(f"Unknown screening ID {screening_id!r}")
            result = append_decision(
                self.work_dir, candidate, str(payload.get("decision", "")),
                str(payload.get("reason_code", "")), str(payload.get("notes", "")),
                str(payload.get("reviewer") or self.reviewer),
            )
            self._json(200, result)
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})
        except OSError as exc:
            self._json(500, {"error": f"Could not persist decision: {exc}"})

    def log_message(self, fmt, *args):
        # Keep the local UI quiet; application errors are returned to the browser explicitly.
        return


def cmd_build(args):
    tables_dir = Path(args.tables)
    source_files = [tables_dir / name for name in (
        "discovery_hits.csv", "discovery_requests.csv", "query_specs.csv", "events.csv",
        "articles.csv", "retrieval_attempts.csv", "lang_qc.csv", "qc_states.csv",
    )]
    source_files.extend((Path(args.event_register), tables_dir.parent / "text_snapshots.jsonl"))
    source_hashes = {str(path): (hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None)
                     for path in source_files}
    candidates, events = build_candidates(tables_dir, Path(args.event_register))
    after_hashes = {str(path): (hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None)
                    for path in source_files}
    if source_hashes != after_hashes:
        raise RuntimeError("Collection inputs changed during dataset build; no output written. Retry when the "
                           "collection stage is idle.")
    _safe_write_dataset(Path(args.output), candidates, events, args.refresh, source_hashes)
    print(json.dumps({"output": args.output, "candidate_count": len(candidates),
                      "source_discovery_hit_count": sum(
                          len(_json_value(row.get("discovery_hit_ids"), [])) for row in candidates),
                      "event_count": len(events),
                      "articles_with_text": sum(bool(row["article_text"]) for row in candidates),
                      "model_fields_included": False}, indent=2))


def cmd_validate(args):
    report = validate_and_write_report(Path(args.work_dir))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 1


def cmd_summary(args):
    print(json.dumps(summary_and_write(Path(args.work_dir)), indent=2, ensure_ascii=False))


def cmd_import(args):
    result = import_decisions(Path(args.work_dir), Path(args.file), args.reviewer)
    print(json.dumps(result, indent=2, ensure_ascii=False))


def cmd_export(args):
    print(json.dumps(export_research_decisions(Path(args.work_dir), Path(args.output)), indent=2))


def cmd_serve(args):
    work_dir = Path(args.work_dir)
    if not (work_dir / "screening_dataset.json").is_file():
        raise FileNotFoundError(f"No screening dataset in {work_dir}; run the build command first")
    handler = type("BoundScreeningHandler", (ScreeningHandler,), {
        "work_dir": work_dir, "reviewer": args.reviewer,
    })
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"Screening interface: http://127.0.0.1:{args.port}/")
    print("Local only; press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build candidate table, blank template, and workbook from V2 Phase 1 tables")
    b.add_argument("--tables", default=str(DEFAULT_TABLES))
    b.add_argument("--event-register", default=str(DEFAULT_EVENTS))
    b.add_argument("--output", default=str(DEFAULT_OUTPUT))
    b.add_argument("--refresh", action="store_true", help="Replace derived dataset/workbook only; preserve decisions")
    b.set_defaults(func=cmd_build)

    s = sub.add_parser("serve", help="Start the local browser screening interface")
    s.add_argument("--work-dir", default=str(DEFAULT_OUTPUT))
    s.add_argument("--reviewer", default="researcher")
    s.add_argument("--port", type=int, default=8765)
    s.set_defaults(func=cmd_serve)

    v = sub.add_parser("validate", help="Validate IDs, decisions, reason codes, required fields, and progress")
    v.add_argument("--work-dir", default=str(DEFAULT_OUTPUT))
    v.set_defaults(func=cmd_validate)

    sm = sub.add_parser("summary", help="Write and display total and event-level screening progress")
    sm.add_argument("--work-dir", default=str(DEFAULT_OUTPUT))
    sm.set_defaults(func=cmd_summary)

    im = sub.add_parser("import", help="Append decisions from an edited decision-template CSV")
    im.add_argument("--work-dir", default=str(DEFAULT_OUTPUT))
    im.add_argument("--file", required=True)
    im.add_argument("--reviewer", default="researcher")
    im.set_defaults(func=cmd_import)

    ex = sub.add_parser("export", help="Export current decisions and protocol-shaped eligibility decision rows")
    ex.add_argument("--work-dir", default=str(DEFAULT_OUTPUT))
    ex.add_argument("--output", default=str(DEFAULT_OUTPUT / "exports"))
    ex.set_defaults(func=cmd_export)
    return p


if __name__ == "__main__":
    args = parser().parse_args()
    raise SystemExit(args.func(args) or 0)
