# V2 Plan Amendment AM1, revision r6: Conference Track and Public Datasets (2026-11-27)

## Changes from r5 (Command [N+6])
- **r5:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r5.md`, SHA-256
  `8b1b681355177fcbd2ac057722ee2f74506d512d408216e50b29d7139496f660`. It is kept unchanged as the record.

| # | Section | Change |
|---|---|---|
| 1 | §E (RS supersession bullet), C-19 row | one clause: "on RS status, AM1 supersedes master protocol §0.2 (confirmatory registry) and §7 (multiplicity families: the RS family is removed as a confirmatory Holm family for E1) and report Table 23 (RS family row). Neither file is edited." |

## Changes from r4 (Command [N+5])
- **r4:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r4.md`, SHA-256
  `f332a490da8e316c6dabcec124fded926873d80f77631e3783ff0a21a6be9c51`. It is kept unchanged as the record.

| # | Section | Change |
|---|---|---|
| 1 | §E points 7–8 | **C-18 resolved:** the pre-registered support criterion is restored (Δ log-loss CI excludes 0 and exceeds the SESOI). The SESOI is ΔAUC ≥ 0.03 and its log-loss equivalent, derived once in S1, labelled "assumption-specific, not a universal conversion", with its assumptions listed, and hashed before any D-B annotation or error inspection. The simulation evaluates exactly this criterion. ΔAUC is secondary and descriptive; there is no mixed-metric rule. r4's "detectable but below" survives only as a descriptive note |
| 2 | §E, conflicts | **C-19:** dates and supersession evidence reported. No document settles it (the master protocol is internally inconsistent), so a **researcher decision** is recorded: RS is exploratory for E1, with the rationale from X8 |
| 3 | §E | **C-19 reconciliation:** on RS status, AM1 supersedes master protocol §0.2 and report Table 23 (neither file edited). The RS family is listed as pre-specified and exploratory, never omitted. F is exploratory everywhere |
| 4 | §E point 2 | **Operational feasibility rule:** power ≥ 0.80 for **every** remaining confirmatory hypothesis (Holm, SESOI criterion) at the fixed H and measured minutes per item; the first feasible option is chosen; option 7 if none of 1–6 is feasible; the per-hypothesis power table is hashed; no discretion |
| 5 | header, §L, conflicts | status changed to r5 (draft); §L.8 and §L.9 closed; C-18 and C-19 marked resolved |

## Changes from r3 (r4, Command [N+4]; kept for the record)
- **r3:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r3.md`, SHA-256
  `d701794b5d5b9b7c6cf35e60c85e61130863fbe1204abaffd6ef46edbe80b758`. It is kept unchanged as the record.

| # | Section | Change |
|---|---|---|
| 1 | §E | **C-16:** master protocol §2.8(b) "annotate only the S/D block" inserted as re-scope **option 2**, with the protocol's own definitions quoted. List renumbered to 7 options, all cumulative. The list **supersedes master protocol §2.8 for E1**, and maps a → 6, b → 2, c → 7 |
| 2 | §E point 7 | **C-17:** metric roles separated. Δ log-loss is the confirmatory test (unchanged); ΔAUC ≥ 0.03 is the SESOI used to generate the simulated effect; there is no conversion threshold. Interpretation rule added. Existing wording quoted; conflict **C-18** recorded (not resolved) |
| 3 | §I.1 | **C-14:** ICWSM 2027 submit-page position recorded, as provided by the researcher. Rule: no repository link or name in the submitted paper during review; link added at camera-ready |
| 4 | §K | the hook false positive recorded as a **known limitation**; no hook change planned; verification commands run separately |
| 5 | §E point 7 | **simulation structure** requirement added: outlet clustering, stratified CE/CC sampling with design weights, conditions, the Holm family; no independence assumption |
| 6 | header, conflicts | status changed to r4 (draft); C-16 and C-17 updated; new conflicts C-18 and C-19 |

## Changes from r2 (r3, Command [N+3]; kept for the record)
- **r2:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r2.md`, SHA-256
  `582e7dbb711e58cff9a142c8334df936b21d9ef39a7b0ea0987792f5f8342842`. It is kept unchanged as the record.

| # | Section | Change |
|---|---|---|
| a | §E | Re-scope options 3 and 4 **swapped**: option 3 now moves **P2** to exploratory (family P1, P4); option 4 also moves **P4** (family P1 only). Rationale recorded |
| b | §E | Options declared **cumulative** ("Each re-scope option is cumulative and includes all reductions in the preceding options"); every "what it keeps" cell updated to match |
| c | §E | **Fixed simulation inputs** recorded: target power 0.80, citing the sampling design §6; annotation budget and minutes per item as [ASSUME] placeholders; other assumptions listed. Rule added: the simulation may not run while any input is a placeholder; final values are dated and hashed first |
| d | §I.1 | **Pre-submission anonymity checklist** added for C-14. It is a checklist only; no repository action |
| e | §G, §L.2 | Second annotator: **UNDECIDED**. The single-annotator design stays in force until a second annotator commits to full independent blind coding |
| f | header, conflicts | status changed to r3 (draft, not for registration); new conflicts C-16 and C-17; C-14 and C-15 updated |

