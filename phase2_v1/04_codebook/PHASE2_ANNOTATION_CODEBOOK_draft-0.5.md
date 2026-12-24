# Phase 2 Annotation Codebook — draft-0.5

**Version:** `draft-0.5` · **Date:** 2026-11-21 · **Status:** decision points DP-F1, DP-S1, DP-S2, DP-D1,
DP-E1, DP-U1, DP-C1 and DP-A1 decided by the research team on 2026-11-21 (decision ledger
`reports/Phase2/PHASE2_DECISION_LEDGER.csv`). **Not yet calibrated and not frozen.** Calibration may produce
change requests and a later version; reliability is computed only on a frozen version.

Supersedes `phase2_v1/02_finalization/run_C_01/CODEBOOK_v0.4_PROPOSED.md` (kept unchanged as history) and
the working protocol `draft-0.3` (`reports/Phase2/PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_STATUS_CORRECTED.md`,
kept unchanged). Changes are listed in `CODEBOOK_CHANGE_HISTORY.md`.

Examples marked **HYPOTHETICAL** are invented illustrations. Real anchor examples are added only from
designated training and calibration units (Part B §4).

---

# PART A — INSTRUCTIONS FOR ANNOTATORS

## 1. What you annotate

1. Each item is one **article**: a headline and a body. Several publication copies may stand behind it;
   you see one representative copy.
2. The **headline** is the title line shown as the headline. The **body** is everything below it,
   including any standfirst, subheading or summary line.
3. Annotate **only what the supplied headline and body show**. Do not use the publisher, URL, outside
   knowledge, search engines, other articles, or AI tools of any kind.
4. **Never judge whether the article is true.** You judge how it presents its content.
5. Ignore page furniture: subscription and paywall boxes, newsletter prompts, menus, "related stories",
   advertisements, cookie notices, author biographies.
6. Annotate each item independently. Do not discuss items with anyone until the round is closed
   (training sessions are the only exception; see the calibration protocol).

## 2. Voice, quotations and adoption

- The **outlet's voice** is the text written by the journalist or outlet: headline, body narration,
  standfirst and captions written by the outlet.
- **Quoted material** is the words of sources, marked by quotation marks or attribution ("said",
  "according to", "told").
- **Adopted quoted material.** Quoted wording counts as the outlet's own presentation when the outlet
  **foregrounds or adopts** it, that is, when it:
  1. appears in the **headline**; or
  2. appears in the **standfirst or first paragraph** of the body; or
  3. is **repeated** by the outlet, or its claim is restated in the outlet's own narration;

  **unless the outlet explicitly distances itself from it.**
- **Distancing** means explicit outlet wording that signals non-endorsement, for example "claimed",
  "alleged", "so-called", "without offering evidence", "unverified", or presenting the statement as
  disputed. **Quotation marks alone, an attribution verb alone ("said") or an attribution tag such as
  ": Report" are not distancing.**
- This one definition applies to **S** (§3) and **F** (§5). Quoted material that is not adopted does not
  count for S or F.

## 3. Construct S — Sensationalism (presentation intensity)

**Definition.** The degree to which the text uses **observable attention-intensifying presentation
devices**. It is judged from the text itself; the seriousness of the reported event is never counted as
sensationalism.

Observable devices:

| Device | Examples (HYPOTHETICAL) |
|---|---|
| Intensifiers and superlatives | "the most shocking", "utterly", "unprecedented" used for emphasis |
| Emotionally arousing or alarm vocabulary | "horror", "chaos", "terrifying", "nightmare" in the outlet's voice |
| Urgency markers | "BREAKING", "just in", countdown phrasing |
| Hyperbole and dramatised narration | "the city held its breath", cliff-hanger sentence structure |
| Typographic emphasis | ALL CAPS words, repeated exclamation marks |
| Direct address or curiosity gaps | "Here's what they don't want you to know", "you won't believe" |

**Rules**

- Plain description of severe facts (deaths, damage, arrests) is **not** a device. A plainly worded report
  of a deadly earthquake scores 0.
- Count what the text does, not what you think the event deserves.
- Quoted material counts only if adopted (§2).

