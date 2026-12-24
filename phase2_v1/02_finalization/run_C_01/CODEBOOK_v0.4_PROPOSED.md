# Phase 2 Annotation Codebook — draft-0.4 (PROPOSED)

**Status: PROPOSED — NOT APPROVED — NOT VALIDATED — NOT YET USED.**
This draft revises `draft-0.3` (`reports/Phase2/PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_STATUS_CORRECTED.md`),
which stays unchanged as the historical working protocol. Nothing in this draft takes effect until the
researcher (and, where required, the supervisor) approves each **decision point (DP)** in §10.

Examples marked **HYPOTHETICAL** are invented illustrations. Real anchor examples will be added only from
items designated as training or calibration items (Run A sampling frame, `anchor_example_eligible = True`),
never from reliability or validation items.

---

## 0. What changes from draft-0.3, and why

| Change | Reason (evidence) |
|---|---|
| S is defined by observable presentation devices in the text, not by comparison with "what the evidence supports" | 0.3 S is truth-dependent (Run B register A16) and would build a veracity judgement into a style measure used in a veracity study |
| Optional split of S into S_head and S_body (DP-S1) | Headline weighting is unresolved in 0.3 §6; identical bodies with different headlines carry different labels (Run B §5) |
| Rule for quoted language (DP-S2) | Absent from 0.3 |
| D may use 3 levels (DP-D1) | 0.3's 2/3 boundary is unresolved; levels 3–4 are almost unused (4 of 732 included labels) |
| F is secondary; revise as explicit framing functions or drop (DP-F1) | F anchors rely on an unresolved recurrence threshold (0.3 §7); F shows the most duplicate conflicts (6 of 8 clusters, Run B) |
| Unit = canonical unit, annotated once per annotator via a representative headline–body pair | Run A recommendation; prevents identical texts receiving different scores |
| AI tools forbidden during annotation; AI-assisted labels never used as a reference | Run B A01–A04: all v0 labels are AI-assisted and unvalidated |
| Record-level provenance fields (annotator, date, version, rationale, evidence span) | 0.3 §12 required them; the v0 dataset lacks them (Run B A06) |
| Edge-case rules added (satire, opinion, speculation, attribution, question headlines, galleries, multi-story pages, translations) | Absent from 0.3 (Run B codebook audit §4) |
| Annotation instructions separated from analysis instructions (Part A / Part B) | Requested; reduces leakage of study hypotheses to annotators |

---

# PART A — INSTRUCTIONS FOR ANNOTATORS

## 1. What you annotate

1. Each item is one **article**: a headline and a body. Several publication copies may stand behind it;
   you see one representative copy.
2. Annotate **only what the supplied headline and body show**. Do not use the publisher, URL, outside
   knowledge, search engines, other articles, or AI tools.
3. **Never judge whether the article is true.** You judge how it presents its content.
4. Ignore page furniture: subscription and paywall boxes, newsletter prompts, menus, "related stories",
   advertisements, cookie notices.
5. Annotate each item independently. Do not discuss items with other annotators until the round is closed.

## 2. Voice and quotations

- The **outlet's voice** is the text written by the journalist or outlet: headline, standfirst and
  narration.
- **Quoted material** is the words of sources, marked by quotation marks or attribution ("said",
  "according to").
- **DP-S2 (proposed rule):** for S, count quoted language **only when the outlet foregrounds it**: it is
  placed in the headline or first paragraph, or repeated, without distancing. Otherwise score the outlet's
  voice.

## 3. Construct S — Sensationalism (presentation intensity)

**Definition (proposed).** The degree to which the text uses **observable attention-intensifying
presentation devices**. It is judged from the text itself, and the seriousness of the reported event is
never counted as sensationalism.

Observable devices:

