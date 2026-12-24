# Post-Fallback Verification and QC (V2 Phase 1, 2026-11-24)

**Scope:** verification and QC only. No screening, sampling, freezing or package rebuild took place, and no screening
criterion or QC rule was changed.

**Pre-check:** no Python process was running before work began, so no retrieval or archive operation was active.

**Labels:**
- **[VERIFIED]** = computed from the collection tables in this run;
- **[REPORT-ONLY]** = a diagnostic indicator, not a QC rule (it changed no state);
- **[ISSUE]** = needs the researcher's decision.

**Audit files (this folder):**

| File | SHA-256 (prefix) | Content |
|---|---|---|
| `ARCHIVE_RECONCILIATION.json` | 44cfd3e47f871b51 | the 544-attempt reconciliation |
| `ARCHIVE_ATTEMPTS_BY_ARTICLE.csv` | ca33f0c3a8a45f69 | one row per archive attempt |
| `FULL_REGISTRY_QC.json` | e63ad7d43a89fe08 | full-registry checks and per-event counts |
| `TEXT_DIAGNOSTICS_RELEVANCE_PENDING.csv` | 71db84c78d2a0bd1 | report-only flags for relevance-pending texts |
| `NON_ARTICLE_PAGE_CANDIDATES.csv` | 832c75169de8ffa9 | pattern-flagged non-article pages, report-only |

**Scripts:**
- `scripts/v2_phase1/phase1_verification_20261124.py` with the subcommands `archive` and `registry` (read-only; added
  in this task);
- the established QC stage `scripts/v2_phase1/collect_v2_phase1_20261124.py qc <event>` plus `verify <label>`
  (unchanged code).

---

## A. Archive fallback reconciliation [VERIFIED]
- **Attempt rows:** 544 WAYBACK attempts for 544 unique articles, equal to the 544 eligible by the documented rule.
- **Accounted for exactly once:** no duplicates; no attempt on an ineligible article; no eligible article missed; no
  unknown article IDs; **0 consistency issues** (snapshot provenance, archived-HTML hashes, final QC state).
- **Outcomes:**

  | Outcome | Count | Meaning |
  |---|---:|---|
  | Recovered (OK) | **419** | archived page text extracted |
  | NO_ARCHIVE | 82 | no HTTP-200 capture on or before publication date + 2 days |
  | BLOCKED | 40 | the Internet Archive refused access (respected) |
  | PAYWALL | 3 | the archived page was itself a paywall teaser (not used) |
  | **Unresolved / pending** | **0** | no record remains RECOVERY_PENDING |

- **By event (OK / NO_ARCHIVE / BLOCKED / PAYWALL):**

  | Event | OK | NO_ARCHIVE | BLOCKED | PAYWALL |
  |---|---:|---:|---:|---:|
  | E001 | 17 | 8 | 1 | 0 |
  | E002 | 18 | 11 | 8 | 1 |
  | E003 | 215 | 38 | 16 | 0 |
  | E004 | 2 | 1 | 1 | 0 |
  | E005 | 3 | 1 | 0 | 0 |
  | E006 | 7 | 7 | 1 | 0 |
  | E007 | 42 | 6 | 0 | 0 |
  | E008 | 17 | 1 | 1 | 0 |
  | E009 | 78 | 8 | 8 | 2 |
  | E010 | 20 | 1 | 4 | 0 |

- **Capture timing** (capture date minus publication date): 0 days 76, 1 day 246, 2 days 96, and **−1 day: 1**
  (`A38c0a7462449ee53`, capture `20251110193745`). This is within the "on or before pubdate + 2 d" rule, but the
  capture predates the recorded publication date, so it goes to manual review.
- **Excluded failures** (never sent to the archive), final states:
  - robots.txt → TEXT_FAILED_ROBOTS: 482;
  - 404/410 → TEXT_FAILED_HTTP: 336;
  - HTTP 402 → TEXT_FAILED_PAYWALL: 35;
  - paywall teaser → TEXT_PARTIAL_TEASER: 29.

## B. Recovered-text QC, event by event [VERIFIED]
- **Method:** the established automated QC (`qc <event>`) ran on every TEXT_OK article not yet QC'd. That is exactly
  the 419 archive recoveries. A `verify` checkpoint followed each event.