S is recorded as **two separate scores**. They are not combined.

**S_head — headline only (0–2)**

| Score | Anchor |
|---|---|
| 0 None | No intensifying device in the headline |
| 1 Some | One mild device (e.g. a single intensifier or emotive word) |
| 2 Strong | A strong device (alarm vocabulary, urgency marker, curiosity gap, typographic emphasis) or several devices |

**S_body — body only (0–4)**

| Score | Anchor |
|---|---|
| 0 | No intensifying devices; neutral presentation |
| 1 | One or two isolated, mild devices |
| 2 | Devices recur, or one prominent device in the standfirst or first paragraph |
| 3 | Devices are frequent and shape the reading of much of the text |
| 4 | Devices dominate most of the body |

**Quotation flag.** For S_head and S_body, tick `quote_affected = YES` if adopted quoted material changed
your score; otherwise `NO`.

## 4. Construct D — Headline–body misalignment

(Stored field name in historical data: `structural_distortion`. D measures headline–body misalignment
only, not distortion in general.)

**Definition.** The degree to which the headline misrepresents, overstates, contradicts, or omits a
material qualification of **the supplied body**. Truth is not judged; only the relation between headline
and body.

**Procedure**

1. Write down the headline's central claim, in one sentence.
2. Find the passage(s) in the body that support or qualify it.
3. Compare quantifiers, numbers, certainty (hedges such as "may", "proposed", "alleged"), actors, and tense
   (proposed vs enacted).

**Scale (3 levels)**

| Score | Anchor |
|---|---|
| 0 Aligned | The central claim and its emphasis are supported by the body, including qualifications |
| 1 Overstated / qualification omitted | The gist is supported, but the headline exaggerates, drops a material hedge or condition, or rounds a number misleadingly |
| 2 Unsupported / contradicted | The body does not support the central claim, contradicts it, or tells a materially different story |

**Rules**

- **Question headlines** ("Is X the end of Y?"): score whether the body supports the implied answer. A
  question implying an answer the body does not give is 1 or 2.
- **Quoted headline claims** attributed to a source: score whether the body reports that the source said it.
- **Live blogs:** score the headline against the body *as captured*; note in `notes` if the headline seems
  stale.
- If the body is missing, truncated before the relevant passage, or unreadable: leave D blank with code
  `INSUFFICIENT_BODY`.

## 5. Construct F — Framing functions (secondary construct)

F is scored on the **body**, in the **outlet's voice** (adopted quoted material counts, §2). Based on
Entman's (1993) four framing functions plus one-sidedness.

| Item | Question | Score |
|---|---|---|
| F1 Problem definition | Does the outlet state what the issue *is* (defines the situation as a problem of a particular kind)? | 0 absent / 1 present |
| F2 Causal attribution | Does the outlet state what caused it, or who is responsible? | 0 / 1 |
| F3 Moral evaluation | Does the outlet judge actors or outcomes as good or bad? | 0 / 1 |
| F4 Remedy | Does the outlet recommend or endorse a solution? | 0 / 1 |
| F5 One-sidedness | 0 several perspectives given; 1 one perspective dominant; 2 only one perspective, alternatives absent or dismissed | 0–2 |

Reporting that a source holds a view is not the outlet performing the function unless the view is adopted
(§2).

## 6. Insufficient evidence

Leave a construct **blank** and record a code; never use 0 for "cannot tell".

| Code | Use when |
|---|---|
| `INSUFFICIENT_BODY` | Body missing, too short, or truncated before relevant content |
| `UNREADABLE` | Corrupted or garbled text |
| `NOT_AN_ARTICLE` | Index page, gallery with no text, navigation page |
| `MULTI_STORY` | Several unrelated stories and no single article can be identified |
| `OTHER` | Explain in `notes` |

## 7. Edge cases