## Changes from r1 (r2, Command [N+2]; kept for the record)
- **r1:** `V2_PLAN_AMENDMENT_AM1_CONFERENCE_TRACK_20261127_r1.md`, SHA-256
  `2ec06feca135224f0ddd2dc2bbaf9615a1501b8e6bf660d58f3f6b61b5592da3`. It is kept unchanged as the record.

| # | Section | Change |
|---|---|---|
| a | §I.1 | Paper A working target set to **ICWSM 2027, 15 Jan 2027 round** [DECISION], using format details as provided by the researcher. Revisable. Full paper vs poster to be decided after the Week 1 literature check |
| b | §I.1 | Paper A's finding stated as the **deduplication contrast itself**. It leads with the label-free attribution features; S/F are secondary (C-10) |
| c | §G, §L.2 | Second annotator: still **UNDECIDED**. The command's choice field `[YES … / NO / UNDECIDED]` was again left unfilled (C-11) |
| d | §E | **C-8 made explicit:** simulate the full family (P1, P2, P4; Holm) first; a pre-listed, **ordered** re-scope set; chosen by simulation output only; dated and hashed before any D-B annotation or error inspection; dropped hypotheses reported as pre-specified-and-dropped; nothing re-scoped after annotation starts |
| e | §F.4, conflicts | **C-12 made explicit:** the existing never-open rule and key files are unchanged. The lock-gated key is a new, separate class whose hook rule needs its own approved command and test before any E1 sample is built |
| f | §I.1, conflicts | **C-9 resolved** (read-only inspection): Table 6's `epsilon_squared` column holds **η²_H = (H − k + 1)/(n − k)**. The correct name is η²_H; both statistics are reported |
| g | header | status changed to r2 |

## Changes from draft (r1, kept for the record)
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
- **Status: REVISION r6, the approved version of AM1, registered under Command [N+6].**
  - Registration will be a separate command after the researcher's review.
  - The draft and r1–r4 remain unregistered records.