- **Results:**

  | Event | QC'd | Automatically ineligible | → Relevance-pending | Checkpoint |
  |---|---:|---:|---:|---|
  | E001 | 17 | 0 | 17 | B22 valid, append-only |
  | E002 | 18 | 2 | 16 | B23 valid |
  | E003 | 215 | 35 | 180 | B24 valid |
  | E004 | 2 | 1 | 1 | B25 valid |
  | E005 | 3 | 0 | 3 | B26 valid |
  | E006 | 7 | 0 | 7 | B27 valid |
  | E007 | 42 | 11 | 31 | B28 valid |
  | E008 | 17 | 5 | 12 | B29 valid |
  | E009 | 78 | 10 | 68 | B30 valid |
  | E010 | 20 | 9 | 11 | B31 valid |
  | **Total** | **419** | **73** | **346** | 10 / 10 valid |

- **Checkpoints:** in `reports/v2_execution/phase1_collection_20261124/CHECKPOINTS.jsonl`; manifests in
  `data/processed/v2_phase1_collection_20261124/manifests/L1-L3_B22…B31_*.manifest.json`.
- **Automatic ineligibility:** existing logged rules only (LANG_NON_ENGLISH, TYPE_PRESS_RELEASE, NOT_AN_ARTICLE).
  "Relevance-pending" means **not yet screened**. It is not "relevant" and not "screening-eligible" (criteria are not
  frozen).

## C. Full-registry QC [VERIFIED]
- **Articles:** 5,653, all IDs unique and recomputable from `url_canonical`.
- **Discovery hits:** 5,690 (37 duplicate hits consolidated).
- **Multi-event articles (by URL):** 0. **Missing** pubdate, outlet or other required fields: 0.
- **Orphans:** 0 (hits, attempts, QC rows, language rows, snapshots).
- **Attempts:** exactly one PUBLISHER attempt per article (5,653) plus 544 WAYBACK attempts, 6,197 in total.
- **States:** no unfinished states (none remains FETCH_PENDING, RECOVERY_PENDING, TEXT_OK or AUTO_QC). Schema, FK and
  state-machine validation: **valid**.
- **Language:** one `lang_qc` row per auto-QC'd article (4,646): LANG_OK 4,048, non-target 366, uncertain 232.
- **Text provenance:** 4,675 articles have text, 4,256 from the publisher and 419 from the Wayback Machine. The
  method is recorded per snapshot.
- **Current QC-state distribution:**

  | State | Count | Reason codes |
  |---|---:|---|
  | RELEVANCE_PENDING | **4,082** | — |
  | INELIGIBLE | 564 | LANG_NON_ENGLISH 359; NOT_AN_ARTICLE 174; TYPE_PRESS_RELEASE 31 |
  | TEXT_FAILED | 978 | ROBOTS 482; HTTP 336; NO_ARCHIVE 122; PAYWALL 38 |
  | TEXT_PARTIAL | 29 | TEXT_PARTIAL_TEASER 29 |
  | **Total** | **5,653** | |

- **Exact duplicates (identical normalised bodies):** 110 clusters containing 397 articles. **5 clusters span more
  than one event** (see [ISSUE] 1). Near-duplicate and syndication grouping has **not** been run, because its
  thresholds are unfrozen.

## D. Population reconciliation (not a screening population)
| Level | Count |
|---|---:|
| 1. Discovery hits | 5,690 |
| 2. Unique collected articles | 5,653 |
| 3. Articles with retrieved text (publisher 4,256 + archive 419) | 4,675 |
| 4. Text passing automated QC, awaiting relevance screening (RELEVANCE_PENDING) | 4,082 |
| 5. Text failing or excluded by QC: INELIGIBLE 564 + TEXT_PARTIAL 29 | 593 |
| 5b. No usable text (TEXT_FAILED) | 978 |
| 6. Needing manual review: pattern-flagged non-article pages within level 4 (see [ISSUE] 1), plus 1 capture-timing case | ≥ 62 + 1 |
| 7. Not yet screening-eligible | all 4,082: the screening criteria (D-A…D-G) are not frozen |

Check: 4,082 + 564 + 29 + 978 = 5,653 ✓; 4,082 + 564 + 29 = 4,675 articles with text ✓.

## E. Event-level summary [VERIFIED]
| Event | Discovery hits | Unique articles | Text available | Publisher / archive | Relevance-pending | Auto-ineligible | Text failed | Teaser | Exact-duplicate copies* |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| E001 | 267 | 267 | 211 | 194 / 17 | 198 | 12 | 56 | 1 | 37 |
| E002 | 2,353 | 2,353 | 1,927 | 1,909 / 18 | 1,746 | 179 | 426 | 2 | 31 |
| E003 | 1,795 | 1,762 | 1,416 | 1,201 / 215 | 1,177 | 221 | 346 | 18 | 105 |
| E004 | 17 | 17 | 15 | 13 / 2 | 14 | 1 | 2 | 0 | 0 |
| E005 | 159 | 159 | 157 | 154 / 3 | 155 | 1 | 2 | 1 | 4 |
| E006 | 91 | 91 | 74 | 67 / 7 | 71 | 3 | 17 | 0 | 63 |
| E007 | 241 | 241 | 219 | 177 / 42 | 183 | 36 | 22 | 0 | 16 |
| E008 | 349 | 349 | 324 | 307 / 17 | 254 | 70 | 25 | 0 | 16 |
| E009 | 260 | 258 | 205 | 127 / 78 | 178 | 22 | 53 | 5 | 8 |
| E010 | 158 | 156 | 127 | 107 / 20 | 106 | 19 | 29 | 2 | 7 |
| **Total** | **5,690** | **5,653** | **4,675** | **4,256 / 419** | **4,082** | **564** | **978** | **29** | — |

