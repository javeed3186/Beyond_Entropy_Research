# Beyond Entropy V2 — Remaining-Phases Master Execution Protocol

**Version:** 1.0 · **Date:** 2026-11-24 · **Status:** execution protocol. It is **not** the pre-registration (S1):
values marked **[U]** must be fixed in S1 before the data they concern are seen.

**Scope and authority:**
- **Covers:** everything from Phase 1 completion to final reporting.
- **Consolidates (originals unchanged):**
  - plan v1.0 + v1.1;
  - Addendum A1 (single annotator);
  - the critical-design consolidation;
  - the QC protocol;
  - the sampling design;
  - the dataset architecture;
  - the Phase 2 annotation audit;
  - the T2/T3 acquisition reports;
  - codebook draft-0.5.
- **Where this document and an older one conflict, §0.3 states the resolution.** A resolution marked **[DECIDE]**
  needs the researcher.
- **§10 is the primary execution tracker.** The task log in `reports/v2_execution/V2_EXECUTION_TRACKER.md` stays as
  history (§0.3, C14).

**Tags:**
- **[V]** verified in the repository today;
- **[A]** approved earlier (source named);
- **[R]** recommendation of this protocol;
- **[U]** a value to fix in S1;
- **[E]** an estimate, not a fact (§8 says how to measure it);
- **[DECIDE]** a researcher decision.

---

## 0. Ground truth and consolidated decisions

### 0.1 Verified state (2026-11-24)
- **[V] Events:** `event_list.csv` holds 10 events, E001–E010. **All are V1 events.** No other V2 event register
  exists.
- **[V] Acquisition:** Media Cloud discovery is approved, with publisher retrieval and a Wayback fallback for
  technical failures (T3 report).
  - **Collections:** 9272347 + 34412234, fixed.
  - **Windows:** anchor date → anchor + 6 days.
  - **Status:** Batch 0 (query planning) is running. No V2 article data has been collected yet.
- **[V] Tooling:** the Phase 1A data layer is in place, with the short-text dedup fix applied and 50/50 tests passing.
  The collector `scripts/v2_phase1/collect_v2_phase1_20261124.py` has these stages: plan, discover, register,
  registry, retrieve, qc, verify. **Not yet written:** the archive, dedup, screening and frame stages.
- **[V] Internet Archive terms:** not verifiable by script (the page renders only with JavaScript). The researcher
  must check them before the archive stage.
- **[V] Annotation:** one human annotator, the researcher. Inter-annotator reliability is **not achievable** (A1).
- **[V] Benchmarks:**
  - The D-B benchmarks (FakeNewsNet, BuzzFeed-Webis) are **not acquired**. Their licence audit (tracker V2-P1-T4)
    has not started.
  - The external datasets PARC 3.0, NewsClaims, XSum-faithfulness and Webis-Editorials-16 are **not audited**
    (V2-P1-T5).
  - Webis-Clickbait-17 is downloaded and audited; its licence is open.
- **[V] Compute:** GPU access (S-9) is an unresolved external requirement.
- **[V] RQ (Recovery Design §A):**
  - **RQ2a (diagnostic):** among predictions that entropy-based selection would accept, are human-measured
    presentation features associated with error beyond entropy, predicted class, topic, source and length?
  - **RQ2b (interventional, conditional):** does proxy-informed filtering improve test-time adaptation over
    entropy-only selection at matched retention?

### 0.2 Decisions carried forward unchanged [A]
- **Sampling:** two sampling systems, S-C (news corpus D-C) and S-B (benchmark predictions D-B).
- **Units and design:** the syndication group is the independence unit. Event strata; outlet cap k [U]; inclusion
  probabilities recorded.
- **Confident set:** the entropy threshold is fixed on target-dev; L = the q-quantile.
- **Data integrity:** the append-only architecture and freeze manifests; the QC state machine and reason codes; no
  veracity at QC.
- **Confirmatory registry (v1.1 R4):** P1, P2, P4 (S/D block), P3, the RS family, E2-P5. Everything else is
  exploratory. Holm within families. A deviations log turns affected tests exploratory.
- **Collapse rules:** before the codebook freeze only, from the pre-registered list. **Never** after the
  reliability/stability round.
- **RS:** the Reasoning-and-Substantiation profile R1–R4, kept separate. A composite only by the v1.1 R2 rule. No
  veracity criterion.
- **ABS:** the Attention-Bias Score, a **profile vector** of validated proxies (S_head, S_body, D-pair; F only if it
  passes). A combined score exists only as the Phase 6 risk score.
- **Shift conditions:** C0–C4. **C1 (source-held-out) is primary**; label schemes are never pooled.
- **E2:** conditional. Prerequisites per v1.1 R5; never presented as a test of P5 if they fail.
- **AI labels:** never ground truth, never a second rater, no AI pre-annotation.

