# Addendum A1 to the Critical Design Consolidation — Single-Annotator Correction and Phase 1A Proposals (2026-11-24)

> **CORRECTION ADDENDUM.** It amends, and does not replace,
> `BEYOND_ENTROPY_V2_CRITICAL_DESIGN_CONSOLIDATION_AND_PILOT_READINESS_2026-11-24.md` (left unchanged).
> - Narrow scope: the annotator assumption, the Pilot 1B design, construct roles, minimal codebook revisions, and the
>   Phase 1A install and data-layer proposals.
> - Nothing installed, implemented or executed.
> - The GDELT audit, V1 and research data were not touched.

## 1. Corrections to the consolidation report
| Item in the report | Correction |
|---|---|
| "3 annotators", D-08 recruitment, consent, payment, ethics; three-person calibration; full crossing; third-annotator adjudication; inter-annotator reliability in Pilot 1B | **Withdrawn.** Only **one annotator (the researcher)** is available, and no recruitment will happen. Inter-annotator reliability is **not achievable** in V2 |
| §2 "Trafilatura not installed (system, `.venv`, `.venv-1`)" | **Incomplete.** A fourth environment, `venv/` (the V1 extraction environment, Python 3.14.7), has **trafilatura 2.2.0**, lxml 6.1.3 and requests 2.34.2 (verified read-only with `pip list`). The extractor is therefore available. The open decision is *which environment V2 uses*, not *whether to install* |

## 2. Methodological consequences (stated plainly)
1. **Protocol amendment required.** Protocol draft-0.5 §8 (≥ 2 external annotators, fully crossed) and the Recovery
   Design §E cannot be met. This is a **documented deviation** for V2.
   - The v1.0 §M Phase 2 completion criterion ("reliability evaluated per construct") becomes **"intra-annotator
     stability evaluated per construct; inter-annotator reliability not assessable"**.
   - To be recorded in plan v1.2 and the ledger once accepted.
2. **What can still be claimed:** effects of S/D/RS **as measured by one trained annotator applying a frozen,
   span-evidenced codebook**. It cannot be claimed that the constructs are reproducibly measurable by others.
3. **The researcher's blindness:**
   - **V2 corpus:** these are new articles never seen with labels, so the researcher may annotate them. This is
     consistent with Recovery Design §E1: "On new, unseen material … the researcher may annotate as one of the raters,
     provided blindness is documented."
   - **Familiarity from QC:** the researcher will have seen some articles during QC relevance screening. Mitigation:
     the QC screen uses the headline and lead only where possible, annotation starts ≥ 7 days [P] after QC, and the
     order is randomised.
   - **E1 benchmark items:** the researcher builds the classifier pipeline, so blinding to veracity and predictions
     must be **procedural**. Packets are produced by script with text only, the analysis code displays no item-level
     labels or predictions before the annotation is locked, and strata are hidden and interleaved.
   - **The hypothesis:** the researcher knows it and **cannot be blinded** to it. The confirmation-bias risk is
     mitigated, not removed (§4).
4. **AI labels never become ground truth** (unchanged). No AI pre-annotation, and AI output is never used as a second
   rater.

## 3. Construct roles under the single-annotator design (proposal)
| Construct | Role | Condition |
|---|---|---|
| S_head, S_body, D (D analysed binary D > 0 per the v1.1 R4 collapse list, if adopted before the freeze) | **confirmatory measures for P1 (Phase 6 E1)**, labelled "single-annotator measures" | intra-annotator α ≥ 0.800 with CI lower bound ≥ 0.667 on the repeat subset [P, project rule mirroring A2], **and** evidence-span completeness = 100 % for scores ≥ 1. If not met, the construct becomes **exploratory** |
| RS R1–R4 | **exploratory** (Phase 5 mandatory; development and validation via external convergent checks such as PARC and NewsClaims, plus intra-annotator stability) | new construct, no independent rater |
| F1–F5 | **exploratory** (Phase 2/4; ABS framing component) | already secondary and not in P1; F drop rule replaced by an intra-annotator stability rule |
| ABS, RS proxies | validated against the single-annotator labels, with that label provenance stated (criterion = one trained rater) | — |

**Why this is not an arbitrary reduction.** P1/P2 depend only on S and D (v1.1 R1). Confining confirmatory status to
them concentrates the strongest controls (repeat coding, full spans, optional external anchoring) where the inference
needs them.

