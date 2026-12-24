# V2 Plan Amendment AM1, revision r1: Conference Track and Public Datasets (2026-11-27)

## Changes from draft
- **Draft:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127.md`, SHA-256
  `548438eb7fe797efa7cdcfccb34e2d6fa43b0d06cc10d40b0e22d9f45bc09de3`. It is kept unchanged as the record.
- **Basis:** the researcher reviewed the draft and accepted it with the changes below (Command [N+1]).

| # | Section | Change |
|---|---|---|
| a | §E | "150–300 items" stated as a planning placeholder only; a pre-annotation **re-scope rule** added (simulation against the SESOI ΔAUC ≥ 0.03; any re-scope written, dated and hashed before D-B annotation; no re-scoping after annotation begins) |
| b | §M step 1 | the audit must also report: the count of FakeNewsNet PolitiFact articles whose text is currently retrievable (count only); projected confident errors in L at q = 0.20 / 0.40 / 0.60 with assumptions; a feasibility verdict for C1 within PolitiFact |
| c | §F.4 | the single-person fallback is replaced by **enforced blinding**: a script-built interleaved sample; a separate error/correct + true-label key protected by the PreToolUse hook, with its hash checkpointed at creation; the key is opened only after the annotation lock is recorded and hashed. The hook change is described only (a future command) |
| d | §G, §L.2 | the researcher's decision recorded as **UNDECIDED**: the command's [CHOOSE] field was not filled (see conflict C-11) |
| e | new §I.1 | conference timeline assumption [DECISION]: near deadline; priority Paper A → Paper C (not rushed) → Paper B. Working target **UNDECIDED** ([CHOOSE] not filled; C-11). Paper A reframed **by measure**, with cited numbers |
| f | §K | erratum added: do not reuse Slide 5's "v0.7 frozen" wording in any paper |
| g | header, conflicts | status changed to r1; new conflicts C-8 to C-11 added |

## A. Header
- **Status: REVISION r1. Accepted by the researcher with the changes above (Command [N+1]).**
  - **Registration in the ledger and `PLAN_VERSION_MANIFEST.json` is pending** the researcher's explicit approval
    (Command [N+1] Step 2). Until then it is not registered.
- **Date:** 2026-11-27. **Prepared under:** Command [N] (draft) and Command [N+1] (this revision).
- **Identifier:** **AM1**. The command proposed "A1", but that identifier is already used by
  `BEYOND_ENTROPY_V2_CONSOLIDATION_ADDENDUM_A1_SINGLE_ANNOTATOR_2026-11-24.md` ("Addendum A1"), which this document
  cites repeatedly. "AM" stands for *amendment*, so the two cannot be confused.
- **What it amends:**
  - the order and activation of the D-B and D-X work in plan v1.0 §C1 (as refined by v1.1 R3);
  - the master protocol §9 dependency map, by activating its existing parallel D-B branch now;
  - the dataset policy for D-B and D-X;
  - added blinding and pre-registration safeguards;
  - the conference-output mapping.
- **What it does NOT change:**
  - V1;
  - the research questions, including RQ2a and RQ2b;
  - the E1 and E2 specifications (project report §9.3–9.4; v1.1 R1, R3, R5);
  - the SP-v1 screening protocol draft;
  - codebook draft-0.5;
  - any data.
- **No existing file was edited.** This file is new. Earlier plans and the AM1 draft stay as the record of what was
  pre-specified.

**Labels:**
- **[FACT]** = verified in a named project file;
- **[DECISION]** = a researcher decision already taken;
- **[REC]** = a recommendation in this amendment;
- **[UNVERIFIED]** = from secondary or web sources, not checked in a project audit;
- **[ASSUME]** = an estimate;
- **[UNDECIDED]** = open.

## B. Version statement
- **V1** = the completed pilot. Phases 1–3 complete; Phases 4–6 are exploratory prototypes. The executed
  experiments **X1–X8** are defined in the project report Ch. 9.1 [FACT:
  `reports/project_report_20261124/BEYOND_ENTROPY_COMPREHENSIVE_PROJECT_REPORT_2026-11-24.md` §9.1]. V1 labels are
  AI-assisted and researcher-approved, not human ground truth (ibid. Table 25, L1).
- **V2** = the redesigned six-phase programme. **Phase 1 is in progress.**
  - **Latest state:** checkpoint B33. 4,071 records await relevance screening; SP-v1 is a draft; the 80-pair
    near-duplicate review is waiting for labels.
  - **Sources:** `reports/v2_execution/phase1_decisions_20261125/PHASE1_DECISION_IMPLEMENTATION_REPORT_2026-11-25.md`
    and `reports/v2_execution/pair_review_traceability_repair_20261125/`.
- **No V3** [DECISION]. Plan v1.0 already defines the three V2 data components [FACT: v1.0 §C1 items 1–3]:
  - **D-C:** the news corpus, for measurement;
  - **D-B:** the veracity benchmark, for Phase 6;
  - **D-X:** external datasets.

  This amendment changes order and roles only.

## C. Two parallel V2 tracks

| Track | Data | Sequence | Feeds |
|---|---|---|---|
| **Measurement** | D-C (Media Cloud) | Phase 1 → relevance screening → codebook draft-0.5 → **v0.6** (A1 §5 minimum revisions) → self-calibration → **v0.7 freeze** → single-annotator pilot (15 + 40 units, A1 §4) → repeat annotation (≥ 80 items; master protocol C6 / D-3) → stability gates | Paper B; Phases 3–5 |
| **Experiment** | D-B + D-X | data-only licence and label audit → acquisition → baseline classifier (source) → **classifier freeze** → entropy-based TTA baseline under a documented shift (v1.1 R3 conditions C0–C4) → confident set **L** (entropy ≤ q-quantile; §9.3) → E1 sample construction | Paper C; Phase 6 |

**Status of the experiment track** [FACT]:
- **It is not new.** Plan v1.0 task **P1.4** already makes the D-B licence, text-retrieval, label, overlap and
  split audit a **Phase 1** task, and **P1.5** does the same for D-X (v1.0 work-package table).
- **It is already parallel.** The master protocol §9 dependency map already shows a parallel branch: "D-B licence
  audit → D-B acquisition → classifier (source) → FREEZE".
- **What AM1 changes** is to **activate that branch now**, ahead of the D-C screening and annotation milestones,
  instead of leaving it unscheduled.

**The dependency between the tracks** [FACT: master protocol §9; milestone M6.2 depends on M2.4]:
- **E1 human annotation cannot start** until codebook **v0.7 is frozen and passes its single-annotator stability
  gates** (A1 §4 go/no-go; master protocol C6).
- **This codebook path is the critical path for the main paper (Paper C).** Today the codebook is at draft-0.5 and
  **no v0.6 or v0.7 exists** [FACT: `phase2_v1/04_codebook/` contains draft-0.5 only; `CODEBOOK_CHANGE_HISTORY.md`
  has no v0.6 entry].
- **Engineering can start immediately.** The audit, classifier and TTA engineering do not depend on the measurement
  track.

## D. Public datasets policy
1. **D-B must carry article-level veracity labels** [REC].
   - **Excluded from E1:** outlet-level labels, such as NELA-GT with Media Bias/Fact Check source ratings
     [UNVERIFIED as to current NELA-GT versions]. With them, a "confident error" could be a true article from a
     low-rated outlet, which would confound the outcome.
2. **Candidate D-B sources to audit (none acquired)** [FACT: master protocol §0.1 "The D-B benchmarks … are not
   acquired"]:

   | Candidate | Origin in the plan | Points to audit |
   |---|---|---|
   | FakeNewsNet: PolitiFact, GossipCop | v1.0 §C1 primary; v1.1 R3 conditions C0–C3 | GossipCop "real/fake" is a rating heuristic (rating < 5), with an E! Online flag and sensitivity analysis [FACT: v1.1 R3 label handling]; article text must be re-retrieved and is decaying [UNVERIFIED rate]; licence |
   | BuzzFeed-Webis 2016 | v1.0 §C1 secondary; v1.1 R3 condition C4 | journalist veracity labels; size and licence [FACT as planned figures only: "1,627 articles, 9 publishers"] |
   | FineFake | **new candidate (AM1)** | multi-domain benchmark; sample count, label provenance and licence [UNVERIFIED] |
   | Datasets of the 2026 cross-domain benchmark (arXiv 2603.25501) | **new candidate (AM1)** | use its "dataset as domain" setup as a template for documented shift; dataset list and each licence [UNVERIFIED] |

   **Conflict note:** E1's primary condition is C1, source-held-out within PolitiFact (v1.1 R3). Adopting FineFake or
   the 2603.25501 datasets **as the primary** D-B would change the E1 specification. That needs its own amendment;
   AM1 only adds them as audit candidates.
3. **D-X candidates (proxy training and checks):**

   | Dataset | Construct | Notes |
   |---|---|---|
   | Webis-Clickbait-17 | S_head | already in the project, CC BY 4.0 [FACT: report references]. Its own five-judge agreement is **α ≈ 0.296** [FACT: `models/phase4_abs_v1/external_clickbait17_20261124/EXTERNAL_CLICKBAIT17_RESULTS.json`] |
   | SemEval-2023 Task 3 | F | framing, 14 generic frames, English included [UNVERIFIED in a project audit] |
   | English headline–body incongruity data | D | **Yoon et al. 2019 is Korean**, and much English incongruity data is **synthetic** (spliced bodies) [UNVERIFIED in a project audit]. Natural misalignment may not transfer |
   | PARC-3.0, NewsClaims, XSum-faithfulness, Webis-Editorials | RS / D | already in the plan [FACT: master protocol §9; v1.0 P1.5] |

4. **Gates for every dataset before use** [REC]:
   - a licence check;
   - a label-provenance check (article vs outlet; human vs heuristic);
   - a text-availability check;
   - a split check (outlet, topic and time; no overlap with D-C or V1 records; master protocol §4.4 leakage rule).
5. **URL-only datasets:** text retrieval needs **explicit researcher authorisation** under the existing access rules.
   Archive fallback is for technical failures only. There are no paywall or robots bypasses and no GDELT requests.
6. **No downloads, retrieval or network requests happen under this amendment.**

## E. Measurement route for S/F/D on D-B
- **Route:** automatic proxies trained on D-X, plus a **human check of D-B items** coded with frozen codebook v0.7
  [REC].
- **"150–300 items" is a planning placeholder only** [DECISION, r1]. It is not a target, not a commitment and not a
  power claim.
- **The exact size is set by simulation** (Table 23, "sample size by simulation"; master protocol §6.1 n_E1:
  simulation and time budget, the smaller governs).
- **Re-scope rule** [DECISION, r1]:
  1. **Simulation basis:** the E1 sample size n_E1 is set by simulation against the SESOI **ΔAUC ≥ 0.03** (the
     master protocol's [R] anchor), using the audit's projected and then real confident-error prevalence in L.
  2. **If the simulated n_E1 exceeds the annotation time budget,** E1 is **re-scoped**. Examples: a larger SESOI;
     fewer shift conditions; or P1 only, dropping P2 and P4 from the confirmatory family.
  3. **The re-scope decision** is written, dated and **SHA-256 hashed BEFORE any D-B annotation starts**, and is
     logged with its reason.
  4. **No re-scoping after annotation begins.** After the first D-B item is annotated, n_E1, the SESOI, the conditions
     and the confirmatory family are fixed. Any later deviation is reported as a deviation, not as a re-scope.
- **Fully automatic S/F/D alone is not acceptable as evidence.** X5 gave ρ ≤ 0.093 against Webis human ratings
  [FACT: report §9.1 X5; results JSON: 0.043 / 0.008 / 0.093].
- **Clarification that keeps E1 unchanged** [FACT: report §9.3]:
  - The confirmatory E1 model is "baseline + **human S/D block**". The human-coded D-B items are therefore the E1
    sample. They must be drawn by the E1 design: a stratified confident-error / confident-correct sample, with design
    weights, drawn after the classifier freeze.
  - Proxies serve E2 and exploratory scale-up only. They **never replace** the human block in E1.

## F. Blinding and pre-registration safeguards (new)
1. **Codebook first.** Codebook v0.7 is frozen on D-C **before** anyone inspects D-B confident errors.
2. **Analysis plan first.** The RQ2a / P1–P4 analysis plan is written and **SHA-256 hashed before** any error
   inspection. The SESOI anchor (master protocol: ΔAUC ≥ 0.03 [R]) is fixed before any D-B annotation.
3. **Blind annotator.** The annotator is blind to the true label, the model prediction, entropy and error status.
   - **Sample:** mixes confident errors and confident correct items, interleaved (A1 §2.3; master protocol §2.4).
   - **Code:** displays no item-level labels before the annotation lock.
4. **Enforced blinding** [DECISION, r1; replaces the draft's "procedural blinding" fallback]:
   1. **Sample:** built by a **script** that interleaves confident errors and confident-correct items. Annotation
      packets contain text and blinded item IDs only (master protocol §2.4).
   2. **Key:** the error/correct status and the true labels are written to a **separate key file**. It is protected
      by the PreToolUse hook in the same way as the existing never-open key files: reading it is blocked; a pure hash
      command is allowed.
   3. **Checkpoint:** the key's SHA-256 is recorded in a checkpoint **at creation**.
   4. **Opening:** the key is opened **only after the annotation lock** is recorded and hashed. Opening it needs a
      deliberate, logged unlock step.
   5. **Hook change: described here, NOT implemented.** It is a separate future command. Expected scope:
      - add the E1 key filename pattern to the hook's never-open list;
      - add a lock-gated exception that permits reading only when a hashed annotation-lock record exists;
      - add tests for both.
   6. **A role split remains preferable** if a second person is available: one person runs the pipeline, the other
      annotates. It is not a precondition for enforced blinding.
   - **What enforced blinding cannot remove:** the researcher's knowledge of the hypothesis (limitation L4).

## G. Second-annotator option (conditional; researcher decision [UNDECIDED])
- **Researcher decision (r1):** **UNDECIDED**. Command [N+1] offered "YES (teammate as second coder on a reliability
  subset; successor to Addendum A1 required)", "NO (single annotator stays; stability, not reliability, L3)" or
  "UNDECIDED", but left the choice unfilled (conflict C-11).
  - Until a choice is recorded, the single-annotator design (A1) remains in force, and the files below are **not**
    approved for change.
  - If YES is later chosen: the 5 files below become approved for a future command, and only the person's role is
    recorded, never a name.
- **Effect:** adding a second coder would give **inter-annotator agreement** on a reliability subset. It requires
  new versions (to be created only after approval; **none created here**) of:
  1. `reports/research_planning/BEYOND_ENTROPY_V2_CONSOLIDATION_ADDENDUM_A1_SINGLE_ANNOTATOR_2026-11-24.md`: a
     successor addendum, since §1 states "no recruitment will happen";
  2. `phase2_v1/04_codebook/CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md` (and its v0.6/v0.7 successor):
     coder training, crossing and the agreement statistic;
  3. the codebook v0.6/v0.7 Part B instructions (the A1 §5 item 10 single-annotator section);
  4. `reports/research_planning/V2_REMAINING_PHASES_MASTER_EXECUTION_PROTOCOL.md` §2 (single-annotator stability
     rules): a successor protocol version;
  5. `CLAUDE.md` and `.claude/skills/ber-project-guardrails/SKILL.md`, which state the single-annotator constraint.
- **Not affected:** SP-v1 (screening, still a draft).
- **Training and blinding:** the second coder is trained **from the codebook only**, blind as in §F, and does not see
  the researcher's labels.

## H. Exploratory pilot X9 (continues report Ch. 9.1 numbering)
- **Purpose:** a cheap feasibility look at whether clickbait or exaggeration labels relate to confident errors
  beyond entropy. It uses datasets that carry both labels on the same items:
  - the Bulgarian clickbait / fake-news set on Hugging Face (licence listed as "unknown");
  - the French OBSINFOX set ("Offbeat Title" label) [UNVERIFIED: existence reported from web searches; labels and
    licences not audited].
- **Limits:**
  - **exploratory only;** never cited as a test of P1;
  - non-English, so a multilingual model is needed;
  - labels may be **confounded**, because fake sites tend to be clickbait-heavy;
  - **Bulgarian licence unknown:** private feasibility use only, with explicit researcher approval [UNDECIDED];
    nothing is published from it.
- **Gate:** X9 runs only if the data-only audit (§M step 1) finds the datasets usable.

## I. Conference outputs mapped to evidence

| Paper | Source | Evidence that exists | Must state |
|---|---|---|---|
| **A: methods / data note** | V1 + V2 Phase 1 engineering | the syndication effect (V1 sensationalism event effect inflated about fivefold, report §10.1); collection-reliability lessons (GDELT caps, 429 ≠ zero, bounded archive fallback, report §12.1) | V1 labels are AI-assisted (L1) |
| **B: measurement / resource** | D-C track | none yet. Needs screening, v0.7, pilot and stability | single-annotator: stability, not reliability (L3), unless §G is adopted |
| **C: main research question** | D-B track | none yet (Table 23: P1–P4 "not yet executable") | E1 as specified in §9.3 |

### I.1 Conference timeline assumption [DECISION, r1]
- **Planning assumption:** a **near deadline**. The conference may be weeks away.
- **Priority order:**
  1. **Paper A first.** It covers the V1 syndication effect and the collection-reliability lessons; its evidence
     already exists.
  2. **Paper C** (main research question) continues on the experiment track and is **not rushed**.
  3. **Paper B** follows the measurement track.
- **Working target for Paper A: UNDECIDED.** Command [N+1] offered "ICWSM 2027 Round 3, 15 Jan 2027", "WebSci'27,
  15 Dec 2026" or "UNDECIDED", but left the choice unfilled (C-11). Any venue and date entered later stays
  **[UNVERIFIED]** until checked against the official call for papers. No date has been verified here.
- **Paper A reframing: deduplication effects reported by measure.** V1, 6 events, deduplication = one record per
  content cluster:

  | Measure | Type of measure | All records | One per cluster | Pattern | Source |
  |---|---|---:|---:|---|---|
  | S (sensationalism) | AI-assisted label | 0.232 (n = 702; 9/15 pairs significant) | 0.043 (n = 486; 2/15) | **inflated by syndication** | [FACT: report §6.1 Table 6; text below Figure 10; executive line 56] |
  | F (framing) | AI-assisted label | 0.154 (8/15) | 0.174 (8/15) | **stable** | [FACT: report §6.1 Table 6] |
  | D (misalignment) | AI-assisted label | 0.045 (4/15) | 0.027 (0/15) | small throughout | [FACT: report §6.1 Table 6] |
  | Attribution features (R1, e.g. attribution verbs /1k; attributed-sentence share) | automatic text features (no labels) | 0.273; 0.244 (input groups, n = 517) | 0.274; 0.243 (n = 486) | **stable** | [FACT: report §8.3(b) Table 19; interpretation "unchanged by deduplication (η²_H about 0.21–0.27)"] |

  - **Statistic naming** (C-9): Table 6's column header is `epsilon_squared`, but the report text calls the same
    values η²_H. Paper A must name the statistic consistently. Which one the column actually holds is
    [UNVERIFIED here]. The Phase 3 robustness analysis R1 compared η²_H with ε²_H (`REPRODUCE.md`); check its output
    before writing.
  - **Scope of the claim** (C-10):
    - The by-measure pattern shows that syndication's effect is **measure-specific**: S is inflated, while F and
      attribution are stable.
    - The stability of the **attribution features** does not depend on any label, because they are automatic text
      features.
    - The S and F contrasts still use **AI-assisted labels** (L1). The reframing therefore reduces, but does not
      remove, dependence on label accuracy.
    - Paper A must state this, and must not claim the finding is label-free.

## J. Resources
- **GPU** [UNDECIDED; S-9]:
  - **Estimate** [ASSUME]: fine-tuning a base-size encoder on a benchmark of the order of 10⁴ articles takes a few
    GPU-hours per run. Across about 4 shift conditions × ≥ 5 seeds (E2 requires ≥ 5), that is roughly 20–100
    GPU-hours.
  - **CPU fallback:** a linear model plus a small encoder, which the plan already provides (master protocol §4.2,
    §6.0 prerequisite 2).
- **Storage** [ASSUME]: a few GB for the benchmarks, the external datasets and the model checkpoints. It is kept in
  git-ignored `data/` and `models/` locations.
- **Licences:** one recorded audit per dataset (§D.4). The licence audit is **fatal for Phase 6** if it fails
  (master protocol M6.0).

## K. Errata noted, not fixed (existing reports are never overwritten)
1. `reports/project_report_20261124/EXECUTIVE_AND_PRESENTATION_SUMMARY.md` **Slide 5** reads "Codebook: v0.6 → v0.7
   frozen". **Actual state:** draft-0.5; v0.6 and v0.7 do not exist [FACT].
2. Same slide: "a screening tool is built (8/8 tests)". **Current state:** 35 screening tests (Command 9 report §F).
   This is an addition found while checking.
3. The claude.ai project instructions reportedly say "Phases 1–3 completed" without naming the version. **Not
   verifiable from this repository.** Those instructions are outside it.
4. **Do not reuse Slide 5's "v0.7 frozen" wording in any paper** [DECISION, r1]. Describe the codebook by its actual
   version at the time of writing (currently draft-0.5).

## L. Open decisions for the researcher
1. Target conference and deadline; the working target for Paper A (§I.1): **[UNDECIDED]**. The near-deadline
   planning assumption is recorded [DECISION, r1].
2. Second annotator, yes or no (§G): **[UNDECIDED]**. The [CHOOSE] field was not filled in Command [N+1].
3. GPU access (§J; S-9): **[UNDECIDED]**.
4. Approval of private X9 use of licence-unknown data (§H): **[UNDECIDED]**.
5. Registration of AM1 r1 in the ledger and `PLAN_VERSION_MANIFEST.json`. This is Command [N+1] Step 2 and needs
   **explicit approval in a later message**. Registration edits existing files and is **not done here**.

## M. Proposed next commands (NOT executed)
1. **Data-only D-B / D-X audit:**
   - licences, label type and provenance, text availability, splits and overlap;
   - no models;
   - downloads only of what the command explicitly authorises.

   **It must additionally report** [DECISION, r1]:
   - **(i) Retrievable PolitiFact text:** the number of FakeNewsNet **PolitiFact** articles whose text is currently
     retrievable. This is a **count only**, obtained by whatever means that command authorises; **no text retrieval
     happens under AM1**.
   - **(ii) Projected confident errors** in the confident set L at **q = 0.20 / 0.40 / 0.60**:
     - state each as a **projection** with explicit assumptions (expected classifier accuracy under C1, the error
       rate among low-entropy predictions, the class balance, the post-QC article count);
     - mark each as [ASSUME];
     - replace them with real counts **after the classifier freeze**.
   - **(iii) A feasibility verdict:** whether condition **C1 within PolitiFact** (v1.1 R3, the primary confirmatory
     shift) can supply enough confident errors for E1, given the §E re-scope rule. If not, give the options (for
     example C3 or C4 as primary). Adopting one needs a separate amendment (C-3).
2. **X9 pilot:** only if audit 1 passes and §L.4 is approved.
3. **Codebook v0.6 work** on the measurement track (A1 §5 minimum revisions), in parallel with Phase 1 completion.

## N. Proposed (not applied) addition to CLAUDE.md
Under "Versions and phases", after the V2 bullet:
```diff
 - **V2:** six phases: 1 Data → 2 Annotation → 3 Statistics → 4 ABS → 5 RS → 6 Experiments. **Phase 1 is in
   progress.** Check the latest report in `reports/v2_execution/` for the current state.
