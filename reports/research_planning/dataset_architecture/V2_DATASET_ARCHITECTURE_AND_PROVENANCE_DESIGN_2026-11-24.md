# V2 Dataset Architecture and Provenance System — Design (Phase 1, 2026-11-24)

> **PLANNING / DESIGN — NOT IMPLEMENTED, NOT APPROVED FOR EXECUTION.**
> - No data were created, collected or modified.
> - The running GDELT audit (V2-P1-T1) was not touched.
> - All example records below are **SYNTHETIC** (IDs prefixed `SYN-`, domains `example.org` / `example.net`). They are
>   not research data.

Inputs:
- the v1.0/v1.1 plans;
- `source_feasibility/PHASE1_V2_MULTISOURCE_ACQUISITION_FEASIBILITY_2026-11-24.md`;
- V1 practice [V]: hashed frozen dataset, `content_cluster` / `input_group` definitions in
  `scripts/reconcile_phase4_labels.py`, append-only ledger, exclusive-create outputs.

**Environment fact [V]:** Python's standard-library `sqlite3` is available (3.50.4). `pyarrow`, `duckdb` and
`jsonschema` are not installed.

---

## A. Recommended architecture
A **file-based, append-only, schema-validated store** (CSV for flat tables, JSONL for nested or raw records), organised
in **layers L0–L5**, with:
- stable IDs;
- a manifest of SHA-256 hashes per layer;
- a single validation script;
- an optional **derived SQLite index** (standard library) for joins and integrity queries, never the system of record.

**Why not a database server.** The expected scale is small:
- tens of thousands of discovery records;
- ≤ 10⁴ articles;
- ≤ 10⁵ annotation rows.

A server adds operational risk without scientific benefit. The rules that matter are immutability, hashing,
validation and auditable decisions, and files plus a validator give all of them.

## B. Entity / data model
```
EVENT 1──* QUERY_SPEC 1──* DISCOVERY_REQUEST 1──* DISCOVERY_HIT *──1 ARTICLE
                                                                 │
OUTLET 1──* ARTICLE 1──* RETRIEVAL_ATTEMPT 1──0..1 TEXT_SNAPSHOT ─┘ (ARTICLE.current_snapshot_id → one snapshot)
                    1──* RECOVERY_ATTEMPT (a RETRIEVAL_ATTEMPT with method ≠ PUBLISHER)
TEXT_SNAPSHOT *──1 CONTENT_CLUSTER (exact) *──1 SYNDICATION_GROUP (near-duplicate, reviewed)
ARTICLE 1──* DEDUP_DECISION (merge / keep-separate, with evidence)
EVENT ──* FRAME_MEMBERSHIP *── ARTICLE        (sampling frame = eligible unit per event)
FRAME_MEMBERSHIP 1──0..1 SAMPLE_DRAW          (inclusion probability, seed, selected)
ARTICLE 1──* ELIGIBILITY_DECISION             (include / exclude + rule + reason; versioned)
UNIT (annotation unit = input group or content cluster) 1──* ANNOTATION (Phase 2; long format, existing tools)
UNIT 1──1 SPLIT_ASSIGNMENT (per split scheme: train / dev / test / reliability / calibration …)
UNIT 1──* PREDICTION (model_id, split_scheme, entropy …)   (Phases 4–6)
BENCHMARK_ITEM (separate namespace) 1──* PREDICTION        (Phase 6; never shares IDs with corpus articles)
```
**Identity rules:**
- an **ARTICLE** is a publication at a canonical URL;
- a **TEXT_SNAPSHOT** is one fetched-and-extracted body;
- a **CONTENT_CLUSTER** is the same normalised body;
- a **SYNDICATION_GROUP** is a set of near-identical bodies;
- an **annotation UNIT** is the input group (headline + body) or the content cluster, per construct, as in V1.