| Case | Rule |
|---|---|
| Satire or parody | Annotate as presented; note `SATIRE`. Do not score D as misalignment because the content is satirical. |
| Opinion or editorial | Annotate normally; note `OPINION`. Evaluative language counts for S only through the listed devices; it may count for F3. |
| Speculation and hedging | Hedges are not sensational. Removing a body hedge in the headline is a D issue (level 1). |
| Attribution | Attributed claims are not the outlet's claims unless adopted (§2). |
| Numbers | A headline number that differs from the body number, or rounds it misleadingly, is D ≥ 1. |
| Live blogs and roundups | Annotate the captured snapshot only, if a single main story exists; otherwise `MULTI_STORY`. |
| Paywall or teaser | If only a teaser is visible, S_body, F and D may be `INSUFFICIENT_BODY`; S_head can still be scored. |
| Photo galleries and captions | Captions count as body text only if they form the article; otherwise `NOT_AN_ARTICLE`. |
| Translated text | Annotate the supplied English text; note `TRANSLATION` if obvious. |
| Very short text | Short is not automatically unscorable; judge each construct separately. |

## 8. Rationale and evidence spans

Each construct has its **own** evidence field. An evidence span is the **shortest exact text** (copied
from the headline or body) that supports the score.

| Score | Required |
|---|---|
| D ≥ 1 | Evidence span **and** one-sentence rationale |
| S_body ≥ 2 | Evidence span and rationale |
| S_head = 2 | Evidence span and rationale |
| F2, F3 or F4 = present | Evidence span and rationale |
| F1 = present; any F5 score | Short rationale only |
| Any other score | Rationale optional |

A missing required span is counted as an error in calibration review.

## 9. What you record

One row per item and construct (`templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv`): `canonical_unit_id`,
`representative_record_id`, `annotator_id`, `annotation_round`, `construct` (`S_head`, `S_body`, `D`, `F1`…
`F5`), `value` (blank if insufficient), `insufficient_evidence_code`, `rationale`, `evidence_span`,
`quote_affected` (S_head and S_body only: `YES`/`NO`), `codebook_version` (`draft-0.5`), `annotation_date`
(YYYY-MM-DD), `annotation_provenance`, `ai_tools_used` (`NONE`), `notes`.

---

# PART B — INSTRUCTIONS FOR RESEARCHERS (not shown to annotators)

## 1. Status of AI-assisted labels

The v0 AI-assisted S/F/D labels are historical. They are never shown to annotators and never used as a
reference, gold standard, anchor or training target. They are **never converted** into labels on the
draft-0.5 scales.

## 2. Unit of annotation (DP-U1)

- The annotation unit is the **canonical unit** (Run A, after researcher review). Each annotator scores
  each sampled unit once, through **one representative headline–body pair**.
- **Representative copy:** among the unit's records whose text passed the Run A text-quality review, the
  one with the **longest body after removal of boilerplate lines and paywall text** (Run A boilerplate
  definition); ties broken by the **lowest record_id**.
- **Clarification DP-U1a (2026-11-21):** completeness is measured on the **written article itself**. Appended
  material that belongs to a different content format or product (for example a broadcast or audio
  transcript, starting at a line such as "Transcript:" or "Audio transcript") does **not** count toward
  completeness. Source texts are never edited or shortened; the rule only affects which copy is chosen.
- **Headline variants:** outlet branding (text after " | " or a final " – " naming the outlet) is removed
  before headlines are compared. Distinct variants are recorded in unit metadata; they are not annotated
  in the primary dataset.
- **Headline-variation sub-study (committed):** S_head and D are annotated for every distinct headline
  variant of units that have more than one. Its data are kept **separate** from the primary dataset and
  from the primary reliability calculations, and are analysed on their own.
- Scores are never copied between units. Analysis may attach a unit's scores to its records, with that
  link documented.

## 3. Construct status

| Construct | Role | Scale |
|---|---|---|
| S_head | Primary | 0–2, ordinal |
| S_body | Primary | 0–4, ordinal |
| D | Primary | 0–2, ordinal (collapse rule §5.4) |
| F1–F4 | Secondary | 0/1, nominal per item |
| F5 | Secondary | 0–2, ordinal |

S_head and S_body are separate measures; no composite S is computed.

## 4. Anchor examples (DP-C1)

- Real anchor examples come **only** from designated training and calibration units
  (`anchor_example_eligible = True` in the finalised sampling frame), scored by the researcher against
  this codebook. HYPOTHETICAL examples are allowed if clearly labelled.