+  - **Two parallel V2 tracks** (plan amendment AM1 r1, `reports/research_planning/V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r1.md`,
+    once registered):
+    - measurement (D-C): Phase 1 → screening → codebook v0.6 → v0.7 freeze → pilot → stability;
+    - experiment (D-B + D-X): data-only audit → classifier freeze → entropy TTA baseline → confident set L → E1 sample.
+  - E1 annotation waits for frozen codebook v0.7. No D-B confident errors are inspected before v0.7 is frozen and the
+    RQ2a analysis plan is hashed.
+  - Dataset rule: D-B needs article-level veracity labels; every dataset needs a licence, provenance, text and split
+    audit; URL-only retrieval needs explicit authorisation.
```

## Conflicts recorded (not resolved)

| # | Conflict | Where | Handling in AM1 |
|---|---|---|---|
| C-1 | The command's premise is that D-B work "was queued after Phases 1–5". The plans already put the D-B audit in Phase 1 (v1.0 P1.4) and as a parallel branch (master protocol §9) | command vs v1.0 / master protocol | AM1 reframes the change as *activation now*, not reordering (§C) |
| C-2 | §G second-annotator option vs A1 §1 ("only one annotator … no recruitment will happen; inter-annotator reliability is not achievable"), the master protocol single-annotator rules, CLAUDE.md, and the `ber-project-guardrails` skill ("never propose … an inter-rater study") | command vs A1 / skill | included **only as a conditional option**, because the command explicitly requests it. The files needing new versions are listed and none is changed |
| C-3 | New D-B candidates (FineFake, the 2603.25501 datasets) vs E1's primary condition C1 within PolitiFact (v1.1 R3) | command vs v1.1 | candidates for audit only; changing the primary benchmark needs a separate amendment (§D.2) |
| C-4 | The "automatic + human check" route vs the E1 model "baseline + human S/D block" (§9.3) | command vs report §9.3 | the human-coded items are the E1 sample; proxies never replace the human block (§E) |
| C-5 | The plans' event count (v1.0 C1: "≥ 20 events") vs the 10-event register | v1.0 vs register (known as master protocol D-1) | unchanged by AM1; a limitation (L5) |
| C-6 | v1.1 "Unchanged: … the three-annotator design" and the consolidation's "third annotator for E1" vs A1 (single annotator) | v1.1 / consolidation vs A1 | already superseded by A1 (master protocol C5); noted only |
| C-7 | Executive summary Slide 5 vs the actual codebook state and test counts | report vs repository | listed as errata (§K) |
| C-8 (r1) | The §E re-scope options "fewer shift conditions" and "P1 only" change the E1 confirmatory family (report §9.3: Holm across P1, P2 and P4) and condition set (v1.1 R3), while AM1 states it does not change the E1 specification | r1 §E vs report §9.3 / v1.1 R3 | treated as a **pre-specified conditional rule**: a re-scope is a dated, hashed E1 amendment made before annotation, never a silent change. The default E1 specification stands unless that record exists |
| C-9 (r1) | Table 6's header says `epsilon_squared`, while the text below Figure 10 and the executive summary (line 56) call the same values η²_H | report §6.1 | Paper A must verify which statistic is reported (see the Phase 3 R1 η²_H vs ε²_H check in `REPRODUCE.md`) and name it consistently; not resolved here |
| C-10 (r1) | The command says the by-measure reframing means the finding "does not rest on S-label accuracy" | command vs report L1 | only partly true: S and F are AI-assisted labels; only the attribution features are label-free. Stated in §I.1 |
| C-11 (r1) | The command's [CHOOSE] fields for the second annotator (§G) and the Paper A target venue (§I.1) were not filled | command | recorded as **UNDECIDED** rather than guessed; the single-annotator design stays in force |
| C-12 (r1) | §F.4's lock-gated key exception would relax the current hook rule ("never open" keys, hash only), and the `ber-project-guardrails` skill says those keys are never opened | r1 §F.4 vs hook / skill | described only; the hook and skill change is a future command needing approval, and the existing never-open keys are unaffected |

## Not verified in this amendment (to be checked in the data-only audit)
- FineFake: size, label provenance, licence.
- arXiv 2603.25501: dataset list, labels, licences.
- SemEval-2023 Task 3: frame count and English subset licence.
- English headline-incongruity datasets: which exist, and whether they are synthetic.
- The Bulgarian Hugging Face dataset and OBSINFOX: existence, labels, licences.
- FakeNewsNet's current text-retrieval rate.
- GPU and storage estimates (§J, [ASSUME]).
- The claude.ai project-instruction wording (§K.3).
- **Added in r1:**
  - Conference venues and dates (ICWSM 2027 Round 3, WebSci'27), which were offered as choices but not verified
    against official calls.
  - Whether Table 6 reports ε²_H or η²_H (C-9).
  - The PolitiFact retrievable-text count and the confident-error projections (they don't exist yet; they come from
    the audit in §M step 1).