## C. Table / file structure
```
data/v2/                                  (git-ignored data root; hashes tracked in manifests)
  L0_raw/        discovery_responses/<source>/<request_id>.json   raw HTML/WARC refs: html/<snapshot_id>.html.gz
  L1_registry/   events.csv  query_specs.csv  discovery_requests.csv  discovery_hits.csv
                 outlets.csv  articles.csv  retrieval_attempts.csv  text_snapshots.jsonl
  L2_clean/      eligibility_decisions.csv  qa_flags.csv
  L3_dedup/      content_clusters.csv  near_dup_candidates.csv  dedup_decisions.csv  syndication_groups.csv  units.csv
  L4_frame/      frame_membership.csv  sample_draws.csv  split_assignments.csv
  L5_analysis/   annotations_long/ (Phase 2 tool outputs)  analysis_labels.csv  predictions/<model_id>/…  benchmark/…
  manifests/     <layer>_<freeze_tag>.manifest.json   CHANGELOG.csv   FREEZES.csv
  index/         v2_index.sqlite   (derived; rebuildable; not authoritative)
crosswalk/       v1_to_v2_crosswalk.csv   (V1 record_id → V2 article_id where the same URL; read-only use of V1)
```

## D. Field-level schema (core tables)
Types: `str`, `int`, `float`, `bool`, `utc` (ISO 8601 Z), `sha256` (64 hex), `enum`, `list[str]` (JSON in CSV). PK =
primary key; FK = foreign key.

**events.csv:**
- `event_id` (PK, e.g. `V2E001`), `name`, `category`, `anchor_utc`, `window_start_utc`, `window_end_utc`;
- `collection_mode` enum{RETROSPECTIVE, PROSPECTIVE};
- `register_version`, `preregistered_sha256`.

**query_specs.csv:**
- `query_spec_id` (PK), `event_id` (FK), `source` enum{GDELT_DOC, GDELT_GKG, MEDIACLOUD, …}, `query_string`,
  `params_json`;
- `slicing` enum{NONE, DAY, HOUR}, `language_filter`, `spec_version`, `created_utc`.

**discovery_requests.csv:**
- `request_id` (PK, UUIDv4), `query_spec_id` (FK), `slice_start_utc`, `slice_end_utc`, `request_utc`;
- `http_status`, `n_returned`, `hit_cap` (bool), `rate_limited` (bool), `attempt_no`;
- `raw_path`, `raw_sha256`, `collector_git_hash`.

**discovery_hits.csv:**
- `hit_id` (PK), `request_id` (FK), `rank_in_response`, `url_raw`, `url_canonical`;
- `title_discovered`, `domain_discovered`, `lang_discovered`, `pubdate_discovered_utc`;
- `article_id` (FK, assigned by the canonicaliser).

**outlets.csv:**
- `outlet_id` (PK), `primary_domain`, `alias_domains` (list), `name`, `country`, `outlet_type` enum{…}, `ownership`
  (optional);
- `metadata_source`, `metadata_utc`.

**articles.csv:**
- `article_id` (PK = `A` + first 16 hex of sha256(url_canonical)), `url_canonical`, `urls_seen` (list), `outlet_id`
  (FK);
- `event_ids` (list), `first_discovered_utc`, `discovery_sources` (list), `pubdate_best_utc`, `pubdate_basis`
  enum{PAGE_META, DISCOVERY, ARCHIVE};
- `current_snapshot_id` (FK), `status` enum{DISCOVERED, TEXT_OK, TEXT_FAILED, EXCLUDED, INCLUDED}.

**retrieval_attempts.csv:**
- `attempt_id` (PK), `article_id` (FK), `method` enum{PUBLISHER, WAYBACK, CCNEWS}, `attempt_utc`, `url_requested`,
  `final_url`, `http_status`;
- `capture_id` (Wayback timestamp or WARC record ID), `robots_allowed` (bool), `outcome` enum{OK, HTTP_ERROR,
  PAYWALL, EMPTY, BLOCKED};
- `recovery_reason` (if method ≠ PUBLISHER), `html_path`, `html_sha256`.