- **The 40 Stage 1 pilot units are excluded from the reliability and final-validation sets.** They may be
  used in training discussion but never as anchor answers.

## 5. Reliability rules (DP-A1)

Fixed on 2026-11-21, **after** the Stage 1 pilot results had been seen; the reference levels (0.800 and
0.667) are those documented in the research design before the pilot. The pilot is excluded from all
reliability and validation sets.

1. **Primary constructs (S_head, S_body, D) — rule A2.** A construct passes if Krippendorff's α (ordinal,
   random reliability sample, pre-adjudication scores) has a **point estimate ≥ 0.800 and a 95% bootstrap
   CI lower bound ≥ 0.667**. Thresholds are not lowered after results are seen.
2. **F drop rule.** In the final calibration round, each F item is retained only if its α point estimate
   ≥ 0.667 (F1–F4 nominal, F5 ordinal). An α that cannot be estimated counts as **failed**. F is dropped
   entirely if fewer than two of F2–F4 are retained. Retained items are judged in the main round by
   rule 1; an item that meets only the 0.667 floor is used descriptively only.
3. **Quotation fallback (DP-S2).** In the final calibration round, if S_head or S_body has α < 0.667
   **and** at least one third of its disagreements involve an item where at least one annotator ticked
   `quote_affected = YES`, the quotation rule falls back to **outlet voice only** for that round onward,
   recorded as a new codebook version.
4. **D collapse rule.** D is analysed as aligned (0) vs misaligned (1–2) if, in the final adjudicated main
   sample, fewer than **N** units have D = 2. N is set by a power simulation using calibration data,
   before the main round. If the simulation cannot be run, **N = 20 is used as a provisional value; it is
   not empirically justified** and is reported as such.
5. Blanks are missing values in α. Agreement on scorability (scored vs blank) is reported separately as
   nominal α.

## 6. Historical comparison of old D labels (descriptive only)

The draft-0.3 D scale (0–4) relates to the draft-0.5 anchors as follows. This is for **describing** the
historical AI-assisted labels only and is **never used to convert** them.

| Old 0–4 anchor | Closest draft-0.5 level |
|---|---|
| 0 supported; 1 "headline remains a fair summary" | 0 Aligned |
| 2 "noticeable overstatement… central gist remains supported" | 1 Overstated |
| 3 "major misrepresentation… could materially change understanding" | Ambiguous between 1 and 2; not mapped |
| 4 "contradicted or substantially unsupported" | 2 Unsupported / contradicted |

(The draft-0.4 mapping 0→0, 1–2→1, 3–4→2 was inconsistent with the old anchors and is withdrawn.)

## 7. Versioning, blindness and integrity

- Every change after this version creates a new version with a change-history entry. Reliability is
  computed only within one frozen version.
- Annotators are not told the Stage 2 hypotheses, veracity labels or AI-assisted labels.
- AI tools are forbidden during annotation; annotators sign a self-declaration per round.

## 8. Decision record

| ID | Decision (research team, 2026-11-21) |
|---|---|
| DP-F1 | F kept in revised form (F1–F4 functions + F5 one-sidedness, outlet voice), secondary, calibration-tested, pre-defined drop rule (§5.2) |
| DP-S1 | S split into S_head (0–2) and S_body (0–4); no composite |
| DP-S2 | Quoted language counts when foregrounded/adopted; distancing defined; calibration fallback to outlet voice only (§5.3) |
| DP-D1 | D on 3 levels with collapse rule (§5.4); old AI D labels historical, never converted; corrected descriptive mapping (§6) |
| DP-E1 | Evidence spans for D ≥ 1, S_body ≥ 2, S_head = 2, F2–F4 present; F1/F5 rationale only; missing span = calibration error; one field per construct |
| DP-U1 | One representative pair per canonical unit (§2); branding removed before variants; committed separate headline-variation sub-study |
| DP-C1 | Anchors only from designated training/calibration units, researcher-scored; 40 pilot units excluded from reliability and final validation |
| DP-A1 | Rule A2; F drop rule; quotation fallback; D collapse with simulated N (provisional N = 20) (§5) |
