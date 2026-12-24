# Phase 2 (V2) — Annotation Workflow, Codebook, Calibration, Reliability and Adjudication Audit (2026-11-24)

> **METHODOLOGICAL AUDIT / DESIGN — NOT VALIDATED, NOT IMPLEMENTED.**
> - No data, annotation, code, model, experiment or V1 file was touched.
> - The GDELT audit was not inspected or touched.
> - No reliability value below is new. Numbers come from existing V1 analyses, or are marked **[illustrative]**
>   (scaling arithmetic, not results).
> - Tags:
>   - **[E]** confirmed existing evidence;
>   - **[X]** existing design decision;
>   - **[Rec]** recommendation;
>   - **[P]** provisional;
>   - **[Pilot]** needs pilot data;
>   - **[H]** needs human-resource or ethics approval.

**Materials read for this audit:**
- codebook draft-0.5, Parts A and B (`phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md`; Part A identical
  to the issued copy `09_calibration_round1/A4/02_CODEBOOK_PART_A_draft-0.5.md`, apart from a trailing separator);
- `CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md`;
- `CODEBOOK_CHANGE_HISTORY.md`;
- `07_annotation_package_PREP/COORDINATOR/02_CALIBRATION_ROUND_PROCEDURE.md`;
- the Calibration Round 1 analysis and disagreement packet (`analysis_PROVISIONAL_20261124_A4_3dbb6e20/`,
  `reports/Phase2/CAL1_DISAGREEMENT_REVIEW_20261124_v2/`);
- the pilot reliability report;
- v1.0 / v1.1 plans;
- the QC protocol;
- the sampling design.

---

## 1. Executive summary
**Strong foundations:**
- S is defined by observable devices and kept separate from truth;
- S is split into S_head and S_body;
- D is a headline-vs-supplied-body relation;
- a quotation-adoption rule;
- per-construct evidence spans;
- blinding to AI labels;
- pre-adjudication reliability;
- a tested toolchain.

**The evidence shows the current wording is not yet reliable** [E: Calibration Round 1, provisional]:
- α: S_head 0.25, S_body 0.28, D 0.10, F1 0.84, F2 0.34, F3 0.11, F4 0.10, F5 0.30;
- 96 / 320 cells disagree;
- one annotator scored higher in 80 / 96 (strongly directional).

**The most serious weaknesses:**
1. Vague intensity quantifiers in the S anchors ("mild / strong", "isolated / recur / frequent / dominate").
2. D depends on an unrecorded "central claim" and an undefined "material" qualification, and its prevalence is
   near-degenerate (one annotator coded 39 / 40 units as D = 0).
3. A conflict over when D may be collapsed: codebook Part B §5.4 decides on the final main sample, after the data;
   v1.1 R4 prohibits collapse after the reliability round.
4. The RS items (Part C) don't exist yet. RS also shares the central-claim step with D, so errors are correlated.
5. The unit definition still refers to the V1 frame (Run A canonical units).
6. The RS "30 % double coding" conflicts with RS being a confirmatory family.