\* Copies beyond the first in exact-body clusters, attributed to the first article's event. The E006 figure (63) is
dominated by the cross-event script-wall cluster ([ISSUE] 1), not by syndication.

## F. Issues requiring the researcher's attention
**[ISSUE] 1: non-article pages that passed automated QC (a QC-rule gap).**
- **The pages** [REPORT-ONLY pattern counts]: 62 relevance-pending publisher pages are script walls, bot checks or
  contact-for-full-text teasers (`NON_ARTICLE_PAGE_CANDIDATES.csv`):
  - 54 "JavaScript is disabled…", including one exact cluster of 52 across E003, E006, E008 and E010 from chron.com,
    sfgate.com and others;
  - 5 bot or access checks;
  - 3 teasers.
- **Other suspect clusters:** a site-navigation menu (6, across E001 and E002), and an unrelated story served under 4
  URLs from E002 and E003 (a body mismatch).
- **Why it slipped through:** the established QC treats any non-empty body without a paywall marker as text OK. No
  existing rule detects these pages.
- **Not corrected.** **Proposed QC-rule clarification (for approval):** treat script walls, bot checks and
  navigation-only bodies as **failed retrieval**, not as article text. Then decide whether they count as technical
  soft-blocks eligible for the restricted archive fallback, which would mean new archive requests (needs
  authorisation), or are closed as `TEXT_FAILED` / `UNREADABLE` / `BODY_MISMATCH` (existing codes).

**[ISSUE] 2: very short relevance-pending texts.**
- 112 have fewer than 50 words; 54 of them are the pages in Issue 1.
- The rest mix genuine short briefs (which QC protocol TX-2 says must *not* be excluded automatically) with junk (one
  page reads "Test Test") and short video captions that the URL-based video rule missed.
- This needs manual review or a clarified rule; no automatic exclusion was applied.

**[ISSUE] 3: page headline differs from the discovery title** [REPORT-ONLY].
- 151 relevance-pending texts; possible redirects or wrong pages.
- 225 relevance-pending pages contain a paywall marker but have 150 words or more, which may indicate partial text
  behind a soft paywall.
- Both are listed in `TEXT_DIAGNOSTICS_RELEVANCE_PENDING.csv`; neither was acted on.

**[ISSUE] 4:** 19 relevance-pending texts show encoding artefacts [REPORT-ONLY].

**[ISSUE] 5:** one archive capture predates the recorded publication date (A, above).

**[ISSUE] 6:** near-duplicate and syndication grouping is not yet run (thresholds unfrozen; QC protocol §12–13).

## G. Integrity and reproducibility
- **QC procedure:** collector stage `qc` (AUTO-QC-v1 rules; REL-2 key terms `REL2-KEYTERMS-v1-2026-11-24`; language
  detector langdetect 1.0.9, min_prob 0.90, min_chars 200, provisional); archive rules `ARCHIVE-FALLBACK-v1`.
- **Validation:** `v2_schema.validate_dir` valid; append-only checks passed at every checkpoint (B22–B31); raw-page
  and HTML hashes re-verified at each checkpoint.
- **Reproducibility:** the verification subcommands are read-only and deterministic on the frozen tables, and the
  audit files are hashed above.
- **Not done (by instruction):** screening-population freeze, sampling, scope cards, package rebuild, screening,
  Phase 2.

## H. Is collection and text QC complete enough for the next stage?
- **Collection, retrieval, archive fallback and automated QC: complete and verified.** Every article has a final
  state with a reason code, and nothing is pending.
- **Not yet sufficient for screening.** [ISSUE] 1 needs a decision first. Otherwise about 62–72 non-article pages
  would enter the screening queue as articles, and the screening tool offers only relevance codes to reject them.
  [ISSUE] 2–3 should be decided at the same time.
- **Remaining blockers before screening:** the screening criteria decisions (D-A…D-G), and near-duplicate and
  syndication grouping.
