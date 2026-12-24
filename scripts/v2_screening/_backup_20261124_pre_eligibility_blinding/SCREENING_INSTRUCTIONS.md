# Article relevance screening — instructions

## Status before screening

The current V2 candidate file contains discovery-stage records only. At the time this workflow was prepared, no V2 `articles.csv`, retrieval-attempt table, or text snapshots existed. A candidate without its article body must not receive a relevance decision based on its headline alone: the interface allows `UNCERTAIN` until the text is available.

The existing Phase 1 V2 Article QC Protocol is labeled **PLANNING / DESIGN — NOT VALIDATED, NOT IMPLEMENTED, NOT APPROVED FOR EXECUTION**. Use the displayed wording as a provisional guide, not as approved criteria. The rule REL-2 is explicitly category [B] and its paragraph counts are provisional. Confirm the criteria status before treating screening results as final.

## Start the local interface

From the repository root, build/update the local screening package from the V2 collection tables:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py build
```

The default input is `data\processed\v2_phase1_collection_20261124\tables`; the default output is `data\processed\v2_phase1_screening`. The command does not edit the collection tables. Re-run with `--refresh` after text retrieval or QC updates; this refreshes only the derived candidate data and workbook. It leaves decision and audit files alone.

Start the browser interface:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py serve --reviewer "researcher"
```

Open the localhost URL printed by the command. The service binds to `127.0.0.1` only. Stop it with Ctrl+C.

## Review

Use the event, outlet, retrieval, and quality filters; headline search; sort control; and “Show only unscreened.” Select a record to see event context, title, source metadata, the original URL, duplicate/discovery-hit information, and the available article text. Progress totals and event-level completion are shown above the list.

Choose exactly one:

- `RELEVANT`
- `NOT_RELEVANT`
- `UNCERTAIN`

The protocol defines only the following relevance exclusion reason codes: `REL_OFF_EVENT`, `REL_PASSING_MENTION`, and `REL_MULTI_STORY`. The protocol does not define inclusion or uncertainty reason codes. Therefore the interface requires one of those three codes for `NOT_RELEVANT`, and requires the reason field to be blank for `RELEVANT` and `UNCERTAIN`. Use notes to explain a difficult or unresolved case; do not make up a reason code.

An article without retrieved body text can be saved as `UNCERTAIN`, but not `RELEVANT` or `NOT_RELEVANT`. An uncertain decision remains in the current decision table and counts as screened until the reviewer changes it.

## Save, recover, and revise decisions

The local interface saves each decision to `decision_audit.jsonl` by appending an immutable record. The first entry records the new decision; a later change records the previous decision, reason, notes, reviewer, timestamp, and the audit ID it supersedes. `decisions_current.csv` is a rebuildable current-state view. Do not edit the JSONL audit log by hand.

To recover the current CSV after an interruption, run:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py summary
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py validate
```

The decision audit log is the authoritative history. Preserve it when refreshing candidate data.

## Excel workflow and importing decisions

`article_screening.xlsx` contains a filterable `Articles` sheet, `Event Guide`, `Start Here`, and `Progress`. The local browser interface is preferred for entry because it writes the audit log automatically. If decisions are entered in Excel, save/export the `Articles` decision fields to CSV using the `decision_template.csv` as the column guide, then import:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py import --file path\to\completed_decisions.csv --reviewer "researcher"
```

The importer validates the entire submission before writing any rows. Blank decision rows are ignored. Re-importing an unchanged decision is idempotent; a changed value adds an audit entry.

## Validate, track, and export

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py validate
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py summary
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py export --output data\processed\v2_phase1_screening\exports
```

Validation checks required IDs, duplicate screening IDs and article/event pairs, missing required metadata, invalid decisions/reason codes, references to unknown records, unscreened candidates, and event progress. Some metadata may legitimately be missing at discovery stage; missing non-key information is reported as a warning, not silently filled.

Export writes the current decision table and `eligibility_decisions.csv` in the separate output directory. It maps `RELEVANT` → `INCLUDE`, `NOT_RELEVANT` → `EXCLUDE`, and `UNCERTAIN` → `HOLD`; each row carries reviewer/time and supersession linkage. It does not update or overwrite the original article collection. Review the export and protocol status before using it as a final eligibility table.

## Data preservation and independence

- Candidate rows come from the V2 discovery/registry tables and are identified by article ID and event. Repeated discovery-hit IDs for the same article/event are listed on the screening record, not deleted from the source collection.
- Article text is loaded from the latest available text snapshot. Syndication groups, content clusters, language, and quality flags are shown only when those fields exist; otherwise they are explicitly marked unavailable or not assessed.
- No model prediction, ground-truth, entropy, experimental result, or downstream-analysis fields are loaded.
- The V2 collection inputs are read-only to this workflow. Screening data, decisions, exports, and audit history are stored separately under `data\processed\v2_phase1_screening`.