### 0.3 Contradictions found and their resolution
| # | Contradiction | Resolution |
|---|---|---|
| C1 | v1.0 C1: "paginated **GDELT** retrieval by day-window" | **Superseded [A]:** Media Cloud (T2/T3, approved 2026-11-24) |
| C2 | v1.0 C1 and sampling §5.4: **≥ 20 events** (target ≥ 30); the existing list has **10**, and collection is restricted to it | **[DECIDE] D-1** (§11). The protocol is written for 10 events. Consequences: event-level inference is descriptive only; leave-one-event-out has 10 folds; no event random-effect variance is estimated (§3) |
| C3 | Sampling §10 / consolidation C12: "**V1 events never in V2 test sets**"; every D-C event is a V1 event | **[DECIDE] D-2.** [R] narrow the rule to its rationale: no V1 **record** (URL or content hash) enters V2; no V1-trained model is evaluated on D-C. D-C leave-event-out tests are then allowed, with "events previously studied in V1" stated as a limitation. The rule stays absolute for D-B |
| C4 | v1.0 C1: "fixed random sample per event-day from the complete pool"; QC §18: two-stage human screening | Consistent if Stage-2 screening runs in random order within event-day strata with a recorded stopping rule (§1.3). Adopted |
| C5 | v1.1 R1/R6 "850–950 double-annotated items, 550–800 annotator-hours"; consolidation §12 "third annotator for E1; full crossing" | **Superseded** by A1 (single annotator) and consolidation C2 (850–950 withdrawn). E1 n comes from simulation **and** the time budget (§2.8, §6.1) |
| C6 | A1 §4: repeat subset n = 20; gate α ≥ 0.800 **and** CI lower bound ≥ 0.667 | **The sample size is the defect (§2.6, simulation); the thresholds are fine.** [R] keep the gate, n_rep ≥ 80 (120 preferred); **[DECIDE] D-3** |
| C7 | QC §1/§17: double relevance screening on ≥ 20 %; QC §22: "two independent screeners" set the [C] thresholds | Impossible with one person. Replaced by an intra-rater re-screen (§1.3) and single-researcher threshold setting, documented as a limitation |
| C8 | v1.1 R2: content validity by **2 domain experts** | Their availability is unverified. **[DECIDE] D-4** (§5.2) |
| C9 | v1.0 C3: mixed models with random intercepts (outlet, content cluster), event implicit | Event as a **fixed** effect (10 levels; §3). Outlet random intercept kept |
| C10 | QC §7: Wayback capture **on or before pubdate + 2 days**; CC-NEWS as a third tier. T3 used the closest capture; CC-NEWS is not in the approved workflow | The archive stage must enforce ≤ pubdate + 2 days; a later capture → `ARCHIVE_TOO_LATE`. CC-NEWS is dropped (limitation) |
| C11 | QC TX-2: N_min [C] from the pilot; the collector flags `SHORT_TEXT` < 150 words | Consistent: a flag, not an exclusion. N_min is fixed at M1.6 from the length distribution, not by tuning |
| C12 | Codebook Part B §5.4: D collapse decided on the final sample; v1.1 R4 forbids post-freeze collapse | v1.1 R4 governs (consolidation C1). Record in v0.6 |
| C13 | Tracker S-3 row: "3 annotators" | Outdated (A1). Correct the tracker when it is next edited |
| C14 | Tracker task IDs V2-P1-T2/T3 ("sampling design", "collector + pilot") vs the report IDs V2-P1-T2/T3 (Media Cloud feasibility, acquisition validation) | ID collision. [R] the tracker log keeps history; new work uses the §10 milestone IDs only |

---

## 1. Phase 1 completion and dataset freeze

### 1.1 Pipeline order (fixed)
1. discovery;
2. registry;
3. publisher retrieval;
4. archive fallback (after the IA terms check);
5. automated QC;
6. exact-cluster collapse;
7. near-duplicate candidates;
8. **human relevance screening (Stage 2)**;
9. syndication review;
10. frame build;
11. freeze.

Screening comes **before** syndication review, so that time is spent only on units that can enter the frame. Exact
copies are screened **once**: the decision applies to the whole content cluster.

### 1.2 Completion checklist
Class:
- **M** machine-verifiable;
- **H** human decision;
- **J** research judgment;
- **F** fatal if failed;
- **L** documentable limitation.

| # | Item | Criterion | Class |
|---|---|---|---|
| 1 | Event coverage | all 10 events: discovery `_COMPLETE` marker; pages = ceil(count/100); no unlogged gaps | M; F if any event is missing |
| 2 | Query documentation | `QUERY_CHOICES.json` with both variants, counts, samples, the pre-specified rule outcome and its rationale; the query never changed after collection, or a deviation logged | M + J |
| 3 | Raw responses | every `discovery_requests.raw_path` exists and its SHA-256 matches; every saved HTML matches `html_sha256` | M; F |
| 4 | Provenance | every text snapshot has `source_method` ∈ {PUBLISHER, WAYBACK} and an `attempt_id`; every WAYBACK snapshot has a `capture_id` ≤ pubdate + 2 d | M; F |
| 5 | Text completeness | funnel per event: discovered → fetched → TEXT_OK / PARTIAL / FAILED (by reason code); teaser stratum size | M; L |
| 6 | Language | a `lang_qc` row for every TEXT_OK; non-English = INELIGIBLE (LANG_NON_ENGLISH), kept in the registry; uncertain → shown to the screener | M |
| 7 | Type rules | press-release domains, video paths: rule decisions with a rule ID | M |
| 8 | Relevance | every unit that enters the frame has a HUMAN relevance decision; the screening order and stopping are logged | H; F if missing |
| 9 | Exact duplicates | identical normalised bodies share `content_cluster_id`; canonical-URL duplicates merged | M |
| 10 | Near-duplicates | LSH run; τ_low/τ_high fixed and recorded (§1.4) before any merge | M + J |
| 11 | Syndication | every merge has a `dedup_decisions` row; cross-event and short-text pairs only with HUMAN basis; groups built only from decisions | M + H |
| 12 | Outlet diversity | per event: n outlets, top-5 share, HHI; the outlet cap k [U] applied in the frame draw | M; L |
| 13 | Event imbalance | frame size per event; events below m_min [U] are reported, not dropped | M; L |
| 14 | Missingness | failures by outlet, event and method; who is missing (paywall outlets) | M; L |
| 15 | URL / metadata integrity | `article_id` recomputes from `url_canonical`; FKs hold; original URLs preserved in `urls_seen` | M; F |
| 16 | Schema | `v2_schema validate` passes on all tables | M; F |
| 17 | Reproducibility | the frame rebuilds from the frozen tables plus the seed to an identical hash; `REPRODUCE` notes list commands and environments | M; F |
| 18 | Freeze | manifest (file SHA-256, rows, schema version, code hash, parents); `FREEZES.csv` row; append-only check against earlier checkpoints | M; F |
| 19 | Approval | the researcher signs off the funnel, limitations and frame summary (one page) | H |

**Fatal blockers** are rows 1, 3, 4, 8, 15, 16, 17 and 18. Anything else that fails is documented as a limitation,
with its numbers, and does not block the freeze.

### 1.3 Single-researcher relevance screening (Stage 2)
**Goal:** a defensible REL-1 decision per unit, with minimal reading. The pre-screen never excludes (QC REL-5).

**Unit and order:**
- **Unit:** one representative per exact content cluster.
- **Order:** units are drawn in **random order within event × event-day strata**, using a recorded seed. The order is
  set by script before screening starts.

