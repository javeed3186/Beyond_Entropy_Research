# Beyond Entropy V2 article screening workflow

This package creates a local, human-operated article relevance review workflow. It reads V2 Phase 1 tables without changing them, presents candidates by event, and stores the researcher's decisions in a separate append-only audit log.

## Current project state

At implementation time, the V2 collection tables contain discovery records, but `articles.csv`, retrieval attempts, and article text snapshots have not yet been produced. The current workbook therefore has candidate metadata and empty text previews; relevance decisions other than `UNCERTAIN` are blocked until body text is available. The project includes 10 event definitions from `event_list.csv`; current discovery rows cover only the events actually collected so far.

**Criteria status (updated 2026-11-25):** the tool implements the screening protocol **SP-v1** (`protocol/SP-v1/`), which applies the researcher's decisions D-A to D-G. SP-v1 is a **DRAFT** until the researcher approves it and freezes its manifest. Until then, exported decisions carry `rule_version` `SP-v1-DRAFT`, and they are not protocol-final.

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

- `NOT_RELEVANT` requires one SP-v1 code:
  - `NOT_AN_ARTICLE` (article status);
  - or a relevance code: `REL_MULTI_STORY`, `REL_PRE_EVENT`, `REL_PASSING_MENTION` or `REL_OFF_EVENT`.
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

## Eligibility and blinding (changes of 2026-11-24)

Backup of the previous version: `scripts/v2_screening/_backup_20261124_pre_eligibility_blinding/` (with SHA-256).

**Defect 1 fixed: screening queue = Stage-1-passing records only.**
- **Queued:** a registry record is queued only if its *current* QC state is `RELEVANCE_PENDING` (QC protocol §16/§18:
  text retrieved from the publisher or a permitted archive capture, automated QC run, no automated exclusion) **and**
  it has body text.
- **Not queued:** text failures (robots.txt, HTTP, no archive, paywall), teasers, rule exclusions (`LANG_NON_ENGLISH`,
  `TYPE_PRESS_RELEASE`, `NOT_AN_ARTICLE`) and unprocessed records.
- **Audit:** excluded records are written to `screening_exclusion_audit.csv` with their QC state and reason code.
  Nothing is deleted from the registry.
- **No criteria changed:** no screening criterion was added, relaxed or changed. The filter applies the existing
  automated QC outcomes.

**Defect 2 fixed: blinded screening.**
- **What the screener sees:** the files the screener uses (`screening_dataset.json`/`.csv`, the local interface,
  `article_screening.xlsx`, `decision_template.csv`) contain only `screening_id`, `event_id`, `event_context`,
  `headline`, `article_text` and text length.
- **Where everything else is kept:** outlet, domain, URL, publication date, retrieval method and archive capture,
  language score, QC and duplicate metadata, discovery IDs and the original article ID are kept in
  `screening_master.csv`, which is never served.
- **Safeguards:**
  - the server strips hidden fields as a second line of defence;
  - `validate` fails if a packaged dataset exposes a hidden field or queues an excluded record;
  - decisions and exports resolve the true `article_id` from the master file, so the audit trail is complete.
- **Remaining limitation:** headlines or article text may themselves mention the outlet; this cannot be removed
  without editing the text.

**Tests:** `tests/test_eligibility_blinding.py` (9 synthetic tests) plus the original 8 in
`tests/test_screening_workflow.py`.