- **Date:** 2026-11-27. **Prepared under:** Command [N] (draft), Commands [N+1] to [N+4] (r1–r4) and Command [N+5]
  (this revision).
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
- **Re-scope rule** [DECISION, r1; made explicit in r2 (C-8)]:
  1. **Full family first.** The E1 simulation is run first for the **full registered confirmatory family**: P1, P2
     and P4, with Holm adjustment (report §9.3). It is run under the **SESOI support criterion in point 8**
     (ΔAUC ≥ 0.03 and its S1-derived log-loss equivalent), with the audit's projected and then real confident-error
     prevalence in L.
  2. **If the required n_E1 exceeds the annotation time budget,** exactly one option is chosen from the **ordered list
     below** by the **operational feasibility rule** [DECISION, r5]:
     - **Feasible:** an option is feasible if, at the **fixed budget H** and the **measured minutes per item**, the
       simulated power for **every** remaining confirmatory hypothesis is **≥ 0.80**. Power is Holm-adjusted and
       evaluated under the SESOI support criterion in point 8.
     - **Selection:** the **first feasible option in order** is selected. If none of options 1–6 is feasible,
       **option 7 applies**.
     - **Recording:** the simulation output, the option chosen and the **per-hypothesis power table** are
       **SHA-256 hashed before any D-B annotation**.
     - **No discretion** beyond this rule. The choice uses simulation output only, never any look at D-B labels,
       predictions, errors or annotations. Holm is re-applied over the hypotheses that remain confirmatory.

     **Each re-scope option is cumulative and includes all reductions in the preceding options** [DECISION, r3].

     **Definitions used by option 2, quoted from the master protocol, not reworded** [FACT]:
     - **§2.8(b):** "(b) annotate only the S/D block for E1 (it drops F and RS time);"
     - **S/D block (§6.1):** "Primary predictor block | human S_head, S_body, D (only constructs passing §2.6; others
       exploratory)" and "Expanded model | baseline + S/D block".
     - **F (§2.4, annotation order):** "4. F1–F5;". The ABS definition in §4.1 says "F1–F5 only if stable", and the
       §2.6 rule lists "Exploratory constructs (F, R1–R4)".
     - **RS (§0.2):** "**RS:** the Reasoning-and-Substantiation profile R1–R4, kept separate." The §2.4 annotation
       order gives "5. R1–R4."

     | Order | Re-scope option (cumulative) | What it adds to the reductions | What it keeps |
     |---:|---|---|---|
     | 1 | Reduce non-confirmatory annotation: trim the non-confident reference set to its pre-set minimum, and give E1 priority over D-C validation-set annotation (master protocol §2.8 allocation rule) | annotation allocation only | full family P1, P2, P4 (Holm); SESOI ΔAUC ≥ 0.03; conditions C1–C4; full construct set on D-B items (S/D block + F1–F5 + R1–R4) |
     | 2 | Option 1 **+** **annotate only the S/D block** on D-B items (master protocol §2.8(b)); F1–F5 and R1–R4 annotation on D-B items is dropped | construct set on D-B → S/D block only | full family P1, P2, P4 (Holm); SESOI ΔAUC ≥ 0.03; conditions C1–C4; S/D block |
     | 3 | Options 1–2 **+** restrict human annotation to the primary condition **C1**; C2–C4 become exploratory | condition set → C1 | full family P1, P2, P4 (Holm); SESOI ΔAUC ≥ 0.03; C1; S/D block |
     | 4 | Options 1–3 **+** move **P2** (S × predicted-class interaction) to exploratory | family → **P1, P4** | P1, P4 (Holm over two); SESOI ΔAUC ≥ 0.03; C1; S/D block |
     | 5 | Options 1–4 **+** move **P4** (robustness to outlet and topic controls) to exploratory | family → **P1 only** | P1; SESOI ΔAUC ≥ 0.03; C1; S/D block |
     | 6 | Options 1–5 **+** raise the SESOI to **ΔAUC ≥ 0.05** (master protocol §2.8(a), "a larger SESOI, stated honestly") | SESOI → 0.05 | P1; C1; S/D block |
     | 7 | Options 1–6 are not feasible: **E1 is not conducted as confirmatory** (master protocol §2.8(c), "E1 becomes exploratory"); reported as an exploratory estimate with that status stated | confirmatory status → none | the pre-registered analysis code (run as exploratory); C1; S/D block |

     **Relation to the master protocol** [DECISION, r4]:
     - **This list supersedes master protocol §2.8's re-scope responses for E1.**
     - It **incorporates all three:** §2.8(a) → option 6; §2.8(b) → option 2; §2.8(c) → option 7.
     - The §2.8 allocation rule ("E1 … gets priority") is option 1.
     - **The master protocol file itself is not edited.** The supersession takes effect through AM1's registration.

     **RS status for E1 (C-19)** [DECISION, r5; researcher decision, made before any D-B data exist]:
     - **The decision:** RS (R1–R4) is **exploratory for E1**.
     - **Why a decision is needed:** no existing document settles the question (evidence in the C-19 row of the
       conflicts table).
     - **Rationale:**
       - report §9.1 X8: R4 α 0.15 and all-feature α 0.60, with only R1 at α 0.80;
       - RS is kept as a **profile**, not a composite (master protocol §0.2; report §8.3);
       - Addendum A1 §3 already lists RS R1–R4 as "exploratory" under the single-annotator design.
     - **Supersession:** on RS status, AM1 supersedes master protocol §0.2 (confirmatory registry) and §7
       (multiplicity families: the RS family is removed as a confirmatory Holm family for E1) and report Table 23 (RS
       family row). Neither file is edited.
     - **Reporting:** the RS family is listed in every paper as **pre-specified and exploratory**. It is **never
       omitted**.
     - **Consequence:** option 2 (S/D block only) **drops no confirmatory test**. **F is exploratory everywhere**
       (master protocol §2.6, "Exploratory constructs (F, R1–R4)"; A1 §3).

     **Why P2 is dropped before P4** [DECISION, r3]:
     - **P4** (outlet and topic robustness) protects against the **outlet-confound objection**. Reviewers can
       attribute any S/D effect to outlet or topic composition, so P4 is kept as long as possible.
     - **P2** is an **interaction term** and the **most power-hungry** test. The sampling design §1 item 5 already
       expects it to be "likely underpowered at feasible n".

  3. **Recording.** The re-scope decision (the simulation output, the option chosen and the reason) is written,
     **dated and SHA-256 hashed before any D-B annotation and before any error inspection**, and logged.
  4. **Reporting.** Any hypothesis removed from the confirmatory family is reported in every paper as
     **pre-specified and dropped**, with the reason and the simulation basis. It is never omitted.
  5. **No re-scoping after annotation starts.** From the first annotated D-B item, these are fixed: the conditions,
     outcomes, exclusions, SESOI, n_E1 and the hypothesis family. Any later deviation is reported as a deviation,
     not as a re-scope.
  6. **Status of the ordering:**
     - **Origin:** the options and their initial order were proposed by the assistant in r2 [REC]. The researcher
       then changed the order and made the options cumulative in r3, and inserted the S/D-only option as option 2 in
       r4 [DECISION, r3/r4].
     - The list becomes binding when the researcher **registers** the approved revision.
     - Changing it after registration needs a further hashed amendment, made before any D-B annotation.
  7. **Fixed simulation inputs** [DECISION, r3]:

     | Input | Value | Source / status |
     |---|---|---|
     | Target power | **0.80** | [FACT] sampling design §6: "power ≥ 0.80 [A, convention]". The master protocol specifies no power value |
     | Significance level | α = 0.05 two-sided per confirmatory family; Holm within the family | [FACT] sampling design §6 |
     | SESOI | ΔAUC ≥ 0.03 **and its log-loss equivalent**, derived once in step S1; ΔAUC ≥ 0.05 and its equivalent only under re-scope option 6 (see point 8) | [DECISION, r5; restores the pre-registered criterion]; master protocol §6.1 [R] anchor |
     | Log-loss SESOI equivalent(s) | **[ASSUME: derived in S1 under the documented data-generating assumptions; dated and hashed before any D-B annotation or error inspection]** | point 8 |
     | Annotation time budget H (hours) | **[ASSUME: researcher to set]** | placeholder (master protocol §2.8, decision D-5) |
     | Minutes per item t̄ | **[ASSUME: replaced by the measured pilot rate]** | placeholder. The A1 planning figure of 6–9 min per unit is a planning assumption, not a measurement |
     | Pilot and repeat hours (subtracted from H) | **[ASSUME: from the pilot]** | master protocol §2.8: n_max = (H − pilot − repeats) ÷ t̄ |
     | Confident-error prevalence in L per q (0.20 / 0.40 / 0.60) | **[ASSUME: audit projection, then real counts after the classifier freeze]** | §M step 1(ii) |
     | Benchmark N_target, outlet sizes, entropy distribution | **[ASSUME: from the audit and the frozen classifier on target-dev]** | sampling design §6 procedure; consolidation §7 input list |
     | S/D distributions and their correlation with length | **[ASSUME: from the D-C pilot]** | consolidation §7 input list |
     | Annotation stability (α) for the measurement-error model | **[ASSUME: from the repeat annotation]** | consolidation §7; SIMEX sensitivity (report §9.3) |
     | Class balance | **[ASSUME: from the benchmark audit]** | consolidation §7 input list |
     | Design weights / inclusion probabilities for the stratified CE/CC sample | **[ASSUME: set by the sampling design once the strata sizes are known]** | v1.1 R1 (stratified case–control, design weights) |
     | Bootstrap structure | outlet clusters within strata | [FACT] consolidation §7 input list; report §9.3 |

     **Rule:**
     - **The E1 simulation may not run while any input above is still a placeholder.**
     - The final values are written, **dated and SHA-256 hashed before the simulation runs**.
     - No figure is entered here until it is measured or set by the researcher.

     **Simulation structure (required)** [DECISION, r4]. The E1 power simulation **must model**:
     - **outlet clustering**, matching the outlet-cluster bootstrap of the analysis;
     - the **stratified confident-error / confident-correct sampling with design weights**: the strata
       {CE, CC} × predicted class, plus the non-confident reference stratum, with CC:CE = 1:1 and inverse-π weighting
       (master protocol §6.1);
     - the **condition structure**: C1, and C2–C4 where retained by the re-scope option;
     - the **Holm family** remaining under the chosen option.

     It **may not assume independent observations.**

     **The simulation evaluates exactly the support criterion in point 8.** Power is the share of simulated runs in
     which the **95 % CI lower bound of the population-weighted Δ log-loss lies above the log-loss SESOI equivalent**,
     Holm-adjusted over the remaining family.

  8. **Metric roles and the support criterion (C-17, C-18)** [DECISION, r5; reverses r4's no-conversion rule]:
     - **P1 is supported if** the **95 % CI of the population-weighted Δ log-loss excludes 0 AND exceeds the SESOI**.
       This is the pre-registered criterion, **restored**; the sources are quoted below.
     - **SESOI:** **ΔAUC ≥ 0.03 and its log-loss equivalent**.
       - The equivalent is **derived once in step S1** under the documented data-generating assumptions.
       - It is **dated and SHA-256 hashed before any D-B annotation or error inspection**.
       - The same applies to **ΔAUC ≥ 0.05** and its equivalent under re-scope option 6.
     - **Label:** the equivalent is **"assumption-specific, not a universal conversion"**. Its assumptions, each to be
       documented in S1 [ASSUME until then]:
       1. the base-rate of confident errors in L, and the class balance after design weighting;
       2. the distribution of the baseline model's predicted probabilities (entropy, predicted class, topic,
          outlet group, length);
       3. the data-generating model by which the S/D block shifts log-odds: functional form, and the distribution
          and correlation of the S/D measures;
       4. the measurement error in the human S/D labels (from the repeat-annotation stability);
       5. the outlet-cluster structure and the inverse-π weights;
       6. the cross-validation scheme (outlet-grouped K-fold).
     - **Power simulation:** it generates data in which the S/D block yields ΔAUC = 0.03 (0.05 under option 6). It
       estimates the power of **exactly this criterion**: the CI lower bound above the log-loss SESOI equivalent.
     - **ΔAUC** (balanced sample) stays **secondary and descriptive**.
       - **There is no mixed-metric support rule.** The two metrics are computed on different populations:
         population-weighted for log-loss, balanced for ΔAUC.
     - **Removed from r4:** the "detectable but below the meaningful size" *support* rule.
       - **Kept only as a descriptive reporting note:** when the log-loss CI excludes 0 but does not exceed the
         SESOI, report "detectable but below the pre-specified meaningful size". **P1 is then not supported.**
     - **Existing wording, quoted** [FACT]:
       - **Report §9.3:** "**Primary metric:** Δ log-loss under outlet-grouped cross-validation, population-weighted
         by inclusion probabilities." and "**Inference:** outlet-cluster bootstrap CI; the CI must exclude 0 and exceed
         the pre-registered smallest effect of interest."
       - **Master protocol §6.1:**
         - "Primary metric | Δ log-loss (expanded − baseline), population-weighted (inverse π)";
         - "Secondary | ΔAUC (balanced sample); per-measure AUC; Cliff's δ";
         - "CI / test | … P1 supported if the 95 % CI of Δ log-loss excludes 0 **and** exceeds the SESOI";
         - "Effect size and SESOI | SESOI [U]. [R] anchor it as ΔAUC ≥ 0.03 and its log-loss equivalent, fixed in S1
           from the pilot base rates, before any D-B annotation".
       - **Sampling design §6:** "**Primary effect:** the out-of-sample **Δ log-loss** (base vs base + S/D block),
         with ΔAUC as secondary (v1.1 R1)." and "**Smallest effect of interest (SESOI) [E]:** … the ΔAUC at which
         proxy-informed selection could change Experiment 2 retention decisions, or a Δ log-loss equivalent."
       - **Plan v1.1 R1:** "Metrics: Δ log-loss (primary) and ΔAUC." and "P1 is supported if the CI of Δ log-loss
         excludes 0 **and** exceeds the smallest effect of interest [U]."
     - **C-18 resolved (r5):** r5 adopts these four sources' criterion unchanged. AM1 now agrees with them.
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
   5. **Hook change: described here, NOT implemented** [DECISION, r2 (C-12)].
      - **Existing rule unchanged.** The current never-open hook rule and the existing never-open key files
        (`stage1_pilot_reliability/PRIVATE_key_do_not_share.csv`,
        `PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv`) are **unchanged by AM1**. They stay never-open, with hash
        checks only.
      - **New, separate class.** The E1 key is a **lock-gated key**: blocked like a never-open key until a hashed
        annotation-lock record exists, then readable through a logged unlock.
      - **Its own command first.** Its hook rule needs **its own approved command**, including a **test showing that
        the key cannot be read before the annotation lock**. That command must be completed **before any E1 sample is
        built**.
      - **Expected scope of that command:**
        - a lock-gated filename pattern;
        - the lock-record check;
        - tests for blocked-before-lock and readable-after-lock;
        - a test confirming the existing never-open keys stay blocked.
   6. **A role split remains preferable** if a second person is available: one person runs the pipeline, the other
      annotates. It is not a precondition for enforced blinding.
   - **What enforced blinding cannot remove:** the researcher's knowledge of the hypothesis (limitation L4).