**Stopping rule:** screen each stratum until its INCLUDE target is reached **or** the stratum is exhausted.
- **Targets:** from the Phase 2 allocation (proportional to frame size, minimum m_min [U]).
- **Inclusion probability:** recorded as (screened units ÷ Stage-1 pool) per stratum. Unscreened units stay outside
  the frame with state RELEVANCE_PENDING, and their number is reported.

**What the researcher sees** (an HTML or CSV packet produced by script):
- the **event card:** event name, defining who, what and where, and the window;
- a blinded random `screen_id`;
- the headline;
- the **first 3 paragraphs**;
- an "expand full text" control, used only when the lead does not settle REL-2.

**What is hidden:**
- outlet name, URL and domain;
- retrieval method (publisher or archive);
- pre-screen pass/fail;
- language score;
- other units of the same cluster;
- any construct, veracity or model information.

Key-term highlighting is **off**. It speeds reading but anchors the decision on keywords, which REL-5 rejects.

**Decisions** (one click plus a reason):

| Decision | When | Code |
|---|---|---|
| INCLUDE | the event is the main subject (REL-1); REL-2 holds; follow-ups count (REL-3) | — |
| EXCLUDE | off-event; passing mention; multi-story round-up; non-article; press release missed by the rules | REL_OFF_EVENT, REL_PASSING_MENTION, REL_MULTI_STORY, NOT_AN_ARTICLE, TYPE_* |
| UNSURE | cannot decide from the lead | → second-look queue |

**Ambiguity:**
- **Second look:** UNSURE units are revisited in a **separate session ≥ 24 h later**, with the full text.
- **Still unsure:** the unit stays **HOLD**. It is not in the frame, is counted in the funnel, and is never forced
  into INCLUDE or EXCLUDE.
- **Multi-event:** QC §14 (headline-named event wins; a tie → HOLD).

**Recording:**
- **Workbook fields:** `screen_id`, decision, code, optional note (≤ 1 line), session ID, start and end timestamps.
- **Import:** a script imports these as `qc_states` rows with `decided_by=HUMAN` and `reviewer_role=R1` (pseudonymous).
  It also records the seconds per unit and the expand-used flag.
- **Corrections:** only as superseding rows with a note.

**Uncertainty with one screener:**
- **Intra-rater re-screen:** a random 10 % of screened units, minimum 50 [U], re-screened after ≥ 7 days. They are
  interleaved, have new `screen_id`s, and the earlier decisions are not visible.
- **Report:** percent agreement and Cohen's κ with CIs, labelled **"intra-rater screening consistency"**. **Never**
  called inter-rater reliability.
- **First decision stands:** discrepancies are logged; the first decision is the analysis decision (rule fixed before
  the re-screen).

**Pre-screen audit:** report the sensitivity and specificity of the automated REL-2 pre-screen against the human
decisions. This is descriptive only; it never replaces screening.

**Blindness for Phase 2:** screening shows only the headline and lead. Annotation of a unit starts ≥ 7 days after it
was screened (A1 §2.3). `seen_before` is recorded.

### 1.4 Dedup thresholds without a two-screener pilot
- **Inputs:** τ_low and τ_high are set **once**, from the Jaccard distribution of LSH candidate pairs on the full
  collected pool. The researcher reviews a stratified sample of pairs across similarity deciles (e.g. 10 per decile
  [U]).
- **τ_high:** the lowest decile in which all reviewed pairs are the same story from the same originator.
- **τ_low:** the highest decile with no same-story pairs.
- **Record:** the values are written to a dated, hashed file **before** any merge. They are fixed once and never tuned
  per event.
- **Automatic merges:** only EXACT_DUPLICATE, or NEAR_DUPLICATE_PROPOSED with a shared wire byline (QC §13). Every
  other merge is HUMAN.
- **Never merged:** different updates of one story (the T3 UPI case), or same-event articles that are not the same
  text.

### 1.5 Freeze
- **Tags:** `L1_v1` (registry); `L2_v1` (QC); `L3_v1` (dedup and syndication); `L4_frame_v1` (frame and draws, frozen
  **before** any annotation).
- **After a freeze:** corrections create a new tag, and analyses cite the tag.
- **Phase 1 = COMPLETE** only when every F row passes and the researcher has approved row 19.

---

## 2. Phase 2 — annotation and measurement (single annotator)

### 2.1 Excluded by design
Recruitment, three-annotator designs, full crossing, third-party adjudication and inter-annotator agreement claims are
all excluded. **Wording used in every report:** "single trained annotator applying a frozen, span-evidenced
codebook".

### 2.2 Codebook finalisation (v0.6)
- **Minimum changes** (A1 §5; nothing else):
  - S_head two-step device tree;
  - S_body count-and-position tree;
  - the `central_claim` field;
  - D mismatch checklist;
  - D collapse timing;
  - **spans for every score ≥ 1** on S_head, S_body and D;
  - Part C (R1–R4) with spans and NA rules, marked exploratory;
  - `seen_before` and the conditions log;
  - unit wording for syndication groups;
  - a Part B single-annotator section.
- **Versioning:**
  - v0.6 → v0.6.x during self-calibration (numbered change requests);
  - frozen as **v0.7 before the formal pilot** (hash in the ledger);
  - any change after the freeze is a new version; labels are never pooled across versions.

### 2.3 Pilot and calibration
1. **Self-calibration:** 15 units from pilot strata, not analysed. Ambiguities → change requests → v0.6.x.
2. **Freeze v0.7.**
3. **Formal pilot:** 40 units (random from the frame, with π), all constructs, with timing.
4. **Repeat:** §2.6.

**Pilot outputs:**
- minutes per construct block;
- category distributions (these feed the simulation);
- span completeness;
- change-request count.

### 2.4 Annotation procedure
- **Packets:** produced by script.
  - **Content:** headline and body only; blinded `item_id`; random order.
  - **Withheld:** outlet, URL, date, event name (where the text allows), veracity, predictions, entropy, stratum, proxy
    outputs.
  - **D-B items:** interleaved across strata; analysis code is locked to show no item labels before the annotation
    lock (A1 §2.3).