## 4. Pilot 1B — single-annotator design (replaces the 3-annotator Pilot 1B)
| Element | Design |
|---|---|
| Annotator | the researcher, with an annotation-conditions log per session (date, duration, breaks, `seen_before`, AI tools = none) |
| Self-calibration | 15 training units from the pilot frame (not analysed). Ambiguities logged as numbered change requests → codebook v0.6.x → **freeze before the formal pilot** |
| Formal pilot | 40 units (both pilot events, random from the frame, with π), all constructs, structured workbook, evidence spans |
| Repeat annotation | a random 20 of the 40 (stratified by event), re-annotated after a **≥ 14-day gap** [P] with new item IDs, a new random order and no access to the first-session workbook (stored outside the working folder until the repeat is done) |
| Intra-annotator analysis | Krippendorff α (ordinal or nominal) between sessions per construct, with a bootstrap CI; mean shift (systematic drift); per-category agreement; span overlap |
| Optional external anchoring (S_head) | the researcher annotates S_head on 50 Webis-Clickbait-17 article headlines, blind to the crowd ratings (already downloaded and audited) → Spearman with the 5-rater crowd mean. This is an **independent human comparison on an adjacent construct**: not reliability, but the only independent check available |
| Time | per-item minutes recorded per construct block (S/D, F, RS) |
| Workload (assumption, to be measured) | about 75 units × 6–9 min ≈ **8–11 h**, plus 50 Clickbait headlines × ~1 min |

**Go / no-go (single-annotator; all PROVISIONAL):**
- **GO:** S_head, S_body and D intra-annotator α ≥ 0.800; spans complete; median time per unit compatible with the
  E1 workload.
- **GO WITH REVISIONS:** α 0.667–0.800 → wording fixes, then a short second repeat.
- **REPEAT:** α < 0.667 for any primary construct after revision.
- **STOP / REDESIGN:** a primary construct stays < 0.667 after two revision cycles. It then becomes exploratory, and
  P1 is restricted to the constructs that pass.

**Limitations of repeat annotation** (to be stated in all reports):
- it measures **stability, not reproducibility**;
- memory of earlier judgements inflates agreement;
- systematic personal bias is repeated, not detected;
- a gap of ≥ 14 days only reduces memory effects;
- it cannot substitute for independent annotation.

## 5. Minimum codebook revisions before the single-annotator pilot (v0.6)
Required (from the earlier W-list), kept to what the single-annotator design needs:
1. **S_head two-step device tree** (W1).
2. **S_body count- and position-based tree** (W2).
3. **`central_claim` field** (W3).
4. **D mismatch checklist** (W4).
5. **D collapse timing per v1.1 R4** (W14).
6. **Evidence spans required for every score ≥ 1** on S_head, S_body and D. This is stricter than draft-0.5 and is
   justified because no second annotator exists, so spans are the audit trail for a later external check.
7. **Part C (RS R1–R4)** with spans and NA rules (W15), marked exploratory.
8. **`seen_before`** and an **annotation-conditions log**.
9. **Unit wording** for V2 syndication groups (W13).
10. **Part B single-annotator section:** repeat-annotation rules and the intra-annotator stability rule replacing the
    rule A2 inter-annotator use.

Deferred (exploratory constructs, not blocking): F2, F3 and F5 wording (W6, W7, W9) and the quotation "restated"
clarification (W5). These may be included if cheap.

**Removed as not applicable:**
- three-person calibration;
- the inter-annotator α gate;
- third-annotator adjudication. With one annotator there are no disagreements to adjudicate. "Adjudication" becomes
  the researcher's own **review of repeat-session discrepancies**: logged, with the first-session labels kept as the
  analysis labels and discrepancies reported (rule fixed before the repeat [P]).

## 6. Updated blockers
**Phase 1A (unchanged list; one item re-scoped):**
1. GDELT audit completion and summary.
2. Source and slicing decision.
3. Two pilot events.
4. **The extraction environment decision** (re-scoped: Trafilatura exists in `venv/`).
5. The language-identification tool.
6. The minimal data layer.
7. The pilot protocol freeze.

**Pilot 1B:**
- **B1:** accept the single-annotator amendment (§2–3).
- **B2:** codebook v0.6 minimal revisions (§5).
- **B3:** fix the repeat-annotation rules (gap, subset, analysis-label rule).

Recruitment and ethics for external annotators are **no longer blockers**. Annotating news articles oneself involves no
human participants. Confirm the institutional policy only if the thesis regulations require it.

## 7. Phase 1A proposals (nothing installed or implemented yet)

