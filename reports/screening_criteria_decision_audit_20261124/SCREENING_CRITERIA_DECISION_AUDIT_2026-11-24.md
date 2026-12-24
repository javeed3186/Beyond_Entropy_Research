# Screening Criteria Decision Audit, D-A to D-H (static review, 2026-11-24)

**Nature of this document.** A methodological review with recommendations.
- **Nothing here is approved or implemented.** The codebook, QC protocol, screening tool, instructions and data are
  unchanged. No screening decision was made, and no live article, table, log or process was accessed.
- **Examples** are generic or synthetic; no live article was examined.

**Sources (static only):**
- `reports/screening_criteria_audit_20261124/REL_CRITERIA_AUDIT_2026-11-24.md` (the "criteria audit");
- `reports/research_planning/phase1_quality_control/PHASE1_V2_ARTICLE_QC_PROTOCOL_20261124.md` (the "QC protocol": §1
  relevance, §3 dates, §4 types, §7 text, §14–15 multi-event, §16 reason codes, §17 decision logging, §18 two-stage
  design);
- `phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` (§6 insufficient evidence, §7 edge cases);
- `event_list.csv` (event names, keywords, anchor notes);
- `scripts/v2_screening/RELEVANCE_DECISION_GUIDE.md` and `SCREENING_INSTRUCTIONS.md`;
- `reports/screening_workload_feasibility_20261124/SCREENING_WORKLOAD_FEASIBILITY_2026-11-24.md` (the "workload
  report");
- `reports/research_planning/sampling_design/SAMPLING_DESIGN_POWER_AND_PILOT_PLAN_V2_20261124.md`;
- `reports/research_planning/V2_REMAINING_PHASES_MASTER_EXECUTION_PROTOCOL.md` (the "master protocol", unapproved);
- `Beyond Entropy — Recovery Research Design (Stage 1 Stage 2).md` §A (research question).

**Labels:**
- **[APPROVED]** = part of the planning framework approved by the researcher (plans v1.0 + v1.1);
- **[DOC]** = a documented rule in a source that is *not* approved for execution;
- **[PROPOSED]** = proposed in a planning document, not approved;
- **[REC]** = this audit's recommendation;
- **[DECIDE]** = requires the researcher's approval.

---

## 1. Executive summary
1. **The event register already leans towards a narrow scope.** Seven anchor notes are explicit narrowings: "rather
   than the full shutdown period", "the full ongoing epidemic", "the full storm lifecycle", "the full multi-day
   conference", "the full conference" and "the full ceremony" (`event_list.csv`, notes for E001, E003, E006, E007,
   E008, E009). A pure news-episode scope would contradict the register's own wording.
   - **[REC] D-A:** a hybrid scope. The anchor occurrence, plus *direct developments* of it within the existing window,
     tied to the anchor by an explicit test.
2. **REL-2 should be evidence, not a gate** (**[REC] D-B: screening aid**). Used as a necessary condition it would
   select on article structure and length; REL-1 must govern.
3. **No paragraph count should decide relevance** (**[REC] D-C**). Extracted text has unreliable paragraph
   boundaries, and any count requirement indirectly selects on length, a covariate of the constructs. Short items
   are judged by REL-1 alone.
4. **Pre-event items** (**[REC] D-D:** exclude anticipatory pieces whose subject is an occurrence that has not
   happened). Record them under a **new proposed code `REL_PRE_EVENT`**; adding it needs approval and a schema-list
   update, so `REL_OFF_EVENT` with a fixed note prefix is the fallback.
5. **Round-ups** (**[REC] D-E:** a two-part rule): the event is in the headline or lead, **and** it is the largest
   single topic covering at least about half of the body text. Otherwise `REL_MULTI_STORY`.
6. **Scope cards** (**[REC] D-F:** yes): a template is provided (§5), deliberately unpopulated.
7. **Freeze before screening** (**[REC] D-G:** freeze an operational REL table, version-stamped and hashed, before
   the first screening decision). REL-1, REL-3 and REL-5 are close to usable; REL-2 and REL-4 need the definitions
   above.
8. **Single-screener reliability** (**[REC] D-H:** a blinded intra-rater re-screen after a time gap). Report it as
   stability, never as reliability. The size waits for the workload reconciliation.