**Reliability thresholds:** defensible as conventions (Krippendorff's reference levels), if fixed before the V2 data
and supplemented with prevalence diagnostics.

**Recommendation:**
- codebook v0.6 with decision trees, a recorded central claim and mismatch checklists, and Part C;
- three annotators;
- the V2 calibration restarted on the new corpus pilot;
- full crossing on the reliability sample for **all** constructs, RS included;
- adjudication only after reliability is computed.

## 2. Existing protocol inventory
| Element | Status | Source |
|---|---|---|
| Constructs: S_head 0–2, S_body 0–4, D 0–2, F1–F4 0/1, F5 0–2; F secondary | [X] | Part B §3; DP-S1, DP-F1, DP-D1 |
| Quotation adoption rule (headline, lead, repetition; distancing defined); `quote_affected` flag | [X] | Part A §2; DP-S2 |
| Evidence spans: D ≥ 1, S_body ≥ 2, S_head = 2, F2–F4 present; rationale for F1/F5 | [X] | Part A §8; DP-E1 |
| Insufficient-evidence codes (blank, never 0) | [X] | Part A §6 |
| Edge cases: satire, opinion, live blogs, paywall teasers, translations, short texts | [X] | Part A §7 |
| Unit: one representative pair per Run A canonical unit; headline-variation sub-study separate | [X] | Part B §2; DP-U1 |
| Reliability rule A2; F drop rule; quotation fallback; D collapse rule (N simulated, provisional 20) | [X] | Part B §5; DP-A1 (fixed after the pilot results were seen, acknowledged) |
| Stages: training → calibration (≤ 3 rounds) → freeze → reliability (≥ 2 external, fully crossed) → adjudication | [X] | protocol §1, 4–9 |
| Blinding: Part B, hypotheses, veracity, AI labels, IDs, other annotators hidden; per-annotator random order | [X] | protocol §2 |
| Outlet names in the text not masked; branding suffix stripped; outlet-mention sensitivity | [X] | protocol §2 (A1, A2) |
| Self-declaration; intake; correction rules | [X] | protocol §10 |
| Calibration Round 1 evidence (V1 units) | [E] (provisional) | α values above; disagreement patterns: threshold 56, evidence interpretation 56, no examples 56, quotation 21 (rule-assigned categories) |
| Pilot A1/A2 (draft-0.4) | [E] (caveated) | α 1.00 / 0.88 / 0.92 |
| RS items | **none exist** | v1.1 R2 defines dimensions only |

## 3. Construct validity audit
| Construct | Measures | Does not measure | Observable? | Intent inference? | Veracity contamination? | Credibility contamination? | Overlap | Reliability prospects | Unit | Relevance to P1 |
|---|---|---|---|---|---|---|---|---|---|---|
| S_head | attention devices in the headline | truth, seriousness | mostly (device list) | low, but "curiosity gap" and "dramatised" need judgement | low, if instructions are followed; risk that annotators rate suspected-false items higher | prestige bias possible | D (sensational headline), F3 (evaluative words) | moderate after anchoring (round 1: 0.25) | headline (given the body) | **primary** (P2 style shortcut) |
| S_body | density and pervasiveness of devices in the body | truth | yes, but quantifiers are vague | low | as above | as above | F3, F5 | moderate (0.28 in round 1) | body | **primary** |
| D | headline misrepresents the supplied body | truth of the article | partly: needs the central claim and a "material" judgement | moderate (what the headline "claims") | **medium**: a "material" judgement may track plausibility | low | S_head; RS-R3 (hedges) | **low at current prevalence** (0.10) | pair | **primary** |
| F1–F4 | Entman functions in outlet voice | frame content | partly | **high** (what the outlet "endorses") | low | low | S (F3), RS-R2/R4 (F2) | F1 0.84; F2–F4 low | body | secondary (not in P1) |
| F5 | one-sidedness | balance quality | partly | medium | low | low | RS-R1 (sources) | 0.30 | body | secondary |
| ABS | **not annotated**: computational proxies trained on S/D/F labels | — | — | — | — | — | — | inherits S/D/F reliability | — | via proxies (E2) |
| RS-R1 attribution | attribution of central and supporting claims | credibility of sources | yes (spans) | low | low | **medium** (named official sources may be read as "better") | F5 | unknown | body + central claim | secondary family |
| RS-R2 evidential support | evidence presented for the central claim | adequacy or truth of the evidence | partly | medium | **medium** (plausible evidence vs "real") | medium | F2, R4 | unknown | body + central claim | secondary family |
| RS-R3 epistemic qualification | uncertainty signalled where the body indicates it | correctness of hedging | partly (needs "where needed") | medium | low | low | D level 1 (hedge dropped) | unknown; has an NA category | body | secondary family |
| RS-R4 explanatory structure | stated reasons or causal links | validity of reasoning | yes (reason spans) | low | low | low | F2 (causal attribution) | unknown | body | secondary family |

**Main validity problems [Rec]:**
1. **The "central claim" is a hidden shared step** for D, R1 and R2. Disagreement on it propagates to three
   constructs. → Record `central_claim_text` (verbatim headline clause plus body sentence ID), and measure
   central-claim agreement as a diagnostic.
2. **S vs F3 overlap.** Evaluative or partisan words (e.g. "Schumer Shutdown") appear in both. → A rule: such words
   count for S only if they belong to the device list (alarm, intensifier, curiosity gap). Partisan labels count for F3
   only.
3. **RS may measure length or genre sophistication.** Longer wire-service articles carry more attribution. → R1/R2 are
   judged relative to the central claim, not as counts. Report RS by length and genre.
4. **D prevalence.** Most units are aligned, so α is unstable. → A structured mismatch checklist, a pre-registered
   binary D > 0 as primary (v1.1 R4 permits), and enrichment for D-positive units, analysed separately.

## 4. Codebook weaknesses (no changes made; all revisions belong to v0.6 before V2 calibration and need a version increase)
| # | Existing rule | Problem | Edge case | Recommended wording (draft) |
|---|---|---|---|---|
| W1 | S_head "1 Some: one mild device … 2 Strong: a strong device … or several devices" | "mild / strong" undefined; the device table mixes types | "Who Was Umar Nabi? The Doctor-Turned-Suicide Bomber…" (round 1: 0 vs 2) | a **two-step tree**: (a) list the devices present (closed list, each tagged *strong-type*: alarm, urgency, curiosity gap, typographic emphasis; or *mild-type*: single intensifier or emotive word); (b) 0 = none; 1 = exactly one mild-type; 2 = any strong-type or ≥ 2 devices. Give 3 real anchors per level from calibration units |
| W2 | S_body anchors "isolated / recur / prominent / frequent / dominate" | vague quantifiers; position rule unclear | a long article with 2 intensifiers in the lead and none afterwards | count device instances in outlet voice: 0 → 0; 1–2 not in the lead → 1; ≥ 3, or any in the lead/standfirst → 2; devices in ≥ ⅓ of paragraphs → 3; ≥ ⅔ → 4 (the fractions are **[Pilot]** values) |
| W3 | D: "central claim" (written down by the annotator, not recorded) | not auditable; drives D and RS disagreement | live updates with several claims | add a `central_claim` field (quote the headline clause); the procedure is unchanged |
| W4 | D level 1 "material hedge or condition … rounds a number misleadingly" | "material" and "misleadingly" undefined | "Hurricane kills dozens" vs a body with "at least 23" | a **mismatch checklist**: number changed; quantifier inflated; hedge dropped (may→will); actor changed; status changed (proposed→enacted); question implying an answer; claim absent. D = 0 if none apply; 1 if ≥ 1 apply and the gist is supported; 2 if the claim is absent or contradicted |
| W5 | Quotation adoption: "repeated by the outlet, or its claim restated" | "restated" is judgemental | a quote in paragraph 8 paraphrased in paragraph 9 | restated = the same proposition in outlet narration within the same article; paraphrase must be reported as an evidence span |
| W6 | F2 "states what caused it, or who is responsible" | factual causation (weather caused flooding) vs attribution of responsibility | "faults caused the earthquake" | F2 = attribution of **responsibility or cause to an actor or policy**; natural-process causation does not count (or define both explicitly; decision needed) |
| W7 | F3 "judges actors or outcomes as good or bad" | overlaps S and partisan labels | sarcasm in an opinion piece | F3 needs an explicit evaluative predicate in outlet voice; labels alone (nicknames) count only with an evaluative predicate |
| W8 | F4 "recommend or endorse a solution" | endorsement vs reporting | "Experts say more mapping is needed" | adopted per §2 only; otherwise 0 |
| W9 | F5 0/1/2 | counting perspectives undefined | one official and one quoted resident | perspective = an actor with a distinct stance on the central issue; 0: ≥ 2 stances given space; 1: one dominant (≥ ⅔ of attributed text); 2: only one (thresholds [Pilot]) |
| W10 | Live blogs "single main story" | snapshot-dependent | rolling updates | QC decides eligibility; the codebook keeps the snapshot rule; add "annotate only the first 10 entries" [Pilot] |
| W11 | Opinion pieces annotated normally | evaluative style inflates S and F3 | — | keep, with the OPINION flag from QC; report by genre |
| W12 | Insufficient evidence vs 0 | annotators may use 0 for "unclear" | — | keep (good rule); add a mandatory code for "cannot determine central claim" (D) |
| W13 | Part B §2 unit = Run A canonical unit | V1 frame concept | — | v0.6: unit = the V2 syndication group's sampled input group (sampling design §1) |
| W14 | Part B §5.4 D collapse decided on the final adjudicated main sample | conflicts with v1.1 R4 (no post-freeze collapse) | — | **supersede in v0.6**: the collapse is decided from calibration prevalence before the freeze |
| W15 | Part C RS: missing | cannot be calibrated | — | draft Part C with decision trees, spans and NA rules (R3) before calibration |

## 5. Recommended annotation units
| Construct | Unit shown | Scored at | Why |
|---|---|---|---|
| S_head | headline + body visible | headline | context needed for device reading; score is headline-only (existing) |
| S_body | body | body | existing |
| D | headline + body pair | pair, with `central_claim` + mismatch checklist | a relation, by definition |
| F1–F5 | body | body | existing |
| RS R1–R4 | body (+ the central claim from the D step) | article-level ordinal with sentence spans | spans allow convergent checks against sentence-level external detectors; full sentence-level annotation is too costly |
| Headline variants | separate sub-study | S_head and D only | existing, committed |

**Double-counting.** The same span may support S and F3 only if both rules apply independently; record both. No
paragraph- or sentence-level primary scores.

## 6. Operational annotation workflow
1. **Recruitment [H]:** 3 annotators with English proficiency and journalism or communication training preferred; no
   affiliation with the sampled outlets. Conflict-of-interest declaration.
2. **Consent and contracts [H]:** confidentiality, data handling, payment, ethics approval if the institution requires
   it.
3. **Training:** codebook Part A + C; 60–90 min session; 10 joint practice units; 10 individual practice units with
   feedback (training units, excluded from all analyses).
4. **Calibration** (§8). **The codebook may change only here**, via numbered change requests and version increments.
5. **Freeze:** a version hash; no changes afterwards.
6. **Formal annotation:**
   - assignment by script;
   - per-annotator random order (seeded);
   - blinding (§7);
   - fully crossed on the reliability sample;
   - double annotation per the allocation (§10).
7. **Intake QC** per return (existing tools).
8. **Reliability computation** on pre-adjudication data (locked first).
9. **Adjudication** (§12), producing analysis labels in a separate table.
10. **Data lock:** manifests; corrections only as new versions (existing rule C03).
11. **Export:** long format (`p2common_draft05.LONG_COLUMNS`) plus the V2 `unit_id`; codebook version on every row.

## 7. Blinding safeguards
| Hidden | Feasible? | Note |
|---|---|---|
| Veracity labels, model predictions, entropy, correctness, condition, benchmark identity | **yes** | packets built from text only; E1 strata interleaved |
| Hypotheses | partly | annotators know they rate presentation; Stage 2 hypotheses not disclosed (existing) |
| Outlet identity | **partly** | names inside the text kept (existing decision); branding stripped; the outlet-mention sensitivity analysis keeps it auditable |
| AI labels | yes | AI pre-annotation forbidden; self-declaration |
| Previous labels | yes | no prior scores in packets; re-annotation uses new item IDs |

**Unavoidable risks and mitigations:**
- **Annotators may infer veracity** from style, or recognise famous benchmark stories (e.g. widely fact-checked
  claims). → Add a per-item `seen_before` flag. Run a sensitivity analysis excluding recognised items. Test whether S
  is associated with the true label within confident-correct predictions.
- **Political and prestige bias.** → Diverse annotators; annotator random effects in analyses; per-annotator severity
  reports.
- **Anchoring and confirmation.** → Neutral instructions; no hypothesis language; balanced example sets (anchors at
  every level).

## 8. Calibration protocol (V2)
- **Units:** fresh units from the V2 corpus pilot frame (D-C), randomly drawn, plus a **pre-specified edge-case
  quota**. The quota is selected by QC flags (opinion, live blog, short text, quote-heavy), never by agreement.
- **Exclusion:** calibration units are excluded from the reliability, test and analysis sets.
- **Rounds:** ≤ 3 under v0.6+.
  - Round size: 30 units for round 1 (more categories now, with RS) and 20 for later rounds [P].
  - The V1 Calibration Round 1 (A3/A4) is recorded as V1 history and informs v0.6; it is **not** counted as a V2
    round.
- **After each round:**
  1. α per construct and dimension, with CIs;
  2. per-category agreement;
  3. confusion matrices;
  4. central-claim agreement;
  5. a **written** disagreement review (asynchronous);
  6. numbered change requests;
  7. a new version.
- **Ending calibration:** stop early if all primary constructs reach α point ≥ 0.800 in a round [P], or after round 3
  in any case. Then apply the F drop rule, the quotation fallback and the pre-registered collapse decisions (v1.1 R4).
- **If agreement stays low after round 3:** constructs below 0.667 are excluded from confirmatory use (v1.1 R4) and
  reported as unreliable. The study continues with the reliable constructs, or as a measurement study.
- **Records:** all packets, returns, analyses and reviews preserved (existing practice).

## 9. Reliability framework
- **Metric:** Krippendorff's α, ordinal for S_head, S_body, D, F5 and ordinal RS dimensions; nominal for F1–F4, binary
  RS and the scorability or NA analysis. It handles missing data and any number of annotators [X; appropriate].
- **CIs:** bootstrap over units, 10,000 resamples (existing tool). Resampling is **stratified by event** to respect
  heterogeneity [Rec].
- **Reported per construct and dimension, never pooled.** Alongside α:
  - per-category agreement;
  - positive specific agreement for D > 0;
  - prevalence;
  - α per event where n allows (gate G6).
- **Prevalence:** α corrects for chance, and with extreme prevalence even good agreement can yield low α. This is a
  real property, not a bug: rare categories are poorly measured.
  - Report prevalence, and use enrichment (analysed separately) to estimate rare-category agreement.
  - Do **not** switch to prevalence-insensitive coefficients to pass a threshold. Gwet's AC1 may be reported as
    descriptive context only [Rec].
- **Thresholds:** α ≥ 0.800 and CI lower bound ≥ 0.667 (confirmatory); 0.667 (descriptive); below 0.667 excluded.
  - These follow Krippendorff's commonly cited reference levels (0.800 for drawing conclusions, 0.667 tentative)
    [X: DP-A1, v1.1 R4].
  - They are defensible as conventions applied equally to every construct entering a confirmatory family.
  - They must be **re-affirmed before any V2 data** (DP-A1 was fixed after V1 pilot results, as acknowledged in
    Part B §5).
- **Collapse:** only per the pre-registered list, before the freeze, with a theoretical rationale (v1.1 R4). Codebook
  §5.4's post-data D rule must be superseded (W14).
- **Unit-level reliability** (per item) is not a coefficient. Use the item-level disagreement logs.
- **Cluster dependence:** units are one per syndication group (the sampling design), so dependence comes mainly from
  events; hence the event-stratified bootstrap.

## 10. Double-annotation recommendation
| Sample | Constructs | Allocation | Reason |
|---|---|---|---|
| Reliability sample (D-C) | **all constructs, incl. RS** | **fully crossed, 3 annotators** | reliability must be estimated for every construct used confirmatorily; protocol §8 (fully crossed) |
| Calibration rounds | all | fully crossed | by definition |
| Proxy training / dev / test (D-C) | S, D, F, RS | single annotation + a **stratified** double-coded subset (by event and article type), sized for drift detection [Pilot] | training labels tolerate noise; drift must be monitored |
| Proxy **test** set (D-C) | S, D, RS | **double** + adjudication | validation labels must be the best measurement |
| E1 sample (D-B) | S_head, S_body, D | **double** + adjudication on disagreements (v1.1) | primary confirmatory measures |
| E1 sample (D-B) | RS dimensions | **double** if the RS family is confirmatory in E1; single + stratified double only if RS is pre-registered as exploratory | measurement error attenuates RS effects; confirmatory status requires it |

## 11. Audit of the 30 % RS double coding
- **Not defensible as written** for confirmatory RS use.
  1. Reliability is estimated on the fully crossed reliability sample, not on a production subset. So "30 %" can only
     serve drift monitoring.
  2. Precision depends on the **number of pairable units per dimension and category prevalence**, not on a
     percentage.
  3. **[illustrative]** Calibration Round 1's CIs at n = 40 were about 0.6 wide. If width scales roughly with 1/√n,
     about 150 units give roughly 0.3 width (±0.15). That is borderline for testing CI lower bound ≥ 0.667 when the
     point α is about 0.80. This is a scaling heuristic, not an estimate; the protocol §6 calculation and bootstrap
     simulation decide.
  4. A random 30 % may miss rare RS levels or events. If a production double-coded subset is used, it must be
     **stratified** by event and article type, plus targeted rare-level items analysed separately.
- **Recommendation:** full crossing for RS on the reliability sample. In E1, double for RS if confirmatory. The
  production double-coding share is set from the pilot drift and precision simulation [Pilot].

## 12. Adjudication framework
| Item | Rule |
|---|---|
| When | after all independent scores are locked **and** reliability is computed (existing protocol §9) |
| Who | a third trained annotator, or the researcher **only for units where the researcher is blind** to model outputs and veracity. For E1 benchmark items the researcher is not blind (pipeline access), so a third annotator adjudicates |
| Adjudicator sees | both annotators' scores, spans and rationales, plus the codebook; **never** veracity, predictions, entropy or strata |
| Annotators see each other's labels? | only in calibration reviews, never during formal rounds |
| Disagreement categories | codebook ambiguity / annotator error / text problem (existing), plus central-claim mismatch (new) |
| Outputs | adjudicated analysis labels in a **separate table**, with method and rationale per item; raw annotations unchanged |
| Reliability | **never** recomputed on adjudicated labels (existing) |
| Analysis | primary analyses use adjudicated labels; sensitivity uses annotator means and per-annotator labels |
| Anti-inflation | adjudicated agreement is not reported as reliability; adjudication rates per construct are reported |

## 13. Human and ethics dependencies
- **Not secured [H]:**
  - 3 annotators (availability, payment, contracts);
  - ethics review if the institution requires it;
  - 2 domain experts for the RS content review (v1.1 R2).
- **Workload:**
  - observed 5–7 min per unit for Part A [E: A3/A4 minutes, provisional; A4 timing self-reported];
  - Part C time unknown [Pilot].
  - The totals in v1.1 R6 (about 550–800 annotator-hours) are assumptions, pending pilot timing.
- **Fatigue:** sessions of ≤ 2 h, ≤ 25 units per session [P], with breaks; timing recorded per item.
- **Replacement:** a replacement annotator completes training and a calibration round before formal work.
- **Data access:** packets contain the article text only. Confidentiality agreement; no redistribution.

## 14. Annotation QC system
| Check | Automated? |
|---|---|
| structure, IDs, column order, value ranges, blank ↔ code consistency, required spans and rationales, exact-text spans | **automated** (existing intake tool) |
| duplicate assignment, missing units, codebook-version mismatch | automated (assignment manifest) |
| suspiciously fast items (minutes < τ_fast [Pilot]) | automated flag → human review |
| drift (annotator severity over time; agreement on repeated QC items) | automated statistics → human review |
| repeated articles (hidden re-presentation of ~5 % of units with new IDs) [P] | automated scoring of intra-annotator consistency (descriptive; **not** reliability) |
| missing context or text problems | annotator flag → human review |
| corrections | existing C03 rule (flagged cells only; new version) |
| export | validator + manifest hashes |

## 15. Phase 2 pilot (integrated with the Phase 1 two-event pilot)
- **Annotators:** 3.
- **Training:** 10 joint + 10 individual units from pilot event A.
- **Calibration round 1 (V2):** 30 units across both events, fully crossed, including the edge-case quota.
- **Formal pilot:** a further 40 units, fully crossed, all constructs incl. Part C.
- **Measures:**
  - α with CI per construct and dimension;
  - central-claim agreement;
  - disagreement taxonomy;
  - minutes per unit (Part A, Part C);
  - `seen_before` rates;
  - drift.
- **Codebook revision criteria:** any construct with α < 0.667, or a recurrent disagreement category, gets a change
  request.
- **Go / no-go for the full study:**
  - **go** if the pilot procedures work (intake clean, timing feasible) and no primary construct has α < 0.40 after
    revision [P];
  - otherwise run a second pilot calibration round;
  - if primary constructs remain below 0.667 after 3 rounds, apply the v1.1 contingencies.

  The pilot never yields confirmatory reliability.

## 16. Leakage audit
| Path | Prevention | Audit |
|---|---|---|
| Veracity or model outputs visible | packets built from text-only tables; packet builder refuses other columns | packet schema check |
| Sample selection using labels | E1 draws from frozen predictions by design (stratification on correctness is intended); annotators never see strata | draw manifests |
| Annotation order | per-annotator random order; strata interleaved | seed log |
| Outlet knowledge | branding stripped; outlet-mention sensitivity | — |
| Article familiarity | `seen_before` flag | sensitivity |
| AI pre-annotation | forbidden; self-declaration | intake declaration |
| Adjudication leakage | adjudicator blind to veracity and model | role log |
| Codebook encodes veracity | §1.4 "never judge truth"; D judged against the supplied body only | annotator S vs true label within CC (diagnostic) |
| Benchmark contamination | separate namespace; overlap check | architecture §H |
| Repeated articles across phases | unit IDs; calibration and training units excluded from later sets | validator |
| V1 annotation reuse | V1 labels never imported (crosswalk only) | validator |

## 17. Decision matrix
| Decision | Current status | Recommendation | Evidence needed | Freeze timing | Cat. |
|---|---|---|---|---|---|
| Krippendorff α, by metric type, per construct, bootstrap CI | existing | keep; event-stratified bootstrap | — | now | A |
| Rule A2 / 0.667 thresholds | existing (fixed after V1 pilot) | re-affirm in the V2 pre-registration before V2 data | — | before V2 calibration | A |
| Collapse rules | conflict (codebook §5.4 vs v1.1 R4) | the v1.1 R4 timing governs; supersede §5.4 in v0.6 | calibration prevalence | before freeze | A (rule) / C (choice) |
| Codebook v0.6 revisions W1–W15 | proposed | draft before V2 calibration | V1 round-1 review; V2 pilot | before V2 calibration | B |
| Part C (RS) | absent | draft + expert content review | expert ratings | before V2 calibration | B, D |
| 3 annotators, fully crossed reliability | planned | keep | — | before recruitment | D |
| Reliability sample n | protocol §6 | calculate after calibration | calibration α and prevalence | before the main round | C |
| Double-annotation allocation (§10) | partly planned | as §10 | pilot drift and precision | before production | B |
| RS confirmatory or exploratory in E1 | open | decide in the pre-registration | RS reliability | pre-registration | E |
| Adjudicator for E1 items | open | a third annotator | — | before E1 | A |
| `seen_before` flag; central-claim field; mismatch checklist | new | add in v0.6 | pilot | before V2 calibration | B |
| Pilot go/no-go thresholds | new | as §15 | — | before the pilot | B |
| Ethics, payment | not secured | obtain | institution | before recruitment | D |
| Coordination with Phase 4/5 targets (binary D, RS levels) | open | align with v1.1 R4 collapse list | — | pre-registration | E |

## 18. Adversarial review
- **Agreement on the wrong construct:** annotators could agree on "seriousness of the event" instead of devices. →
  Device-list decision trees, spans, and a check that S does not correlate with event severity categories.
- **Inflated reliability:**
  - by calibrating on easy units; → random selection plus an edge-case quota;
  - by computing α after adjudication; → forbidden;
  - by collapsing after seeing α; → forbidden.
- **Misleading α from prevalence:** a D α near 0 despite 80 % raw agreement is real low information. Conversely,
  enrichment can raise α artificially, so enrichment is analysed separately.
- **Truth inference from presentation:** possible. Diagnostics in §7 and §16.
- **Genre-driven disagreement** (opinion, live blogs): genre-stratified α; genre flags.
- **Confirmation bias from wording:** neutral wording; no hypothesis terms.
- **Adjudication hiding poor reliability:** reliability is reported first; adjudication rates are reported.
- **30 % giving false precision:** addressed in §11.
- **Fatigue:** session limits, timing flags, drift checks.
- **RS measuring sophistication:** dimensions are relative to the central claim, with length and genre controls.
- **Encoding outlet, topic or politics:** annotator severity and outlet random effects; per-event α; politically
  diverse annotators.
- **Features useless for P1:** F and RS are secondary by design. P1 rests on S and D, and the study does not depend on
  F or RS succeeding.

## 19. Recommended final Phase 2 protocol (summary)
1. Codebook **v0.6**:
   - Part A revised (W1–W14);
   - Part C RS (W15) with expert content review;
   - the collapse timing aligned with v1.1 R4.
2. **3 trained annotators**: consent, payment, ethics as required.
3. Training → V2 calibration (≤ 3 rounds on D-C pilot units, edge-case quota, written reviews) → freeze → reliability
   sample (fully crossed, all constructs incl. RS; n by the §6 calculation) → production annotation (allocation §10) →
   adjudication → analysis labels.
4. Krippendorff α per construct and dimension, with event-stratified bootstrap CIs, prevalence and per-category
   agreement. Rule A2 for confirmatory use.
5. Blinding: no veracity, model, entropy or strata information; `seen_before` flag; AI tools forbidden.
6. QC: automated intake plus drift, speed and repeated-item checks; immutable raw annotations; versioned corrections.

## 20. Freeze checklist
- [ ] codebook v0.6 (Parts A + C) hashed after calibration; change requests closed
- [ ] collapse decisions (pre-registered list) recorded before the freeze
- [ ] reliability thresholds re-affirmed in the V2 pre-registration
- [ ] reliability sample drawn (seed, π) and fully crossed assignment fixed
- [ ] double-annotation allocation fixed (§10)
- [ ] RS confirmatory status for E1 decided
- [ ] adjudication roles fixed; blinding schema for packets fixed
- [ ] annotator roster, consent and self-declarations on file
- [ ] QC thresholds (τ_fast, drift) fixed from the pilot

## Contradictions with existing V2 documents (originals unchanged)
1. **D collapse timing.** Codebook Part B §5.4 decides on the final main sample; v1.1 R4 allows collapse only before
   the freeze. → Supersede §5.4 in v0.6.
2. **Calibration continuity.** v1.0 P2.4 plans "calibration rounds 2–3" following the V1 round. But V2 annotates a new
   corpus (D-C), so V2 calibration should restart on D-C units under v0.6. V1 round 1 counts as history.
3. **Unit definition.** Part B §2 (Run A canonical units) vs the V2 syndication-group units (sampling design). →
   Update in v0.6.
4. **RS 30 % double coding** (sampling design) vs the RS confirmatory family (v1.1 R2/R4). → Full crossing on the
   reliability sample; double in E1 if confirmatory.
5. **Researcher as adjudicator** (protocol §9: "where blind to the item"). The researcher is not blind on E1 benchmark
   items, so a third annotator is needed there.