## G. Second-annotator option (conditional; researcher decision [UNDECIDED])
- **Researcher decision (r3):** **UNDECIDED** [DECISION, r3]. **The single-annotator design (Addendum A1) stays in
  force until a second annotator commits to full independent blind coding.**
- **History:** in r1 and r2 the choice field was left unfilled (C-11):
  - Command [N+1] offered "YES (teammate as second coder on a reliability subset; successor to Addendum A1
    required)", "NO (single annotator stays; stability, not reliability, L3)" or "UNDECIDED";
  - Command [N+2] offered "YES (teammate, role only, commits to full independent blind coding)", "NO" or
    "UNDECIDED".
- **If YES is chosen later,** the condition recorded in Command [N+2] applies: the teammate **commits to full
  independent blind coding** of the reliability subset.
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

### I.1 Conference timeline assumption [DECISION, r1; target added in r2]
- **Planning assumption:** a **near deadline**. The conference may be weeks away.
- **Priority order:**
  1. **Paper A first.** It covers the V1 syndication effect and the collection-reliability lessons; its evidence
     already exists.
  2. **Paper C** (main research question) continues on the experiment track and is **not rushed**.
  3. **Paper B** follows the measurement track.
- **Working target for Paper A: ICWSM 2027, 15 January 2027 submission round** [DECISION, r2]. This is a working
  target and can be revised.
  - **Formats, as provided by the researcher** from the official submission page [researcher-provided; not
    re-checked in this command, which allows no network access]:
    - full paper: up to 11 pages, 8 recommended, references count towards the limit;
    - poster: up to 5 pages;
    - both double-blind.
  - **Full paper or poster:** decided **after the Week 1 literature check**. That check is referenced here but not yet
    specified in any project document.
  - **Double-blind consequences for Paper A** [REC]:
    - anonymise the repository, author and institution references;
    - do not cite the public GitHub repository under the authors' names during review.
  - **Pre-submission anonymity checklist (C-14)** [DECISION, r3]. This is a **checklist only: no action is taken on
    any repository under this command.**
    - [ ] **Audit** for identifying information:
      - [ ] the public repository's contents;
      - [ ] the commit history and author metadata (names, emails);
      - [ ] usernames;
      - [ ] README references;
      - [ ] dataset links;
      - [ ] project documentation;
      - [ ] supplementary material.
    - **ICWSM 2027 position (r4)** [researcher-provided from the official submit page; not re-checked in this command,
      which allows no network access]:
      - the anonymity requirement does **not extend outside the review process**;
      - the page does **not mention code or anonymised repositories**.
    - **Rule** [DECISION, r4]: **the submitted paper neither links nor names the repository during review.** The
      repository link is added at **camera-ready**. The remaining checklist items stay as a precaution.
    - [ ] Optional, only if a reviewer-facing artefact is ever needed: link only a genuinely anonymised repository,
      with no identifying history, usernames, metadata or project names. The default under the rule above is no link.
    - [ ] **After the decision,** make the real repository public, subject to ICWSM policy.
    - [ ] Confirm that no paper text, figure, file name or path reveals the authors, institution or the project's
      repository name.