**text_snapshots.jsonl:**
- `snapshot_id` (PK), `article_id`, `attempt_id`, `extractor`, `extractor_version`, `headline`, `body`,
  `headline_sha256`, `body_norm_sha256`;
- `n_chars`, `lang_detected`, `lang_detector_version`, `qa_flags` (list), `created_utc`.

**eligibility_decisions.csv:**
- `decision_id`, `article_id`, `rule_id`, `rule_version`, `decision` enum{INCLUDE, EXCLUDE, HOLD}, `reason`;
- `decided_by` enum{RULE, HUMAN}, `reviewer_role`, `decided_utc`, `supersedes_decision_id`.

**content_clusters.csv:**
- `cluster_id` (= `C_` + sha256(normalise(body))[:16], **the same rule as V1**), `snapshot_ids` (list), `n_articles`.

**near_dup_candidates.csv:**
- `pair_id`, `cluster_a`, `cluster_b`, `method`, `params`, `similarity`, `above_threshold` (bool).

**dedup_decisions.csv:**
- `dedup_decision_id`, `pair_id`, `decision` enum{MERGE_SYNDICATION, KEEP_SEPARATE}, `basis` enum{RULE, HUMAN}, `rule`,
  `reviewer_role`, `evidence`, `decided_utc`.

**syndication_groups.csv:**
- `group_id`, `cluster_ids` (list), `formed_by_decision_ids` (list).

**units.csv:**
- `unit_id`, `unit_type` enum{INPUT_GROUP, CONTENT_CLUSTER}, `representative_article_id`, `member_article_ids`,
  `group_id`.

**frame_membership.csv:**
- `frame_version`, `event_id`, `unit_id`, `stratum`, `eligible` (bool), `frame_size_in_stratum`.

**sample_draws.csv:**
- `draw_id`, `frame_version`, `unit_id`, `purpose` enum{CALIBRATION, RELIABILITY, TRAIN, DEV, TEST, ENRICH, E1_SAMPLE…},
  `inclusion_probability`, `seed`, `selected` (bool), `draw_utc`.

**split_assignments.csv:**
- `split_scheme_id` (e.g. `EVENT_OUTLET_DISJOINT_v1`), `unit_id`, `split`, `group_key_event`, `group_key_outlet`,
  `group_key_syndication`, `assigned_utc`, `scheme_sha256`.

**annotations:** the existing Phase 2 long format (`p2common_draft05.LONG_COLUMNS`), plus `unit_id` and the
`codebook_version`.

**predictions/<model_id>/predictions.csv:**
- `model_id`, `split_scheme_id`, `item_id` (`unit_id` or `benchmark_item_id`), `split`, `y_pred`, `p_pred` (list),
  `entropy`, `fold`, `created_utc`, `code_git_hash`, `train_data_manifest_sha256`.

**benchmark/items.csv:**
- `benchmark_item_id` (namespace `B…`), `benchmark`, `source_label`, `veracity_label`, `label_scheme`, `domain`,
  `outlet_id`, `text_snapshot_id`.

**Synthetic examples (NOT research data):**
```
events.csv           SYN-E001,"Synthetic storm makes landfall",Disaster,2027-01-10T00:00:00Z,2027-01-10T00:00:00Z,2027-01-17T00:00:00Z,PROSPECTIVE,1,<sha256>
discovery_requests   SYN-REQ-0001,SYN-QS-01,2027-01-10T00:00:00Z,2027-01-11T00:00:00Z,2027-01-12T09:00:05Z,200,137,false,false,1,L0_raw/.../SYN-REQ-0001.json,<sha256>,abc1234
discovery_hits       SYN-HIT-0001,SYN-REQ-0001,1,https://www.example.org/news/storm?utm_source=x,https://example.org/news/storm,"Storm makes landfall",example.org,eng,2027-01-10T06:00:00Z,A1f2e…(16 hex)
retrieval_attempts   SYN-ATT-0001,A1f2e…,PUBLISHER,2027-01-12T10:00:00Z,https://example.org/news/storm,https://example.org/news/storm,200,,true,OK,,html/SYN-SNP-0001.html.gz,<sha256>
retrieval_attempts   SYN-ATT-0002,A9c0d…,WAYBACK,2027-01-12T10:05:00Z,https://example.net/a/123,https://web.archive.org/web/20270111.../example.net/a/123,200,20270111083012,true,OK,"publisher 404",html/SYN-SNP-0002.html.gz,<sha256>
dedup_decisions      SYN-DD-0001,SYN-PAIR-0007,MERGE_SYNDICATION,HUMAN,"minhash J>=τ + same wire byline",reviewer_R1,"identical paragraphs 2–9",2027-01-20T12:00:00Z
```