- **Order per item:**
  1. central claim;
  2. S_head (headline only, body hidden first);
  3. body: S_body, D;
  4. F1–F5;
  5. R1–R4.

  Spans and a one-line rationale go in **before** moving on.
- **Missing or ambiguous:**
  - INSUFFICIENT_BODY (teasers);
  - NA rules for R3;
  - an `uncertain` tick per construct (kept as data, never resolved by guessing later).
- **Conditions log per session:** date, start and end, breaks, fatigue (1–3), AI tools = none, `seen_before`
  count.
- **Sessions:** ≤ 90 minutes [R]. Recording time per item makes drift checks possible.

### 2.5 Locking and validation
- **Per batch:** a validator checks:
  - every required field is present;
  - spans exist for scores ≥ 1;
  - values are within scale;
  - the codebook version is constant.

  Then the batch file is hashed into a manifest and moved to read-only `locked/`.
- **Corrections:** append-only rows with a reason. Analysis reads only locked manifests.

### 2.6 Intra-annotator stability: critical re-assessment
**Problem with A1's rule (n = 20; α ≥ 0.800 and CI lower bound ≥ 0.667).** A synthetic simulation (2 sessions,
percentile bootstrap, 200×200 replications; no project data) gave:

| True stability | Scale / prevalence | n = 20 | n = 40 | n = 80 | n = 120 |
|---|---|---|---|---|---|
| 0.80 | 3-cat ordinal, balanced | pass 0.32, CI width 0.49 | 0.26 / 0.38 | 0.43 / 0.27 | 0.49 / 0.22 |
| 0.85 | same | 0.42 / 0.42 | 0.52 / 0.31 | 0.70 / 0.24 | 0.82 / 0.20 |
| 0.90 | same | 0.57 / 0.29 | 0.68 / 0.27 | 0.92 / 0.19 | 0.98 / 0.16 |
| 0.85 | D-like, 85 % zeros (binary) | 0.48 / degenerate (3/200 undefined) | 0.34 / 0.40 | 0.48 / 0.33 | 0.62 / 0.26 |

(Each cell: pass rate / median CI width; the n = 20 cell for binary D-like has a degenerate CI. Script:
`<scratchpad>/alpha_sim/alpha_sim.py`, [E], illustrative.)

A follow-up run at n = 80 compared the **lower-bound-only** rule with the two-part rule. Pass rates were almost
identical:

| Scale | True 0.70 | 0.80 | 0.85 | 0.90 |
|---|---|---|---|---|
| Balanced 3-cat | 0.10 / 0.07 | 0.46 / 0.46 | 0.72 / 0.71 | 0.94 / 0.94 |
| Binary D-like | 0.07 / 0.07 | 0.30 / 0.30 | 0.48 / 0.48 | 0.70 / 0.70 |

(Each cell: lower-bound-only pass rate / two-part pass rate.)

**Conclusions:**
- **The defect is the sample size, not the thresholds.**
- **At n = 20:** CI widths are 0.3–0.7. A truly stable annotator (0.85) fails about half the time. For low-prevalence D
  the bootstrap degenerates.
- **The two-part rule is harmless at n ≥ 80,** because a lower bound ≥ 0.667 almost implies α ≥ 0.80. Passing about
  half the time at a true 0.80 is the intended meaning of a 0.80 threshold.
- **Even at n = 80,** a 0.85-stable annotator passes only about 70 % of the time on balanced constructs, and about
  50 % on rare binary D.

**[R] revised rule (D-3): keep the approved thresholds and enlarge the repeat sample.**
1. **Repeat sample:** n_rep ≥ **80** for the primary constructs (S_head, S_body, D); **120 if time allows** (a pass
   rate of about 0.8 at a true 0.85, balanced). This is about 8–18 h [E] (§2.8).
   - **Timing:** spread across the annotation period, with **repeats embedded unannounced** in normal batches. This
     also gives drift evidence.
   - **Conditions:** ≥ 14-day gap, new IDs, first-session labels sealed (hashed, outside the working folder).
2. **Gate (unchanged from A1):** α ≥ 0.800 **and** 95 % CI lower bound ≥ 0.667, plus 100 % span completeness.
   - Report the realistic pass probability above alongside the verdict, so that a FAIL at modest n is not
     over-interpreted.
3. **D:**
   - **Metrics:** α on the binary D (collapse adopted before the freeze) plus **positive-specific agreement** with a
     CI.
   - **Too few positives:** if the repeat sample has < 15 D-positive items [U], D stability is **"not estimable"** and D
     is exploratory.
   - **No enrichment:** enriching the repeat sample by first-session labels is **not** used (it biases α).
4. **Exploratory constructs** (F, R1–R4): α with CI, reported only. 0.667 is the floor for any descriptive use (v1.1
   R4).
5. **Final labels:** the first-session labels are the analysis labels. Repeat discrepancies are reported, never used to
   "fix" labels.

### 2.7 What each check does and does not show
| Concept | Evidence available here | Not available |
|---|---|---|
| Annotation stability | intra-annotator α, drift over time | — |
| Reliability (reproducibility by others) | **none**: stability is an upper bound, inflated by memory | inter-annotator α |
| Measurement validity | spans (audit trail); S_head vs Clickbait-17 crowd means (adjacent construct, Spearman) | independent human criterion for S_body, D, F, RS |
| Construct validity | theory-derived definitions; distinctness between constructs (§3); convergent checks for RS once licences clear | multitrait–multimethod with independent raters |
| Ground-truth limits | labels = one person's judgement under a frozen codebook | a "true" label |

### 2.8 Workload model [E]
**Formula:** total hours = Σ_tasks n × t̄ (measured in the pilot).

**Planning assumption** (A1, to be replaced by the pilot measurement): 6–9 min per unit for all constructs. On that
assumption:
- pilot 75 units ≈ 8–11 h;
- repeat 80–120 ≈ 8–18 h;
- each 100 further units ≈ 10–15 h.

**Budget decision (D-5):** the researcher states the available annotation hours H. Then:

  n_max = (H − pilot − repeats) ÷ t̄.