### 7.1 Packages
| # | Package (exact pin) | Why | Environment | Effect on existing dependencies |
|---|---|---|---|---|
| 1 | `trafilatura==2.2.0` + its dependency set pinned exactly as in `venv/`: `lxml==6.1.3`, `lxml_html_clean==0.4.5`, `courlan==1.4.0`, `htmldate==1.10.0`, `jusText==3.0.2`, `charset-normalizer==3.5.1`, `dateparser==1.4.3`, `tld==0.13.2`, `urllib3==2.7.0`, `certifi==2026.7.22`, `requests==2.34.2`, `python-dateutil==2.9.0.post0`, `pytz==2026.3.post1`, `tzlocal==5.4.4`, `tzdata==2026.4`, `regex==2026.9.10`, `babel==2.18.0`, `idna==3.19`, `six==1.17.0` | HTML-to-text extraction, the **same version as V1**, so V1 and V2 texts are comparable | **new isolated environment `.venv-v2/`** (Python 3.14.7, the system interpreter) | **none**: `venv/`, `.venv`, `.venv-1` and the system Python are untouched |
| 2 | `langdetect==1.0.9` | language identification for QC LG-2. Pure Python, so it installs on Python 3.14 without compiled wheels. Deterministic with `DetectorFactory.seed = 0`. Returns probabilities, used for a τ_lang confidence check | `.venv-v2/` | none |
| — | Alternatives considered | `lingua-language-detector` (often more accurate on short texts; wheel availability for Python 3.14 **unverified**); fastText lid.176 (needs a compiled package + a model download); pycld2 (C extension) | — | — |

**Alternative with zero installs:** run extraction with the existing `venv/` (the V1 environment, unchanged) and do
language identification by another route. This is not recommended. It would either require installing `langdetect`
into the V1 environment (modifying V1) or leave QC LG-2 unimplemented.

### 7.2 Minimal data layer (architecture A1–A4 + a pure-Python near-duplicate module; standard library only, runs on the system Python 3.14.7)
| New file | Content |
|---|---|
| `scripts/v2_data/v2_schema.py` | table specifications for the pilot tables (events, query_specs, discovery_requests, discovery_hits, outlets, articles, retrieval_attempts, text_snapshots, qc_states, eligibility_decisions, content_clusters, near_dup_candidates, dedup_decisions, sample_draws): columns, types, enums, primary and foreign keys, append-only flags |
| `scripts/v2_data/v2_validate.py` | CLI validator: headers, types, enums, PK uniqueness, FK integrity, append-only supersession rules, hash re-check against manifests, legal QC state transitions; non-zero exit on failure |
| `scripts/v2_data/v2_urls.py` | URL canonicaliser (versioned rule list: host case, `www.`, fragments, tracking parameters, trailing slash, AMP → canonical given HTML) + `article_id` derivation |
| `scripts/v2_data/v2_text_ids.py` | `content_cluster_id` / `input_group_id`, using the V1 definitions from `scripts/reconcile_phase4_labels.py` (`normalize`, `digest`), loaded read-only by path; V1 file unchanged |
| `scripts/v2_data/v2_neardup.py` | character 5-gram shingling + MinHash + LSH candidate pairs (pure Python, seeded); **thresholds not set** (τ from the pilot) |
| `scripts/v2_data/v2_manifest.py` | manifest builder and freeze checker (SHA-256, row counts, schema version, git hash, parent manifests) |
| `scripts/v2_data/tests/test_v2_data.py` + `tests/fixtures/` | unit tests on **synthetic** fixtures only (`SYN-` IDs, example.org domains): valid fixtures pass, corrupted fixtures fail; canonicaliser cases from QC §24; cluster-ID equality with the V1 function on synthetic text |

**Files modified:** none. Data root `data/v2/`: **not created** until the pilot runs.

### 7.3 Risks and rollback
| Risk | Mitigation | Rollback |
|---|---|---|
| A package fails to install on Python 3.14 (wheel unavailability) | the same versions already installed successfully on 3.14.7 in `venv/` (verified); `langdetect` is pure Python | stop; report; no other environment touched |
| Accidental installation into an existing environment | create `.venv-v2/` first; install with an explicit `.venv-v2/Scripts/python.exe -m pip install …` and a pinned requirements file `env/v2_requirements.lock.txt` (new) | delete `.venv-v2/` (with your approval) |
| `.venv-v2/` is not git-ignored (`.gitignore` covers `.venv/` and `venv/` only) | it would show as untracked; never staged | add an ignore entry only with your approval; otherwise leave it |
| langdetect misclassifies short or mixed texts | probability threshold τ_lang + HOLD state; pilot accuracy check on a sample | swap the tool before the protocol freeze |
| Data-layer bugs | synthetic tests before any real use; validator mandatory before each freeze | the new files are self-contained; removable (with approval) without affecting anything else |

## 8. The single next decision
**Approve, modify or reject the Phase 1A environment and data-layer proposal (§7):**
- create `.venv-v2/` with the pinned `trafilatura==2.2.0` dependency set + `langdetect==1.0.9`;
- implement the seven new `scripts/v2_data/` files with synthetic tests.

The single-annotator amendment (§2–3) and the v0.6 codebook revisions (§5) follow as the next Pilot 1B decisions.