## E. Provenance design
- **Chain per article:** event → query_spec → discovery_request (raw response hash) → discovery_hit → article →
  retrieval_attempt(s) (HTML hash, capture ID) → text_snapshot (text hash, extractor version) → eligibility and dedup
  decisions → unit → frame, sample and split → annotation and prediction.
- **Append-only:** no row is edited. A change is a new row with `supersedes_*`. `current_*` pointers are derived from
  the latest valid decision.
- **Code provenance:** every generated file records `code_git_hash` and its input manifest hashes. Commits are needed
  for this to be meaningful (S-10).
- **Human decisions** (eligibility HOLD reviews, near-duplicate merges, adjudications) record role, rule, evidence and
  timestamp.
- **V1 crosswalk:** URLs matched to V2 articles, so V1 labels are never silently carried into V2.

## F. Deduplication and syndication
1. **URL canonicalisation** (rules versioned):
   - lower-case the host;
   - strip `www.`, the fragment, and tracking parameters (`utm_*`, `fbclid`, `gclid`, …);
   - normalise the trailing slash;
   - resolve redirects (final URL from the retrieval attempt);
   - AMP→canonical via `<link rel=canonical>` when present.

   The ID is derived from the canonical URL. Collisions are logged.
2. **Exact text:** `content_cluster_id` = sha256 of the normalised body (V1 rule, so the two versions stay comparable).
   `input_group` = headline + body.
3. **Near-duplicates:**
   - character 5-gram shingles, MinHash (pure Python is feasible at ≤ 10⁴ docs) plus LSH candidate generation;
   - Jaccard estimate ≥ τ_high gives an automatic candidate. The **τ values [U] are fixed on a labelled pilot before
     use** (the Recovery Design requires fixing the rule before sampling).
4. **False-positive safeguards:**
   - no automatic merge across different events unless the bodies are identical;
   - pairs in τ_low ≤ J < τ_high go to human review;
   - wire-template boilerplate (agency footers, live-blog shells) is stripped before shingling;
   - minimum body length for near-duplicate matching;
   - every merge has a `dedup_decision` row.
5. **Use:** syndication groups are the **independence unit** for sampling caps, splits (never split across train and
   test) and cluster bootstraps.

## G. Versioning and freeze
| Layer | Content | Mutability | Freeze trigger |
|---|---|---|---|
| L0 raw | API responses, HTML/WARC refs | write-once | at the end of each collection batch |
| L1 registry | events … text snapshots | append-only | after acquisition per event |
| L2 clean | eligibility, QA | append-only (superseding rows) | after QA |
| L3 dedup | clusters, decisions, units | append-only | after the near-duplicate review |
| L4 frame | frame, draws, splits | **frozen before any annotation or model training** | pre-registration |
| L5 analysis | annotations, analysis labels, predictions | append-only, by version | per analysis plan |

- **Freeze = a manifest** (`manifests/<layer>_<tag>.manifest.json`): every file path, its SHA-256, row count, schema
  version, code git hash and parent manifest hashes. `FREEZES.csv` lists the tags with dates.
