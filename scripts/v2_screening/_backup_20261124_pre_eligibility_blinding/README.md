# Beyond Entropy V2 article screening workflow

This package creates a local, human-operated article relevance review workflow. It reads V2 Phase 1 tables without changing them, presents candidates by event, and stores the researcher's decisions in a separate append-only audit log.

## Current project state

At implementation time, the V2 collection tables contain discovery records, but `articles.csv`, retrieval attempts, and article text snapshots have not yet been produced. The current workbook therefore has candidate metadata and empty text previews; relevance decisions other than `UNCERTAIN` are blocked until body text is available. The project includes 10 event definitions from `event_list.csv`; current discovery rows cover only the events actually collected so far.

**Criteria status:** the Phase 1 V2 Article QC Protocol labels itself not validated, not implemented, and not approved for execution. This tool reproduces its relevance language and exact exclusion reason codes, marks it provisional, and does not resolve its [B] paragraph-count rule or event-definition ambiguities. Do not describe decisions as protocol-final until that status is resolved.

## Deliverables and paths

- Candidate builder, local app, validation, progress, import, and export CLI: `scripts/v2_screening/screening_workflow.py`
- Browser interface: `scripts/v2_screening/index.html`
- Screening instructions: `scripts/v2_screening/SCREENING_INSTRUCTIONS.md`
- Relevance guide: `scripts/v2_screening/RELEVANCE_DECISION_GUIDE.md`
- Tests (synthetic only): `scripts/v2_screening/tests/test_screening_workflow.py`
- Generated workbook, blank template, data snapshot, and decision store: `data/processed/v2_phase1_screening/`

The generated screening data is derived and separate. The workflow never writes to the original discovery tables, raw responses, article collection, or other research outputs.

## Begin

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py build
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py serve --reviewer "researcher"
```

Open the localhost URL printed by `serve`. The web server binds only to `127.0.0.1`. The interface supports event/outlet/retrieval/quality filtering, headline search, sorting, unscreened-only view, full text where available, original-URL links, and event-level progress.

Default input tables:

```text
data\processed\v2_phase1_collection_20261124\tables
```

Default separate output:

```text
data\processed\v2_phase1_screening
```

After article retrieval/QC adds text or metadata, refresh the derived candidate view without affecting decision history:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py build --refresh
```

The screening ID is stable per article/event pair. Repeated discovery-hit IDs for that same article/event are retained in the row's provenance list. No content/near-duplicate/syndication merge is performed. Different article IDs remain separate even when later marked as related.

## Decisions and audit history

The decision options are `RELEVANT`, `NOT_RELEVANT`, and `UNCERTAIN`.

- `NOT_RELEVANT` requires one of the source protocol's reason codes: `REL_OFF_EVENT`, `REL_PASSING_MENTION`, or `REL_MULTI_STORY`.
- The existing protocol defines no inclusion or uncertainty reason code. Leave reason code blank for `RELEVANT` and `UNCERTAIN`; explain a borderline case in notes.
- `RELEVANT` and `NOT_RELEVANT` require retrieved article body text. `UNCERTAIN` remains a valid saved state while text is unavailable.

Each save appends a row to `decision_audit.jsonl`. A change records the previous decision, reason, notes, reviewer, timestamp, and the previous audit ID. `decisions_current.csv` is a derived view of the latest decision for each screening ID. The audit log is the recoverable history; do not edit it manually.

To enter decisions from a completed CSV template instead:

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py import --file path\to\completed_decisions.csv --reviewer "researcher"
```

The importer validates all nonblank submissions before writing any. Repeating an unchanged submission is idempotent.

## Validate, track, export

```powershell
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py validate
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py summary
.\.venv\Scripts\python.exe scripts\v2_screening\screening_workflow.py export --output data\processed\v2_phase1_screening\exports
```

Validation checks required IDs, duplicate screening IDs and duplicate article/event pairs, missing metadata, unknown candidates, valid decisions/reason codes, unscreened items, and event progress. Missing non-key metadata is reported, not silently imputed. Summary writes `progress_summary.json`; validation writes `validation_report.json`.

Export writes:

- `decisions_current.csv` — current state per screened candidate;
- `eligibility_decisions.csv` — decision rows in the V2 architecture's eligibility-decision shape, mapping relevant/not relevant/uncertain to INCLUDE/EXCLUDE/HOLD. It is an export in the separate screening output directory, not an edit to the source dataset.

Review the validation report and protocol status before using the export as a final eligibility table.

## Workbook

`article_screening.xlsx` contains `Start Here`, `Event Guide`, `Articles`, and `Progress` sheets. Use column filters and the decision/reason dropdowns for review. The body is previewed to fit Excel's cell-size limit; the browser interface shows full retrieved text. The workbook is a review surface, but only decisions saved in the browser or imported via the CLI are audit logged.

## Independence and limitations

The candidate builder has an explicit field allowlist and excludes query relevance judgments/samples, model predictions, ground-truth labels, entropy, experimental results, and downstream outputs. It does not import `QUERY_PLAN_RELEVANCE_PROVISIONAL.csv`, `QUERY_CHOICES.json`, or `relevance_prescreen.csv`.

When no related data exist yet, retrieval/language/quality/dedup/syndication/update fields explicitly show unavailable or not assessed. A discovery-stage record without body text cannot be screened confidently. Article IDs seen under more than one event produce separate event-specific candidates; identical article/event discovery hits are represented once while every source hit ID is retained.

Run synthetic-only tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s scripts\v2_screening\tests -v
```