- **If n_max is below the simulation-required n_E1** (§6.1), do one of the following, pre-registered:
  - (a) a larger SESOI, stated honestly;
  - (b) annotate only the S/D block for E1 (it drops F and RS time);
  - (c) E1 becomes exploratory.
- **Allocation [R]:** E1 (the D-B sample, which carries RQ2a) gets priority. D-C annotation is limited to the pilot
  plus the proxy-validation set (§4.4).

---

## 3. Phase 3 — statistical analysis (D-C human labels)

**Status of the analyses:**
- Phase 3 has **no confirmatory tests** (v1.1 R4 registry). It is descriptive and exploratory measurement
  statistics.
- Every data-dependent choice below (scales after collapse, model families once the distributions are seen) is fixed
  in an analysis plan written after the L4 freeze and before the annotations are unlocked for analysis.

| # | Analysis | Question | Variables | Assumptions | If assumptions fail | Reporting |
|---|---|---|---|---|---|---|
| A1 | Funnel and frame description | what was collected and lost | counts by stage, event, outlet, method | — | — | table + flow diagram |
| A2 | Distributions | category coverage per construct | S_head, S_body, D, F1–F5, R1–R4 | — | — | design-weighted proportions + Wilson CIs; constructs with < 5 % in a category flagged for coverage |
| A3 | Missingness | is missingness related to outlet, method or length | INSUFFICIENT_BODY, NA, uncertain ticks | MAR is not assumed | report patterns; complete-case analysis + sensitivity (worst/best case) | rates by group |
| A4 | Stability | §2.6 | — | §2.6 | — | α, CI, drift slope |
| A5 | Event differences | do constructs differ by event | construct ~ event (fixed effect) | proportional odds | partial PO, or binary splits; Kruskal–Wallis + Cliff's δ as a nonparametric check | effect sizes + CIs; exploratory |
| A6 | Outlet effects | outlet clustering | ICC from an outlet random intercept (CLMM) | ≥ 2 units per outlet in most clusters | if not, a cluster bootstrap of proportions instead of a mixed model | ICC + CI |
| A7 | Syndication effect | does unit choice change estimates | representative-only vs member-weighted | — | — | difference in key proportions (sensitivity) |
| A8 | Construct distinctness | do S, D, F and R measure different things | Spearman / polychoric matrix | ≥ 3 categories used | Spearman only | correlations + CIs; > 0.7 flagged as overlap |
| A9 | Confounding by length | is S or R driven by length | construct ~ log length | — | — | partial association; carried into Phase 4/6 as a covariate |
| A10 | Leave-one-event-out influence | does any event drive A5–A9 | re-estimate dropping each event | — | — | range of estimates |
| A11 | Archive vs publisher | method effect | construct ~ source_method | — | — | effect + CI (sensitivity) |

**Principles:**
- **Multiplicity:** families (A5, A8, A9) are pre-specified. With no confirmatory tests here, CIs are reported without
  p-value hunting; any p-values carry Holm within a family.
- **No new tests:** relationships not listed are not tested.
- **Outputs:** produced by scripts from frozen inputs into `reports/phase3_v2/`, with an input-manifest hash.

---

## 4. Phase 4 — ABS development and validation

### 4.1 Definition
- **ABS (Attention-Bias Score)** = a **profile vector** of automated proxies, one per human construct: S_head, S_body,
  D (a pair model over headline + body), and F1–F5 only if stable.
- A proxy is "valid" only against the single-annotator labels, and this provenance is stated.

### 4.2 Features and models
- **Linear baseline:** TF-IDF + logistic or ordinal regression, the v1 harness.
- **Pretrained encoder:** CPU-feasible if GPU access fails (S-9).
- **Pre-training (S_head):** Clickbait-17 (licence open [V]).
- **Pre-training (D):** XSum-faithfulness, only after its licence audit (V2-P1-T5).
- **Feature-extraction QC:** text length, encoding and boilerplate checks inherited from Phase 1.

### 4.3 Baselines
- majority class;
- length-only;
- lexical (TF-IDF linear);
- for Phase 6 use: **entropy-only** (veracity-classifier entropy), against which the ABS increment is judged in E1/E2.

### 4.4 Splits and leakage
- **Data:** a D-C proxy-validation set, n_val [U], from the frame, disjoint from the pilot.
- **Grouping:** every split is grouped by **syndication group** (never split across train/test), event and outlet.
- **Primary evaluation:** leave-one-event-out (10 folds; D-2 permitting).
- **Secondary:** outlet-grouped 5-fold.
- **Within-event evaluation:** the shortcut check.
- **D-B:** no D-B items appear in Phase 4 training (D-C/D-B URL and content-hash disjointness is checked).

### 4.5 Metrics and evidence
**Metrics:**
- ordinal constructs: Spearman ρ and quadratic-weighted κ against human labels, plus macro-F1;
- binary D: AUROC, AUPRC, and F1 at a dev-fixed threshold;
- calibration: ECE (binary), after temperature scaling on dev.

**Required evidence (all CIs by group bootstrap over held-out folds):**

| Claim | Evidence required |
|---|---|
| Predictive usefulness | held-out ρ (or AUROC) CI lower bound > the length-only **and** lexical baselines (difference CI excludes 0) |
| Generalisation | leave-event-out performance within a pre-set margin [U] of within-event performance; no fold below the floor [U] |
| Incremental value beyond entropy | **not claimable in Phase 4**. Tested only in E1/E2 |
| Construct validity | proxy–human agreement does not exceed human stability (otherwise suspect leakage); ablations behave as theorised (headline-only for S_head; pair > body-only for D) |
| Robustness | stable across 5 seeds (SD reported); sensitivity to unit choice (representative vs member) |

### 4.6 Failure criteria
- A proxy that misses usefulness **or** generalisation is **FAILED**. It is reported with its numbers and excluded from
  confirmatory Phase 6 use and from the E2 risk score.
- Error analysis is reported regardless.
- No redesign of the construct after seeing the results; a new attempt is a new, exploratory version.

---

## 5. Phase 5 — RS (Reasoning-and-Substantiation profile)