- **Paper A's finding: the deduplication contrast itself** [DECISION, r2].
  - **The claim:** the V1 sensationalism (S) event effect is largely an **artefact of syndication**, while the
    **label-free attribution features stay stable** under the same deduplication.
  - **Presentation order:** **lead with the attribution features** (no labels involved); give S and F as
    **secondary** evidence, explicitly marked as AI-assisted labels (L1, C-10).
- **Evidence by measure** (V1, 6 events; deduplication = one record per content cluster; statistic = **η²_H**, see
  C-9):

  | Order | Measure | Type of measure | η²_H all records | η²_H one per cluster | Pattern | Source |
  |---:|---|---|---:|---:|---|---|
  | 1 | **Attribution features** (R1, e.g. attribution verbs /1k; attributed-sentence share) | automatic text features (no labels) | 0.273; 0.244 (input groups, n = 517) | 0.274; 0.243 (n = 486) | **stable** | [FACT: report §8.3(b) Table 19; interpretation "unchanged by deduplication (η²_H about 0.21–0.27)"] |
  | 2 | S (sensationalism) | AI-assisted label (secondary) | 0.232 (n = 702; 9/15 pairs significant) | 0.043 (n = 486; 2/15) | **inflated by syndication** | [FACT: report §6.1 Table 6; text below Figure 10; executive line 56] |
  | 3 | F (framing) | AI-assisted label (secondary) | 0.154 (8/15) | 0.174 (8/15) | **stable** | [FACT: report §6.1 Table 6] |
  | 4 | D (misalignment) | AI-assisted label (secondary) | 0.045 (4/15) | 0.027 (0/15) | small throughout | [FACT: report §6.1 Table 6] |

  - **Statistic naming: C-9 resolved** [FACT; read-only inspection, Command [N+2]]:
    - **What the code computes.** `scripts/phase3_dedup_sensitivity_20261122.py` (line 64) computes the column named
      `epsilon_squared` as `max(0, (H − k + 1)/(n − k))`. That is **η²_H** (Tomczak & Tomczak 2014), not
      ε²_H = H/(n − 1). The original `phase3_event_inferential_analysis.py` (line 74) uses the same formula under the
      same name.
    - **Confirmed by the verification script.** `scripts/phase3_verification_and_robustness_20261123.py` (lines 9–10,
      52–57, check at line 146) states and tests that "the existing column `epsilon_squared` = (H − k + 1)/(n − k),
      which is eta^2_H", and reports ε²_H separately.
    - **Table 19.** `scripts/report_20261124/build_report_assets.py` (line 73) computes **η²_H** = (H − k + 1)/(n − k)
      for the RS event tests.
    - **The correct name is η²_H.** The report text is right and Table 6's column header is a misnomer. The header is
      not changed here, because existing reports are never overwritten (see §K).
    - **Both statistics**, recomputed from Table 6's saved H and n with k = 6 (arithmetic only):

      | Measure | Analysis | n | H | η²_H | ε²_H = H/(n − 1) |
      |---|---|---:|---:|---:|---:|
      | S | all records | 702 | 166.425 | 0.2319 | 0.2374 |
      | S | one per cluster | 486 | 25.861 | 0.0435 | 0.0533 |
      | F | all records | 702 | 112.082 | 0.1539 | 0.1599 |
      | F | one per cluster | 486 | 88.524 | 0.1740 | 0.1825 |
      | D | all records | 701 | 36.413 | 0.0452 | 0.0520 |
      | D | one per cluster | 485 | 18.030 | 0.0272 | 0.0373 |

      The all-records rows match the saved robustness output
      `reports/final_evidence/phase3_audit_20261123/R1_R2_omnibus_effect_sizes_and_CIs.csv`:
      - η²_H = 0.2319 / 0.1539 / 0.0452;
      - ε²_H = 0.2374 / 0.1599 / 0.0520.

      Under either statistic the conclusion is the same: S drops by more than 75%, F does not drop.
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
5. **Report Table 6's column header `epsilon_squared` is a misnomer** (added in r2; C-9).
   - **What it holds:** η²_H.
   - **Where else the misnomer appears:** the same column name occurs in the Phase 3 output tables
     (`Phase3_Analysis/tables/event_kruskal_wallis_tests.csv`, `reports/final_evidence/task3_*`) and the report asset
     `T06_v1_event_effects_dedup`.
   - **Not changed here:** these are V1 or existing outputs.
   - **Every paper must label the values η²_H.**