| Device | Examples (HYPOTHETICAL) |
|---|---|
| Intensifiers and superlatives | "the most shocking", "utterly", "unprecedented" used for emphasis |
| Emotionally arousing or alarm vocabulary | "horror", "chaos", "terrifying", "nightmare" in the outlet's voice |
| Urgency markers | "BREAKING", "just in", "you won't believe", countdown phrasing |
| Hyperbole and dramatized narration | "the city held its breath", cliff-hanger sentence structure |
| Typographic emphasis | ALL CAPS words, repeated exclamation marks |
| Direct address or curiosity gaps | "Here's what they don't want you to know" |

**Rules**

- Plain description of severe facts (deaths, damage, arrests) is **not** a device. A plainly worded
  report of a deadly earthquake is S = 0.
- Count what the text does, not what you think the event deserves.
- A device inside a quotation follows DP-S2.

**Scale (0–4, proposed anchors)**

| Score | Anchor |
|---|---|
| 0 | No intensifying devices; neutral presentation |
| 1 | One or two isolated, mild devices |
| 2 | Devices recur, or one prominent device (in the headline or first paragraph) |
| 3 | Devices are frequent and shape the reading of much of the text |
| 4 | Devices dominate the headline and most of the body |

**DP-S1 (proposed):** record **S_head** (headline only, 0–2: none / some / strong) and **S_body** (body
only, 0–4) separately. If the split is rejected, use a single S for headline and body together, giving
the headline no extra weight.

## 4. Construct D — Headline–body misalignment

**Definition.** The degree to which the headline misrepresents, overstates, contradicts, or omits a
material qualification of **the supplied body**. Truth is not judged; only the relation between headline
and body.

**Procedure**

1. Write down the headline's central claim, in one sentence.
2. Find the passage(s) in the body that support or qualify it.
3. Compare quantifiers, numbers, certainty (hedges such as "may", "proposed", "alleged"), actors, and
   tense (proposed vs enacted).

**DP-D1 (proposed 3-level scale; the alternative is to keep 0–4):**

| Score | Anchor |
|---|---|
| 0 Aligned | The central claim and its emphasis are supported by the body, including qualifications |
| 1 Overstated / qualification omitted | The gist is supported, but the headline exaggerates, drops a material hedge or condition, or rounds a number misleadingly |
| 2 Unsupported / contradicted | The body does not support the central claim, contradicts it, or tells a materially different story |

**Rules**

- **Question headlines** ("Is X the end of Y?"): score whether the body supports the implied answer. A
  question implying an answer the body does not give is 1 or 2.
- **Quoted headline claims** attributed to a source: score whether the body reports that the source said it.
- **Live blogs:** score the headline against the body *as captured*; note in `notes` if the headline
  seems stale.
- If the body is missing, truncated before the relevant passage, or unreadable: leave D blank with code
  `INSUFFICIENT_BODY`.

## 5. Construct F — Framing (secondary; DP-F1)

**Option A (revise).** Score which framing functions the **outlet's voice** explicitly performs:

| Item | 0 / 1 |
|---|---|
| F1 Problem definition: states what the issue *is* | absent / present |
| F2 Causal attribution: states what caused it, or who is responsible | absent / present |
| F3 Moral evaluation: judges actors or outcomes as good or bad | absent / present |
| F4 Remedy: recommends or endorses a solution | absent / present |
| F5 One-sidedness, 0–2: 0 several perspectives given; 1 one perspective dominant; 2 only one perspective, alternatives absent or dismissed | 0–2 |

Functions performed **only inside quotations** do not count unless the outlet adopts them.

**Option B (drop).** F is not annotated. The study proceeds with S and D only.

## 6. Insufficient evidence

Leave a construct **blank** and record a code; never use 0 for "cannot tell".

| Code | Use when |
|---|---|
| `INSUFFICIENT_BODY` | Body missing, too short, truncated before relevant content |
| `UNREADABLE` | Corrupted or garbled text |
| `NOT_AN_ARTICLE` | Index page, gallery with no text, navigation page |
| `MULTI_STORY` | The page contains several unrelated stories and no single article can be identified |
| `OTHER` | Explain in `notes` |