### 5.1 Definition and dimensions [A v1.1 R2]
- **What RS is:** a profile of observable presentation practices of substantiation in the outlet's voice.
- **What it is not:** a measure of reasoning quality, truth, credibility, correctness, intelligence, or the author's
  internal reasoning.
- **Unit:** the article body, with the central claim identified first (shared with D).
- **Spans:** required for every score ≥ 1.

| Dim | Scale | Coding rule (short) | Missing |
|---|---|---|---|
| R1 Attribution | 0 none / 1 partial / 2 all key claims attributed | the central and key supporting claims linked to an identifiable source | INSUFFICIENT_BODY |
| R2 Evidential support | 0 / 1 / 2 | data, documents, observation or expert statements presented for the central claim, beyond assertion | same |
| R3 Epistemic qualification | 0 absent where needed / 1 present / **NA** when the body indicates no uncertainty | hedges, conditions or limits signalled where the body shows uncertainty | NA is a valid value, never imputed |
| R4 Explanatory structure | 0 / 1 / 2 | claims linked by stated reasons or causal explanation | INSUFFICIENT_BODY |

### 5.2 Validation plan (all exploratory under A1)
1. **Content validity (D-4):**
   - 2 external domain experts rate the relevance and clarity of the items (I-CVI) **if available**;
   - otherwise a documented theory-to-item mapping plus the researcher's review, labelled a limitation.
2. **Stability:** α per dimension on the repeat sample (§2.6), reported.
3. **Structure:**
   - inter-dimension Spearman correlations with CIs;
   - a factor model is **not** fitted unless n ≥ 10 per parameter (v1.1 R2); with one annotator and the expected n,
     this is unlikely.
   - **RS stays a profile.** A composite only if the R2 rule passes.
4. **Convergent:**
   - R1 vs a PARC-3.0 attribution detector; R2 vs NewsClaims-style claim and evidence detection; R4 vs
     Webis-Editorials-16 argument units;
   - **each only after its licence and access audit (V2-P1-T5).** An unaudited source is not used.
   - If unavailable, the convergent evidence is "not obtained" (a limitation).
5. **Discriminant:** |ρ| with S, F5 and length below the margin [U].
6. **Excluded:** veracity is never used (circularity).

### 5.3 Risks
- **Overlap with ABS:** R3 vs D (dropped hedges); R2 vs F2; F5 vs R1. Checked in §3 A8. Overlapping pairs are reported
  and never combined.
- **Contamination:** knowing a claim is false may lower R2 scores, so D-B items are blinded (§2.4).
- **Circularity:** RS proxies are trained on D-C labels and never tuned on D-B outcomes.

### 5.4 Proxies
- **Models:** per dimension, sentence-level detectors aggregated to article level and fine-tuned on D-C labels.
- **Validation:** as in §4.4–4.6.
- **Failure:** a dimension that fails is excluded from Phase 6 confirmatory use and the E2 risk score.

**Phase 5 = COMPLETE** when each dimension's stability and validity have been reported and the composite decision has
been made by rule.

---

## 6. Phase 6 — hypothesis testing and experiments

### 6.0 Prerequisites outside annotation (fatal for Phase 6 if unresolved)
1. **D-B licence and text-access audit** (V2-P1-T4) passes for at least FakeNewsNet or BuzzFeed-Webis.
2. **Compute** sufficient for the classifier (CPU fallback: a linear model + a small encoder).
3. **Classifier frozen** before any E1 sampling.

### 6.1 Experiment 1 — incremental value (RQ2a; confirmatory P1, P2, P4; P3)
| Element | Specification |
|---|---|
| Population | condition C1 (source-held-out) target-test predictions; confident set L = entropy ≤ q-quantile, q fixed on **target-dev** [U] (primary q = 0.40 from v1.1; 0.20/0.60 as sensitivity) |
| Outcome | confident error (CE = 1) vs confident correct (CC = 0) within L |
| Primary predictor block | human S_head, S_body, D (only constructs passing §2.6; others exploratory) |
| Baseline model | logistic: entropy + predicted class + topic/event category + outlet group + log length |
| Expanded model | baseline + S/D block |
| Sampling | strata {CE, CC} × predicted class + a non-confident reference stratum; CC:CE = 1:1; outlet cap; one item per content cluster; π recorded |
| Validation | outlet-grouped K-fold cross-validation (K = 5 [U]); **no in-sample metric is primary** |
| Primary metric | Δ log-loss (expanded − baseline), population-weighted (inverse π) |
| Secondary | ΔAUC (balanced sample); per-measure AUC; Cliff's δ |
| CI / test | outlet-cluster bootstrap within strata (2,000 [U]); P1 supported if the 95 % CI of Δ log-loss excludes 0 **and** exceeds the SESOI |
| Effect size and SESOI | SESOI [U]. [R] anchor it as ΔAUC ≥ 0.03 and its log-loss equivalent, fixed in S1 from the pilot base rates, before any D-B annotation |
| P2 | S × predicted-class interaction, direction pre-specified |
| P3 | the same contrast on the in-distribution sample; target − source difference CI |
| P4 | P1 with outlet fixed effects + topic controls |
| Multiplicity | Holm over {P1, P2, P4} |
| Measurement error | intra-annotator stability is an **upper bound** of reliability, so disattenuation would under-correct. SIMEX with stability-based error variance, **labelled sensitivity** |
| Sample size | n_E1 by simulation (CE prevalence in L, SESOI, clustering, stability) **and** the time budget (§2.8); the smaller governs, with the consequence stated |
| Leakage | D-B/D-C disjoint; annotation sample drawn after the classifier freeze; packets blinded; no D-B labels visible before the lock |
| Sensitivity | q ∈ {0.2, 0.6}; a second classifier; leave-one-outlet-out; E! Online flag (GossipCop); unit-choice |
| Failure | P1 not supported → report the null with its CI. RQ2b becomes exploratory or not run (§6.2); the RQ is not reframed |

### 6.2 Experiment 2 — conditional selective adaptation (RQ2b; P5)
**Prerequisites** (all three, or E2 is not confirmatory):
1. E1 P1 is supported.
2. Every proxy in the risk score passed §4.6 / §5.4.
3. The risk score on target-dev has an AUROC CI lower bound > 0.5 and an ECE ≤ the limit [U].