6. **Known limitation: guard-hook false positive** (added in r4).
   - **What happens:** `.claude/hooks/ber_guard.py` blocks a shell command that mentions a protected V1 path and
     also contains a write-like token anywhere, including a `>` inside quotes or in `<( … )`. This happened in
     Command [N+3], during a read-only verification command. Nothing ran.
   - **No hook change is planned** [DECISION, r4].
   - **Practice:** run verification commands **separately**. The V1 hash check goes on its own, never combined with
     redirections or diffs.

## L. Open decisions for the researcher
1. **Paper A target:** ICWSM 2027, 15 Jan 2027 round [DECISION, r2; working target, revisable]. Still open:
   - full paper or poster (after the Week 1 literature check);
   - targets for Papers B and C: **[UNDECIDED]**.
2. Second annotator, yes or no (§G): **[UNDECIDED]** (r3). The single-annotator design stays in force until a second
   annotator commits to full independent blind coding.
3. **New in r3:** the annotation time budget H and the other placeholder simulation inputs (§E point 7). These must
   be set before the E1 simulation can run.
4. GPU access (§J; S-9): **[UNDECIDED]**.
5. Approval of private X9 use of licence-unknown data (§H): **[UNDECIDED]**.
6. Registration of AM1 in the ledger and `PLAN_VERSION_MANIFEST.json`: a **separate command after the researcher
   reviews r3** (Command [N+3] step 3). Registration edits existing files and is **not done here**.