## 7. Edge cases

| Case | Rule |
|---|---|
| Satire or parody | Annotate as presented; add note `SATIRE`. Do not score D as misalignment because the content is satirical. |
| Opinion or editorial | Annotate normally; note `OPINION`. Evaluative language counts for S only through the listed devices. |
| Speculation and hedging | Hedges are not sensational. Removing a body hedge in the headline is a D issue (level 1). |
| Attribution | Attributed claims are not the outlet's claims (see §2). |
| Numbers | A headline number that differs from the body number, or rounds it misleadingly, is D ≥ 1. |
| Live blogs and roundups | Annotate the captured snapshot only, if a single main story exists; otherwise `MULTI_STORY`. |
| Paywall or teaser | If only a teaser is visible, S_body and D may be `INSUFFICIENT_BODY`; S_head can still be scored. |
| Photo galleries and captions | Captions count as body text only if they form the article; otherwise `NOT_AN_ARTICLE`. |
| Translated text | Annotate the supplied English text; note `TRANSLATION` if obvious. |
| Very short text | Short is not automatically unscorable; judge each construct separately. |

## 8. Rationale and evidence span

- For every S_body ≥ 2, S_head ≥ 1, D ≥ 1, or F function present: write a one-sentence rationale and paste
  the **shortest text span** that supports the score into `evidence_span`.
- For other scores, the rationale is optional.

## 9. What you record (per item and construct)

See `templates/ANNOTATION_DATA_TEMPLATE.csv`: `canonical_unit_id`, `representative_record_id`,
`annotator_id`, `annotation_round`, `construct`, `value` (blank if insufficient), `insufficient_evidence_code`,
`rationale`, `evidence_span`, `codebook_version` (`draft-0.4`), `annotation_date` (YYYY-MM-DD),
`annotation_provenance` (`INDEPENDENT_HUMAN_BLIND` only for genuinely blind independent work),
`ai_tools_used` (`NONE`), `notes`.

---

# PART B — INSTRUCTIONS FOR RESEARCHERS (not shown to annotators)

1. **AI-assisted v0 labels are historical.** They are never shown to annotators and never used as a
   reference, gold standard, anchor or training target.
2. **One annotation per canonical unit per annotator.** Scores are never copied between units or between
   records of a unit for annotation; analysis may attach a unit's score to its records, with that link
   documented.
3. **Blank handling in reliability.** Blanks are treated as missing values in α. Agreement on
   *scorability* (scored vs blank) is reported separately as nominal α.
4. **Historical comparison only.** If D uses 3 levels, v0 labels can be mapped 0→0, 1–2→1, 3–4→2 for
   descriptive comparison. The mapping is never used to create new labels.
5. **Versioning.** Every change after the codebook is frozen creates a new version (`draft-0.5`, …) with
   a change log entry. Reliability is computed only within one frozen version.
6. **Hypothesis blindness.** Annotators are not told the Stage 2 hypotheses or veracity labels.
7. **Approval.** This draft becomes the working codebook only after DP decisions are recorded with name and
   date in §10.

---

## 10. Decision points (to be decided before the codebook is frozen)

| ID | Decision | Proposed default | Decided by / date |
|---|---|---|---|
| DP-S1 | Split S into S_head (0–2) and S_body (0–4)? | Split | |
| DP-S2 | Count quoted language only when foregrounded? | Yes | |
| DP-D1 | D on 3 levels or keep 0–4? | 3 levels | |
| DP-F1 | F: Option A (functions + one-sidedness) or Option B (drop)? | Researcher choice; no default | |
| DP-U1 | Annotation unit = canonical unit via representative pair? | Yes | |
| DP-E1 | Evidence span required at the thresholds in §8? | Yes | |
| DP-C1 | Anchor examples come only from designated training/calibration items? | Yes (mandatory) | |
| DP-A1 | α thresholds for each construct (see `RELIABILITY_STUDY_DESIGN.md`) | Supervisor decision | |