- **CHANGELOG.csv:** date, layer, change, reason, affected IDs, approver.
- **Snapshots are immutable:** a correction creates a new tag (e.g. `L3_v1.1`), and analyses cite the tag.
- **The validator** checks schema, keys, FKs, enum values, hash re-computation, append-only rules and freeze
  integrity. It runs before every freeze and in CI-like local checks.

## H. Leakage prevention
| Risk | Architectural control |
|---|---|
| Syndicated copies in train and test | split by syndication group (L3), checked by the validator |
| Event or outlet shortcuts | split schemes with event- and outlet-disjoint tests; group keys stored per unit |
| Annotation sample chosen after seeing model outputs | E1 sample draws reference a frozen prediction manifest and record inclusion probabilities; annotators' packets exclude predictions |
| Benchmark–corpus overlap | separate ID namespace; URL and content-hash cross-check before splits |
| External dataset contamination | external data in separate folders; models record `train_data_manifest_sha256`; evaluation refuses overlap |
| Test-set peeking | the TEST split file is hashed at L4 freeze; evaluation scripts check the hash and log each access |
| Label leakage via V1 AI labels | V1 labels are not imported into V2 tables (crosswalk only, flagged) |

## I. Minimum viable implementation (recommended)
- **MVA:** CSV/JSONL + manifests + one validator script (standard library) + the canonicaliser, deduplication and
  split modules.
- **Sufficient for:** events ≤ 50; articles ≤ 10⁴; annotations ≤ 10⁵ rows; predictions ≤ 10⁶ rows. CSV handles these
  sizes, and the optional derived SQLite (standard library) covers joins.
- **Advanced (only if needed):** Parquet + DuckDB (requires new packages), or a PostgreSQL store with row-level
  history. **Not recommended now:** no scale or concurrency need, and the extra operational risk.

## J. Risks, trade-offs and unresolved decisions
- **Unresolved [U], pending V2-P1-T1 and the 2-event pilot:**
  - slicing granularity;
  - whether GKG replaces DOC;
  - Media Cloud quota sufficiency;
  - near-duplicate thresholds τ;
  - outlet metadata source (manual vs a reference list);
  - the language-identification tool (none installed; a decision is needed);
  - unit for RS dimensions (article body, per v1.1 R2);
  - retrospective vs prospective events.
- **Trade-offs:**
  - CSV is human-readable and diffable but slower;
  - append-only gives auditability but needs a validator to compute current state;
  - pure-Python MinHash avoids new dependencies but must be tested.
- **Risks:**
  - schema drift: mitigate with schema versioning and the validator;
  - large HTML storage: gzip, and keep it out of git;
  - Windows path and encoding issues: UTF-8 everywhere, no BOM in V2 files.

## K. Implementation roadmap (after approval; none started)
| ID | Task | Depends on | Output | Acceptance |
|---|---|---|---|---|
| A1 | Schema files (CSV headers + a JSON schema description) + validator (standard library) with synthetic fixtures | approval | `scripts/v2_data/validate.py`, schema docs, tests | synthetic fixtures pass; corrupted fixtures fail |
| A2 | URL canonicaliser + tests | A1 | module + tests | rule table covered; idempotent |
| A3 | Content-cluster and input-group functions (reuse the V1 definition) + MinHash near-duplicate module + tests | A1 | modules | reproduces V1 cluster IDs on a V1 sample (read-only check) |
| A4 | Manifest / freeze tool | A1 | tool | re-hash check |
| A5 | Split-scheme generator (event, outlet, syndication-disjoint) + validator checks | A3 | tool | no group crosses splits |
| A6 | Pilot on the 2-event collection (after V2-P1-T3 approval) | T1, T3 | L0–L3 pilot | validator clean; near-duplicate τ fixed |

## Sources
Repository: the v1.0/v1.1 plans, the source-feasibility study, `scripts/reconcile_phase4_labels.py` (V1 cluster rule),
`scripts/phase2_draft05/tools/p2common_draft05.py` (annotation long format). No external sources were needed for this
design.