7. ~~Whether to add the master protocol §2.8 option (b) to the re-scope list (C-16)~~. **Decided in r4:** it is
   option 2.
8. ~~C-18~~. **Decided in r5:** the pre-registered log-loss support criterion is restored, with the SESOI equivalent
   derived in S1.
9. ~~C-19~~. **Decided in r5:** RS is exploratory for E1; option 2 drops no confirmatory test.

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
| C-9 (r1; **resolved r2**) | Table 6's header says `epsilon_squared`, while the text below Figure 10 and the executive summary (line 56) call the same values η²_H | report §6.1 | **Resolved by read-only inspection:** the scripts compute η²_H = (H − k + 1)/(n − k); the header is a misnomer; the correct name is η²_H; both statistics are given in §I.1; erratum §K.5 |
| C-10 (r1) | The command says the by-measure reframing means the finding "does not rest on S-label accuracy" | command vs report L1 | only partly true: S and F are AI-assisted labels; only the attribution features are label-free. Stated in §I.1 |
| C-11 (r1; updated r2) | The choice fields were not filled: r1 for the second annotator and the Paper A venue; r2 for the second annotator again | commands [N+1], [N+2] | Paper A venue now recorded (ICWSM 2027, from Command [N+2] item 1a). Second annotator **still UNDECIDED**; the single-annotator design stays in force |
| C-12 (r1; made explicit r2) | §F.4's lock-gated key would relax the current hook rule ("never open" keys, hash only), and the `ber-project-guardrails` skill says those keys are never opened | r1 §F.4 vs hook / skill | **r2:** the existing rule and keys are explicitly unchanged; the lock-gated key is a separate class needing its own approved command and test, completed before any E1 sample is built. The skill text will need a matching note in that command |
| C-13 (r2) | "Format decided after the Week 1 literature check" refers to a check not defined in any project document | Command [N+2] vs project docs | recorded as referenced but unspecified (§I.1); define it in a future command |
| C-14 (r2; checklist r3) | ICWSM review is double-blind, but the project's GitHub repository is public under the authors' account, and Paper A's evidence lives in it | venue rules vs repository | **r3:** pre-submission anonymity checklist in §I.1 (checklist only; no repository action). **r4:** the researcher-provided ICWSM position is recorded (anonymity does not extend outside review; no mention of code or repositories). Rule: no repository link or name in the submitted paper; link at camera-ready. Resolved as a rule; the venue text itself was not re-checked here |
| C-15 (r2; updated r3) | The re-scope option order was first written by the assistant on request | Command [N+2] item 1d | **r3:** the researcher revised it (swap, cumulative), so the list is now researcher-directed. It becomes binding on registration |
| C-16 (r3) | The master protocol §2.8 already pre-registers re-scope responses for "n_max below n_E1": (a) a larger SESOI; (b) **annotate only the S/D block for E1** (dropping F and RS time); (c) E1 becomes exploratory. AM1's ordered list contains (a) as option 5 and (c) as option 6, but **not (b)** | AM1 §E vs master protocol §2.8 | **not resolved:** AM1 does not silently add or drop (b). [REC] (b) reduces annotation time without touching the family, SESOI or conditions, so it would fit as an early option (e.g. alongside option 1). It needs a researcher decision (§L.7). Until then the master protocol's (b) and AM1's list co-exist, and the registration command should settle precedence. **Resolved in r4:** (b) is option 2; the AM1 list supersedes §2.8 for E1 and maps a → 6, b → 2, c → 7 |
| C-17 (r3; addressed r4) | The SESOI is anchored as ΔAUC ≥ 0.03 (master protocol §6.1 [R]), but the sampling design §6 makes **Δ log-loss** the primary effect, with ΔAUC secondary, and E1's primary metric is Δ log-loss (report §9.3) | AM1 §E vs sampling design §6 / report §9.3 | **r4:** the metric roles are separated (§E point 8): log-loss is the test, ΔAUC is the SESOI generating the simulated effect, no conversion threshold. This produces conflict **C-18** |
| C-18 (r4) | The r4 metric-roles rule (no log-loss SESOI; "detectable but below the pre-specified meaningful size" wording) vs the existing P1 support criterion in **report §9.3**, **master protocol §6.1**, **sampling design §6** and **plan v1.1 R1**. All four require the **Δ log-loss CI to exclude 0 and exceed the SESOI**, which needs a log-loss-scale SESOI ("its log-loss equivalent", master protocol §6.1) | r4 §E point 8 vs report §9.3 / master protocol §6.1 / sampling design §6 / v1.1 R1 | **Resolved in r5** (researcher decision): the pre-registered criterion is restored (option ii); the log-loss SESOI equivalent is derived once in S1, labelled assumption-specific, and hashed before any D-B annotation; the simulation evaluates exactly this criterion; there is no mixed-metric rule; "detectable but below" is kept only as a descriptive note |
| C-19 (r4) | Option 2 drops F1–F5 and R1–R4 annotation on D-B items. The master protocol §0.2 confirmatory registry lists "**the RS family**" (v1.1 R4), and Table 23 lists an "RS family" hypothesis that needs "R1–R4 labels" on the same sample. Addendum A1 §3 already makes RS "exploratory" | AM1 option 2 vs master protocol §0 / report Table 23 / A1 §3 | **Resolved in r5 by researcher decision**, because no document settles it. **Evidence:**<br>(1) **Dates:** all three documents are dated **2026-11-24**: master protocol "Version 1.0 · Date: 2026-11-24"; Addendum A1 (title, 2026-11-24); project report "status at 24 November 2026". File modification times (last-modified, weak evidence of order only): v1.1 11:54, A1 13:06, master protocol 15:46, report 18:12.<br>(2) **Within the master protocol:** it "Consolidates … Addendum A1", yet keeps "the RS family" in the §0.2 confirmatory registry and in its §7 multiplicity families ("Holm within each confirmatory family (E1: P1, P2, P4; RS family; E2-P5 alone)"). Its own §5.2 is headed "Validation plan (all exploratory under A1)", and §2.6 lists "Exploratory constructs (F, R1–R4)". The master protocol is therefore **internally inconsistent** on RS status.<br>(3) **Explicit supersession:** master protocol C5 supersedes only the v1.1/consolidation annotator count and the "850–950 double-annotated items" (by A1 and consolidation C2). It says **nothing about RS status**.<br>(4) **Report Table 23** lists "RS family | RS dimensions add value | … | not yet executable | Part C codebook", with no confirmatory or exploratory label.<br>**Decision:** RS is exploratory for E1 (rationale in §E); on RS status, AM1 supersedes master protocol §0.2 (confirmatory registry) and §7 (multiplicity families: the RS family is removed as a confirmatory Holm family for E1) and report Table 23 (RS family row). Neither file is edited; the RS family is listed as pre-specified and exploratory; option 2 drops no confirmatory test; F is exploratory everywhere |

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