If any prerequisite fails, the S1 choice [U] applies: one clearly labelled exploratory run, or "not conducted".

**Design** (v1.1 R5, with one revision):
- **Setting:** condition C1 (C3 secondary); an unlabelled target stream; Tent on LayerNorm affine parameters;
  hyperparameters fixed on source-dev only.
- **Definitions:**
  - **Retention r:** the share of the stream used for adaptation.
  - **B0 (entropy selection):** entropy ≤ τ_r.
  - **I (intervention):** B0's set minus the highest-risk items, refilled to the same r (**matched retention**).
  - **B1:** random exclusion of the same number.
  - **B2:** no adaptation.
  - **B3:** oracle exclusion of true errors. An upper bound, labelled as such and never a comparison for success.
- **The 40 % retention, critically:**
  - Nothing in the repository justifies r = 0.4; it is a midpoint convention.
  - **[R] revision:** choose the primary r **on target-dev** as the r maximising **B0's** post-adaptation macro-F1, then
    freeze it.
  - This tunes the baseline in its own favour, so I must beat a tuned baseline. That is conservative.
  - Report {0.2, 0.4, 0.6} as secondary.
- **Metrics:**
  - primary: target-test macro-F1 (binary, class-imbalanced);
  - secondary: balanced accuracy, ECE, and selected-set precision.
  - **Risk** = the error rate of the selected set; **exclusion** = the share removed by I.
- **Comparison:**
  - I − B0 at the primary r: paired over ≥ 5 seeds [U] and an item bootstrap; 95 % CI;
  - success needs a CI lower bound > 0, ≥ the minimum effect of interest [U] (e.g. +1 macro-F1 point, fixed in S1),
    **and** I > B1.
- **Stop conditions:**
  - fixed seeds; no new seeds or r values after results; no hyperparameter changes on target-test;
  - divergence (NaN, or accuracy < B2 − x [U]) = a failed run, and it is reported.

---

## 7. Integrity, multiplicity and robustness rules (all phases)
1. **Registry:** the confirmatory set is fixed in S1 (§0.2). Anything else, any test after a deviation, and any test
   whose prerequisite failed is **exploratory**, and is labelled so in every table.
2. **Hypothesis changes:**
   - **After S1:** only through the deviations log (date, reason, affected tests, approver). The affected tests become
     exploratory.
   - **Labelling:** no post-hoc test is described as pre-registered.
3. **Multiplicity:** Holm within each confirmatory family (E1: P1, P2, P4; RS family; E2-P5 alone). Exploratory
   results show CIs, without a significance narrative.
4. **Statistical and practical significance:** every confirmatory result reports the effect size, the 95 % CI and its
   position relative to the SESOI. "Significant but below the SESOI" is reported as **not practically supported**.
5. **Outliers:** no removal of units for analysis results. Extreme lengths are handled with log length. Data errors are
   corrected only through QC rows, before the freeze.
6. **Missingness:**
   - INSUFFICIENT and NA are values, not imputed;
   - confirmatory models use complete cases, with a pre-specified sensitivity (worst/best-case bounds).
7. **Imbalance:**
   - **Events and outlets:** caps and weights in the sampling; leave-one-event-out and leave-one-outlet-out
     sensitivity.
   - **Syndication:** one unit per group; member-weighted sensitivity.
8. **Generalisation claims:** only for the conditions tested (C1 primary). Cross-domain (C3/C4) results are secondary
   and never pooled.
9. **Negative and failed results:**
   - nulls, failed constructs, failed proxies and E2 "prerequisites not met" are reported with their numbers in the
     main text;
   - non-estimable quantities (e.g. D stability with too few positives) are reported as "not estimable", never
     omitted.
10. **Limitations stated everywhere:**
    - single annotator;
    - stability ≠ reliability;
    - V1 events reused;
    - 10 events;
    - the frame is Media Cloud-indexed English news;
    - paywall missingness;
    - Wayback versions;
    - researcher not blind to the hypothesis.

---

## 8. Time and workload plan

| Task | Runs unattended | Human input | Estimate [E] | How to measure |
|---|---|---|---|---|
| Discovery (10 events) | yes | none | 35 s × pages; known after Batch 0 counts | request log |
| Publisher retrieval | yes | none | ≈ articles × 3 s ÷ parallel hosts | attempt timestamps |
| Archive fallback | yes | IA terms check (≈ 10 min) | small | log |
| Automated QC, exact dedup, LSH | yes | none | minutes | — |
| Stage-2 screening | no | **yes** | t̄_screen × units; [E] 20–40 s per unit on the lead (to be measured on the first 50) | packet timestamps |
| Intra-rater re-screen | no | yes | 10 % of the above | same |
| Dedup threshold review + syndication review | no | yes | ≈ 100 pairs × [E] 30–60 s, plus borderline pairs | timestamps |
| Codebook v0.6 → v0.7 | no | yes | [E] 1–2 days | — |
| Pilot + repeat | no | yes | §2.8 | per-item timer |
| D-C validation set | no | yes | n_val × t̄ | same |
| E1 annotation | no | yes | n_E1 × t̄ (the largest human cost) | same |
| Proxy training and evaluation | yes | review results | compute-bound | run logs |
| Benchmark and classifier pipeline | mostly | licence decisions | — | — |
| Analyses | yes | interpretation | — | — |

**Rules:**
- Human time goes only to judgement (screening, review, annotation, interpretation).
- Every mechanical check is scripted.
- No task repeats an existing audit.
- Pilot measurements replace the [E] figures at milestones M1.8 and M2.3.

---