**Screening remains blocked** until D-A to D-G are decided and frozen, and the screening frame is final (§8).

---

## 2. Approved requirements vs documented rules vs open decisions
| Item | Status | Source |
|---|---|---|
| Research question (RQ2a/RQ2b); the D-C corpus serves measurement, D-B carries the confirmatory tests | [APPROVED] | Recovery Design §A; plans v1.0 §A–C, v1.1 |
| "a fixed random sample per event-day from the complete pool"; syndication rule fixed before sampling | [APPROVED] | plan v1.0 C1 |
| Event register (10 events, anchors, 7-day windows) | in use, unchanged (the count conflicts with v1.0's ≥ 20; master protocol D-1) | `event_list.csv` |
| REL-1 … REL-5 | [DOC], **not approved**: QC protocol header "NOT VALIDATED, NOT IMPLEMENTED, NOT APPROVED FOR EXECUTION"; REL-2 is [B] | QC protocol §1 |
| Exclusion reason codes (REL_OFF_EVENT, REL_PASSING_MENTION, REL_MULTI_STORY, DATE_*, TYPE_*, …) | [DOC] | QC protocol §16; mirrored in `scripts/v2_data/v2_schema.py` REASON_CODES |
| Date window rule DT-2 (`window_start ≤ pubdate_best < window_end`) | [DOC] | QC protocol §3 |
| Multi-event linkage and primary-event rule | [DOC] | QC protocol §14–15 |
| MULTI_STORY definition ("several unrelated stories and no single article can be identified") | [DOC], codebook draft | codebook §6–7 |
| Two-stage screening with random order per event-day and a stopping rule | [PROPOSED] | QC protocol §18; master protocol §1.3 |
| Double screening on ≥ 20 % | [DOC] but infeasible (single screener) | QC protocol §1, §17 |
| Blinded screening interface; eligibility filter | implemented 2026-11-24 (tool behaviour, not a criterion) | `scripts/v2_screening/README.md` |
| D-A … D-H | **open** | criteria audit |

---

## 3. Detailed analysis

### D-A — Event scope
The register defines each event by a name, keywords and an anchor note (`event_list.csv`). Discovery used queries
that are often **episode-level** (for example `"Hurricane Genevieve"`, `"Ebola" AND "Bundibugyo"`), over a 7-day window
from the anchor date (`QUERY_CHOICES.json` as documented in the project report). Relevance therefore has to narrow
from query scope to event scope.

| | Option A: anchor occurrence | Option B: news episode | Option C: hybrid (anchor + direct developments) |
|---|---|---|---|
| **Operational definition** | Main subject = the specific occurrence named (the declaration, the classification, the announcement, the incident, the vote) | Main subject = any part of the story to which the anchor belongs, published in the window | Main subject = (a) the anchor occurrence **or** (b) a *direct development* of it: a consequence, response, reaction, investigation or impact that is caused by or explicitly responds to the occurrence, with the occurrence explicitly referenced in the headline or lead |
| **Includes** | reports of the occurrence itself | everything in (C) plus background, earlier phases, parallel developments | occurrence reports; aftermath, impacts, official responses, reactions to it |
| **Excludes** | consequences, reactions, impacts as main subject | only off-topic items | background or parallel developments not caused by the anchor; earlier phases; general coverage of the wider context |
| **Contamination risk** | low (homogeneous) | **high**: episode boundaries differ by event type (an epidemic or conference episode is open-ended; a blast or vote is not) | moderate; controlled by the "direct development + explicit reference" test |
| **Event comparability** | high in definition, but sizes collapse unevenly (an announcement has few pure-occurrence reports) | low: event types differ in episode breadth | moderate to high: same two-part rule for all events |
| **Volume** | lowest | highest | intermediate |
| **Fit with the register** | consistent | **inconsistent** with the explicit narrowing notes (E001, E003, E006–E009) | consistent: the anchor stays primary |
| **Fit with the research question** | narrow presentation range (mainly breaking reports) | mixes presentation of the event with presentation of its context | covers breaking and follow-up presentation of one defined occurrence |

**Event types (no live articles examined):**
- **Declaration** (E003 PHEIC): under C, an article on the declaration or on responses to it (travel advice, funding
  issued *because of* the declaration) qualifies. General outbreak coverage that does not reference the declaration
  does not. Ambiguous: a vaccine-development story mentioning the emergency status in its lead.
- **Classification** (E006 Category 5): under C, intensification and Category 5 reports qualify, as do impacts
  attributed to the storm at or after the designation. Ambiguous: surf or impact warnings that name the storm but not
  the category.
- **Discrete announcement** (E007 keynote, E008 launch, E009 Best Picture): under C, the announcement and direct
  reactions qualify. Other announcements at the same conference or ceremony do not (the register says "rather than
  the full conference / ceremony"). Ambiguous: a ceremony recap whose lead names the Best Picture result.
- **Attack or incident** (E002): under C, the incident, casualties, investigation and arrests linked to it, and
  official reactions qualify. Ambiguous: broader security-policy pieces citing the blast.
- **Ongoing event with developments** (E001 shutdown ending): the anchor is the resolution or vote. Consequences of
  reopening (services resuming, back pay) qualify under C. Coverage of the shutdown period itself does not.

**Temporal window.** No new dates are needed. Use the existing register window (anchor date to anchor + 6 days,
inclusive; QC protocol §3 DT-2 with `pubdate_best`). Direct developments qualify only if published in that window.

**[REC] Option C (hybrid)**, with the two-part test written once and applied identically to all events, plus a scope
card per event (D-F).

### D-B — Role of REL-2
| Interpretation | Consequence |
|---|---|
| Necessary condition | Excludes on-event articles with an anecdotal lede (event first named after paragraph 3) and short briefs; selects on structure and length; can override REL-1 by excluding main-subject articles |
| **Screening aid** | REL-1 governs. REL-2 evidence (headline or lead mention plus further treatment) supports an INCLUDE; its absence prompts a closer read, never an automatic exclusion. Consistent with REL-5 and with "pre-screen never excludes" (QC protocol §1) |
| Sufficient condition | Includes articles whose headline teaser plus one paragraph mention the event while their main subject is different; contradicts REL-1 and REL-5 |

**[REC] Screening aid.** It is the only reading that never overrides REL-1 and keeps a single screener's task to one
governing question.

### D-C — Paragraphs and short items
- **Boundaries:** extracted text separates blocks by line breaks. Extraction can merge paragraphs, split them at
  embedded media, and include captions, bylines or "Read more" lines. The T3 audit found a keyword only in a
  related-link line (criteria audit, REL-2). Bullet lists produce many short blocks. A paragraph count is therefore
  **not a stable property** of the text.
- **Length bias:** any requirement of the form "first k paragraphs + m further paragraphs" excludes complete short
  briefs and favours long articles. Length correlates with RS features (project report Table 21, ρ up to 0.28) and is
  a planned covariate. Selecting on it would shift the measured distributions.

**[REC]:**
1. **No paragraph count is a criterion**, necessary or sufficient.
2. REL-2 evidence uses the reading-level notion of the **lead**: the headline and the opening of the text (about the
   first three text blocks or about the first 100 words, whichever is longer). It is used only as evidence (D-B).
3. **Short items** (for example a single block, or under about 150 words; the threshold is for display only) are
   judged by REL-1 alone. Shortness is never a reason code.
4. Record length and keep it available for a sensitivity analysis, as already planned.

### D-D — Pre-event articles
The window starts at the anchor date, so only items published on or after it are discovered. Pre-event items can
still appear: previews published on the anchor day before the occurrence (for example before an evening ceremony or a
scheduled vote), and forecasts of an outcome not yet reached. Publication dates are day-level in the discovery
metadata, so **tense and content**, not timestamps, reveal pre-event status.

| Option | Assessment |
|---|---|
| Include all | mixes speculation and previews with coverage of the occurrence; the presentation of predictions differs systematically |
| Exclude all | also removes in-progress reports (a storm intensifying toward the classification on the anchor day) that are about the occurrence |
| **Conditional** | include if the main subject is the anchor occurrence **as having happened or as happening**; exclude if the main subject is an **anticipated** outcome (prediction, preview, "what to expect", how-to-watch) |

**[REC] Conditional exclusion**, with a dedicated proposed code **`REL_PRE_EVENT`**.
- **Why a new code:** none of the existing codes fits. `DATE_OUT_OF_WINDOW` is about dates; `REL_OFF_EVENT` hides the
  reason.
- **What it requires:** approval, plus an update to the reason-code lists in the QC protocol §16 and
  `v2_schema.REASON_CODES`.
- **Fallback if no new code is wanted:** `REL_OFF_EVENT` with the mandatory note prefix "PRE-EVENT:".

Preparatory actions qualify only if they respond to a hazard or occurrence that already exists. For example,
evacuations ordered because of a storm already at or near the anchor classification qualify; generic seasonal
preparedness does not.

### D-E — Round-ups and multi-event articles
| Approach | Advantages | Disadvantages |
|---|---|---|
| Central focus (unquantified) | quick | "dominates" is undefined; inconsistent across sessions |
| Minimum proportion of substantive text | quantifiable | a single screener cannot count words reliably; arbitrary cut-off |
| Independently identifiable and materially covered | inclusive | admits digests where the event is one item among many (conflicts with REL-1) |
| Dedicated section | fits live pages | a section can be a small part of the page |

**[REC] Two-part rule (screener-estimable):**
1. The event (scope per D-A) appears in the **headline or lead**; **and**
2. Event-related text is the **largest single topic** in the captured body and makes up **about half or more** of it,
   estimated by scrolling, not counted.

Otherwise the item is `REL_MULTI_STORY`. Live blogs are judged on the captured snapshot (codebook §7); its source,
publisher or archive, is already in the provenance.

If neither condition can be judged confidently → UNSURE, then a second look with the full text, then HOLD if still
unresolved.

Articles linked to two register events follow QC protocol §14–15. None exist in the current discovery data (zero
cross-event articles, per the discovery verification report).

### D-F — Event scope cards
**[REC] Yes, for all 10 events,** written and frozen before screening. They make D-A operational, give a single
screener a stable reference, and make the scope auditable. The template is in §5. The cards must be filled from the
register and from verified public facts by the researcher; this audit does not populate them.

### D-G — Formal approval of REL-1 to REL-5
**[REC]** Freeze one versioned operational table (§4), with an approval date, a SHA-256 hash, and an entry in the
decision ledger. Do this **before the first screening decision**, and do not change it during screening. Any change
afterwards creates a new version, and decisions made under different versions are reported separately.

- **Clear enough today:** REL-5. REL-1 is clear in principle but depends on D-A. REL-3 is clear once D-A and D-D are
  set.
- **Need operational definitions:** REL-2 (D-B, D-C) and REL-4 (D-E).
- **Selection-bias risks:** REL-2 as a gate (length and structure); REL-4 (excludes live and round-up formats);
  narrow scope (excludes follow-up formats).
- **Construct-contamination risks:** none of the criteria refers to presentation, outlet or veracity. This is good,
  and it must be preserved: no scope-card wording may refer to tone, sensationalism or credibility.
- **Separate exclusion reasons:** keep REL_OFF_EVENT, REL_PASSING_MENTION and REL_MULTI_STORY distinct, and add
  REL_PRE_EVENT (D-D). Type and text codes remain QC-stage codes.

### D-H — Single-screener stability
**Why intra-rater is not inter-rater.** Re-screening by the same person measures **temporal stability** of one
person's judgements. It cannot reveal systematic personal bias (the same misreading repeats), so it establishes
neither reproducibility by others nor objectivity. It must never be reported as inter-rater reliability. Agreement
with an AI system is not human reliability (an existing project integrity rule).

**[REC] Procedure (the size is decided later, with the workload report §4):**
1. **Sample:** a random subset of already-screened items, stratified by event only, not by first decision, so the
   agreement estimate is not distorted. A separately reported targeted check of UNSURE/HOLD items is optional.
2. **Gap:** at least about 7 days after the first decision (master protocol §1.3 proposes ≥ 7 days for screening).
3. **Blinding:** items reappear with new screening IDs, interleaved in random order with new items. Earlier decisions
   are not shown, and the re-screen labels are stored separately.
4. **Recording:** first and repeat decisions are stored as separate records. **The first decision stands** as the
   analysis decision (a rule fixed in advance); disagreements are logged, not resolved after the fact.
5. **Reporting:**
   - percentage agreement with a Wilson 95 % CI;
   - Cohen's κ between the two occasions, labelled "intra-rater (test–retest) κ", with its prevalence sensitivity
     noted;
   - positive- and negative-specific agreement;
   - the 3×3 table (INCLUDE / EXCLUDE / UNSURE), including where reason codes disagree;
   - limitations: memory effects, the single person, no objectivity claim.
6. **Tooling:** the current screening tool has no re-screen mode; it would need one (new IDs, separate store). That
   is implementation work, not part of this audit.

---

## 4. Proposed operational REL table (NOT APPROVED)
| Criterion | Function | Proposed operational definition | Status | Borderline handling | Exclusion code | Remaining uncertainty |
|---|---|---|---|---|---|---|
| REL-1 Main subject | the governing relevance criterion | the article's main subject is the event **as scoped on its card** (D-A option C): the anchor occurrence or a direct development of it explicitly referenced in the headline or lead | **necessary and sufficient** (the governing test) | UNSURE → second look (full text, ≥ 24 h later) → HOLD if unresolved | REL_OFF_EVENT; REL_PASSING_MENTION (event mentioned but not the main subject) | applying "direct development" consistently; depends on the scope cards |
| REL-2 Prominence evidence | helps the screener locate the event | event or defining terms in the headline or lead, plus further treatment in the body | **screening aid only**; never excludes or includes on its own | absence prompts a full read, never an exclusion | none | none once adopted as an aid |
| REL-3 Follow-ups | admits consequences | covered by D-A option C (direct developments within the window) | part of REL-1 | causal link unclear → UNSURE | REL_OFF_EVENT | second-order effects (D-A examples) |
| REL-3a Pre-event (new) | excludes anticipation | main subject is an outcome not yet happened (preview, prediction, what-to-expect) | exclusion rule | tense or content unclear → UNSURE | **REL_PRE_EVENT** (proposed) or REL_OFF_EVENT + "PRE-EVENT:" | day-level dates; same-day items |
| REL-4 Round-ups | excludes digests | event in headline or lead **and** largest single topic covering about half or more of the body | exclusion rule | estimate unclear → UNSURE | REL_MULTI_STORY | screener estimation error near the half mark |
| REL-5 No keyword sufficiency | guards against query reliance | neither discovery queries (including title-field), keyword hits nor automated pre-screen results establish relevance; none is shown to the screener | constraint | — | — | none |

---

## 5. Event scope card template (template only; not populated)
```
EVENT SCOPE CARD — version: ____   approved by: ____   date: ____   card SHA-256: ____
Event ID:                    (from event_list.csv)
Event name:                  (verbatim from event_list.csv)
Anchor occurrence:           (the single occurrence the event is about — one sentence, from the register)
Anchor date / window:        (register anchor date; window = anchor date to anchor + 6 days inclusive, per register)
Register anchor note:        (verbatim from event_list.csv)
INCLUDED (main subject is):
  1. The anchor occurrence itself.
  2. Direct developments caused by / responding to it, with the occurrence referenced in headline or lead:
     – qualifying development types for this event: ____ (e.g. responses, impacts, investigations — verified only)
EXCLUDED (main subject is):
  – earlier phases / background not caused by the anchor: ____
  – parallel developments in the same wider context: ____
  – anticipated outcome not yet occurred (REL_PRE_EVENT): ____
Defining actor/action terms (REL-2 evidence only): ____
Borderline cases → UNSURE (examples written generically): ____
Temporal boundary rule: pubdate_best within the register window (QC protocol §3 DT-2); developments outside it excluded
Sources used to fill this card (verified, cited): ____
```

---

## 6. Single-screener reliability (recommendation)
See D-H. In summary:
- a random, event-stratified, blinded re-screen after a gap of at least about 7 days, with new IDs, interleaved, and
  prior decisions hidden;
- the first decision stands;
- report agreement, test–retest κ, specific agreement and the full table, labelled as **intra-rater stability**;
- the size is set after the workload reconciliation (workload report W-7).

---

## 7. Cross-decision dependencies
```
D-A scope ──► D-F scope cards ──► REL-1 definition ──┐
D-D pre-event ──► REL-3a + reason-code list ─────────┤
D-B REL-2 role ──► D-C paragraph rule ────────────────┼──► D-G FREEZE of REL table v1 ──► screening may begin
D-E round-up rule ──► REL-4 definition ───────────────┘          │
                                                                  ▼
          relevance YIELD (unknown until the first items) ──► screening target = annotation target ÷ yield
                                                                  ▲
workload report W-1…W-7 (scope, allocation, unit, m_min, k) ──────┘──► sampling plan (needs the FINAL frame)
D-H re-screen design ──► tool re-screen mode ──► stability report (part of Phase 1 close)
```
- **Scope (D-A) and pre-event (D-D)** change the relevance yield, and so the screening workload needed for any
  annotation target.
- **REL-2 (D-B) and paragraphs (D-C)** determine whether short and anecdotal-lede items survive, a length bias.
- **Round-ups (D-E)** determine whether live and digest formats survive, a format bias.
- **The scope cards (D-F)** carry D-A and D-D into practice. Without them a single screener will drift.

**Must be resolved before:**

| Milestone | Decisions |
|---|---|
| 1. Freezing the criteria | D-A, D-B, D-C, D-D (including the reason code), D-E, D-F (all cards), D-G |
| 2. Finalising sampling | the frozen frame (after fallback and QC) + workload W-1…W-6 + D-A (through yield) |
| 3. Starting screening | 1 + 2 + the blinded tool package rebuilt from the frozen frame + screening instructions updated to the blinded interface (criteria audit, incidental finding) |
| 4. Closing Phase 1 | 3 + screening complete or targets met + D-H stability report + dedup and syndication decisions + frame freeze manifests |

---

## 8. Selection-bias and construct-contamination risks
| Source | Bias type | Mitigation in the recommendations |
|---|---|---|
| Narrow scope (Option A) | excludes follow-up formats | Option C admits direct developments |
| Broad scope (Option B) | heterogeneous events; contamination by context | Option C's explicit-reference test |
| REL-2 as a gate | length and structure selection | REL-2 as aid only |
| Paragraph counts | length selection (length is linked to RS features) | no counts; short items judged by REL-1 |
| Pre-event rule | removes speculative-presentation pieces | a dedicated code, so the excluded share is reportable |
| REL-4 | excludes digests and live formats | rule-based; the excluded count is reportable by code |
| Scope-card wording | **construct contamination** if cards mention tone, credibility or sensationalism | cards restricted to who/what/where/when and causal links |
| Outlet identity | prestige bias | already mitigated: blinded interface (outlet and URL hidden) |
| Single screener | personal bias undetectable | stability reporting; spans and notes; no objectivity claim |

---

## 9. Final decision checklist for the researcher
- [ ] D-A scope: A / B / **C (recommended)**
- [ ] D-B REL-2 role: necessary / **aid (recommended)** / sufficient
- [ ] D-C no paragraph-count criterion; short items by REL-1 (recommended), or an alternative
- [ ] D-D pre-event: conditional exclusion (recommended); code `REL_PRE_EVENT` (new) or `REL_OFF_EVENT` + "PRE-EVENT:"
- [ ] D-E round-up rule: headline or lead **and** largest topic covering about half or more (recommended), or an alternative
- [ ] D-F scope cards: approve the template; fill and approve 10 cards
- [ ] D-G freeze REL table v1 (version, date, hash, ledger entry)
- [ ] D-H re-screen design; size to be set with workload W-7
- [ ] Workload W-1…W-6 (after the frame is final)

## 10. Decisions NOT approved by this document
All of D-A to D-H; the proposed REL table (§4); the code `REL_PRE_EVENT`; the scope-card template; the re-screen
design; any sample size, allocation or screening unit; any change to the codebook, QC protocol, schema, tool or
instructions.

## 11. Next recommended task
Researcher decisions on D-A to D-G, then a separately authorised task to:
1. record the decisions in the ledger and freeze REL table v1;
2. draft the 10 scope cards for approval (from the register and cited public sources);
3. update `SCREENING_INSTRUCTIONS.md` and the reason-code lists if `REL_PRE_EVENT` is approved;

all **after** the archive fallback finishes and the final frame is frozen.
