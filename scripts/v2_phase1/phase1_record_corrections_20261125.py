"""Targeted Phase 1 record corrections (Command 9, 2026-11-25; researcher-approved).

Corrects exactly 8 known records by appending superseding QC rows (QC protocol §16; append-only; history kept):
  * 3 "contact us for full details" teasers   RELEVANCE_PENDING -> TEXT_PARTIAL / TEXT_PARTIAL_TEASER (QC §7)
  * 4 wrong-page (site listing) bodies          RELEVANCE_PENDING -> TEXT_FAILED  / BODY_MISMATCH       (TX-5)
  * Ae83a4393b3c45237 (archive copy = wall)     RELEVANCE_PENDING -> TEXT_FAILED  / UNREADABLE

Safeguards: each record's evidence is re-checked against the stored snapshot before anything is written (the run
aborts if any check fails); the whole batch is validated on a temporary copy of the tables first (all-or-nothing);
no retrieval of any kind; snapshots, attempts and articles are not modified.

Usage (.venv-v2):  python -I -B phase1_record_corrections_20261125.py [--apply]
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts" / "v2_data"))
import v2_schema  # noqa: E402

TABLES = REPO / "data" / "processed" / "v2_phase1_collection_20261124" / "tables"
SNAPS = TABLES.parent / "text_snapshots.jsonl"
RULE = "PHASE1-CORRECTION-v1"
DECISION_REF = "researcher decision Command 9, 2026-11-25"

TEASER_START = "Please email to digitalsales@bernama.com for full details about this news."
LISTING_START = "Solomon Islands has told China it is scrapping its controversial 2022 security pact"
WALL_START = "JavaScript is disabled in your browser."

# article_id: (new state, reason code, evidence prefix the CURRENT snapshot body must start with, why)
CORRECTIONS = {
    "A2b69362115b932e8": ("TEXT_PARTIAL", "TEXT_PARTIAL_TEASER", TEASER_START,
                          "publisher body is a contact-for-full-details teaser; headline usable, body not"),
    "A7299fa9c45d49971": ("TEXT_PARTIAL", "TEXT_PARTIAL_TEASER", TEASER_START,
                          "publisher body is a contact-for-full-details teaser; headline usable, body not"),
    "Ae2f1ddb0dd4840b1": ("TEXT_PARTIAL", "TEXT_PARTIAL_TEASER", TEASER_START,
                          "publisher body is a contact-for-full-details teaser; headline usable, body not"),
    "A403440f649d4353e": ("TEXT_FAILED", "BODY_MISMATCH", LISTING_START,
                          "body is a site 'top stories' listing captured on the retrieval day, not the article "
                          "named by the discovery title (page headline 'NZ Top NZ News Stories from NZCity')"),
    "A41a8ec23c9eee471": ("TEXT_FAILED", "BODY_MISMATCH", LISTING_START,
                          "body is a site 'top stories' listing captured on the retrieval day, not the article "
                          "named by the discovery title (page headline 'NZ Top NZ News Stories from NZCity')"),
    "A439cf66ddd357eb6": ("TEXT_FAILED", "BODY_MISMATCH", LISTING_START,
                          "body is a site 'top stories' listing captured on the retrieval day, not the article "
                          "named by the discovery title (page headline 'NZ Top NZ News Stories from NZCity')"),
    "Aaab023b842783108": ("TEXT_FAILED", "BODY_MISMATCH", LISTING_START,
                          "body is a site 'top stories' listing captured on the retrieval day, not the article "
                          "named by the discovery title (page headline 'NZ Top NZ News Stories from NZCity')"),
    "Ae83a4393b3c45237": ("TEXT_FAILED", "UNREADABLE", WALL_START,
                          "publisher page and its Wayback capture 20260519105222 are both a JavaScript wall; "
                          "no usable article text was recovered"),
}


def _read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build_rows() -> list[dict]:
    qc_rows = _read(TABLES / "qc_states.csv")
    cur, count = {}, {}
    for r in qc_rows:
        cur[r["article_id"]] = r
        count[r["article_id"]] = count.get(r["article_id"], 0) + 1
    latest = {}
    with SNAPS.open(encoding="utf-8") as fh:
        for line in fh:
            s = json.loads(line)
            if s["article_id"] in CORRECTIONS:
                latest[s["article_id"]] = s  # file order = creation order (append-only)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    problems, rows = [], []
    for aid, (state, code, prefix, why) in CORRECTIONS.items():
        c = cur.get(aid)
        if c is None or c["state"] != "RELEVANCE_PENDING":
            problems.append(f"{aid}: current state {c and c['state']!r}, expected RELEVANCE_PENDING")
            continue
        body = (latest.get(aid) or {}).get("body", "")
        if not body.startswith(prefix):
            problems.append(f"{aid}: current snapshot body does not match the recorded evidence")
            continue
        rows.append(dict(
            qc_row_id=f"QC-{aid}-{count[aid] + 1:02d}", article_id=aid, state=state, reason_code=code, flags=[],
            rule_id=RULE, decided_by="HUMAN", reviewer_role="R1-researcher-decision", decided_utc=now,
            supersedes_qc_row_id=c["qc_row_id"],
            note=(f"CORRECTION (QC protocol §16 supersession): previous state RELEVANCE_PENDING "
                  f"[{c['qc_row_id']}] -> {state}/{code}; evidence: snapshot {latest[aid]['snapshot_id']} "
                  f"({latest[aid].get('source_method')}) {why}; no new retrieval; {DECISION_REF}")))
    if problems:
        raise SystemExit("ABORT, nothing written:\n" + "\n".join(problems))
    return rows


def main(apply: bool) -> None:
    rows = build_rows()
    with tempfile.TemporaryDirectory(prefix="p1corr_") as tmp:
        for f in TABLES.glob("*.csv"):
            shutil.copy2(f, Path(tmp) / f.name)
        v2_schema.append_rows(str(Path(tmp) / "qc_states.csv"), "qc_states", rows)
        rep = v2_schema.validate_dir(tmp)
        if not rep["valid"]:
            raise SystemExit("ABORT (validation on temp copy failed), nothing written:\n" + "\n".join(rep["errors"][:20]))
    print(json.dumps({"rows": len(rows), "validated_on_copy": True, "applied": apply,
                      "by_target": {f"{r['state']}/{r['reason_code']}": sum(1 for x in rows if x['reason_code'] == r['reason_code'])
                                    for r in rows}}, indent=2))
    if apply:
        v2_schema.append_rows(str(TABLES / "qc_states.csv"), "qc_states", rows)
        rep = v2_schema.validate_dir(str(TABLES))
        print(json.dumps({"live_valid": rep["valid"], "n_errors": rep["n_errors"]}))


if __name__ == "__main__":
    main(apply="--apply" in sys.argv[1:])