## 9. Dependency map
```
M1 collection (discover → retrieve → archive*) → automated QC → exact collapse → LSH candidates
      │                                                     (* after the IA terms check)
      ▼
 Stage-2 relevance screening (human) → dedup thresholds + syndication review (human) → frame build → L4 FREEZE
      │                                                                                          │
      │   [parallel, no data needed]  codebook v0.6 → self-calibration → v0.7 freeze              │
      │   [parallel]  D-B licence audit → D-B acquisition → classifier (source) → FREEZE ─────────┤
      │   [parallel]  external licence audits (PARC, NewsClaims, XSum, Webis-Editorials)          │
      ▼                                                                                          ▼
 M2 pilot + repeat (D-C) → stability gates → D-C validation-set annotation ──→ annotation lock (D-C)
                                                     │                               │
                         E1 sample drawn (post-classifier) → E1 annotation (D-B) → lock (D-B)
      ▼                                              ▼                               ▼
 M3 Phase 3 (D-C labels)          M4 ABS proxies / M5 RS proxies (D-C labels) → validation verdicts
                                                     ▼
                              M6 E1 (P1–P4) → if prerequisites hold → E2 (P5) → robustness → final report
```

**Can be prepared now** (no contamination; no data seen):
- codebook v0.6;
- screening, annotation and validation tools;
- the S1 skeleton with every [U] listed;
- the E1/E2 simulation code;
- the D-B and external licence audits;
- the classifier pipeline on source data;
- the Phase 3–6 analysis scripts written against synthetic data.

**Cannot be finalised before data:**
- query choices (Batch 0);
- N_min, τ_low/τ_high, k, m_min;
- n_E1, SESOI anchoring and q (all need pilot base rates);
- the primary r (target-dev);
- the Phase 3 model families (need the frozen distributions).

---

## 10. Final execution checklist (primary tracker)
Columns: **H?** = human input required; **Blocks?** = failure blocks the next stage.

| ID | Action | Evidence | Done when | Depends on | H? | Blocks? |
|---|---|---|---|---|---|---|
| M1.1 | Query plan (Batch 0) + choices | `QUERY_PLAN_SAMPLES.json`, `QUERY_CHOICES.json` | rule applied to 10 events; rationale recorded | — | review | yes |
| M1.2 | Discovery, event by event | raw pages, request log, checkpoints | all 10 `_COMPLETE`; verify passes | M1.1 | no | yes |
| M1.3 | Registry + publisher retrieval | `articles`, `retrieval_attempts`, snapshots | every article has an attempt row; verify passes | M1.2 | no | yes |
| M1.4 | IA terms check | dated note of what was read | recorded (allowed / not allowed) | — | **yes** | gates M1.5 only |
| M1.5 | Archive fallback (≤ pubdate + 2 d) | WAYBACK attempts | every eligible failure attempted or recorded | M1.3, M1.4 | no | no (limitation) |
| M1.6 | Automated QC + exact dedup + LSH; N_min from the length distribution | `lang_qc`, `qc_states`, candidates | verify passes | M1.3 | no | yes |
| M1.7 | Dedup thresholds (§1.4) | decile review sheet; hashed τ file | τ recorded before merges | M1.6 | **yes** | yes |
| M1.8 | Stage-2 screening + re-screen | HUMAN `qc_states` rows; κ report | targets met or strata exhausted | M1.6 | **yes** | yes |
| M1.9 | Syndication review | `dedup_decisions`, groups | all candidate pairs decided | M1.7, M1.8 | **yes** | yes |
| M1.10 | Frame build + L4 freeze + Phase 1 report | manifests, funnel, diagnostics | all F rows pass; researcher sign-off | M1.9 | **yes** | yes |
| M2.1 | Codebook v0.6 → v0.7 | change requests; hash | frozen | — | **yes** | yes |
| M2.2 | S1 pre-registration | hashed S1 file | every [U] fixed; D-1…D-6 decided | M1.1, M2.1 | **yes** | yes |
| M2.3 | Pilot (15 + 40) + timing | locked workbooks | t̄ measured; §2.8 updated | M1.10, M2.2 | **yes** | yes |
| M2.4 | Repeat (n = 80–120, embedded) + stability verdicts | α report | gates evaluated per construct | M2.3 | **yes** | sets confirmatory status |
| M2.5 | D-C validation-set annotation | locked batches | n_val reached | M2.3 | **yes** | yes (M4/M5) |
| M3.1 | Phase 3 analyses A1–A11 | `reports/phase3_v2/` | all run from frozen inputs | M2.5 | interpret | no |
| M4.1 | ABS proxies + verdicts | eval reports | each proxy PASS/FAIL by §4.5–4.6 | M2.5 | interpret | gates E2 |
| M5.1 | RS validation + composite decision | eval reports | §5.2 complete | M2.5 (+ T5 audits) | interpret (+ D-4) | gates E2 |
| M6.0 | D-B licence audit, acquisition, classifier freeze | audit note; model hash | frozen | — | licence decision | **fatal for Phase 6** |
| M6.1 | E1 simulation → n_E1; sample draw | simulation report; draw file with π | sample frozen | M2.3, M6.0 | no | yes |
| M6.2 | E1 annotation + lock | locked D-B batches | n_E1 complete | M6.1, M2.4 | **yes** | yes |
| M6.3 | E1 tests P1–P4 | results tables | run as pre-registered | M6.2 | interpret | gates E2 |
| M6.4 | E2 (or a recorded "prerequisites not met") | results or record | §6.2 satisfied | M6.3, M4.1, M5.1 | no | no |
| M7.1 | Robustness, limitations, final report | report | §7 satisfied | all | **yes** | — |

---

## 11. Researcher decisions still open
| ID | Decision | Recommendation |
|---|---|---|
| D-1 | Event count: 10 V1 events vs ≥ 20 planned | Proceed with 10 and state the event-level limits (no event-level inference). Adding events later requires a register amendment before any further collection |
| D-2 | V1-event test exclusion for D-C | Narrow it to V1 records and models (C3) |
| D-3 | Stability rule | §2.6: keep the A1 gate; n_rep ≥ 80 (120 preferred); D positives ≥ 15 or "not estimable" |
| D-4 | RS content-validity experts | Use experts if available; otherwise a documented theory-to-item mapping, as a limitation |
| D-5 | Annotation hours H | State H. It sets n_max and the E1 option (a/b/c) in §2.8 |
| D-6 | E2 if prerequisites fail | One labelled exploratory run, or "not conducted". [R] "not conducted" unless the proxies pass and only P1 fails narrowly |
| D-7 | IA terms (M1.4) | Read and record before M1.5 |
