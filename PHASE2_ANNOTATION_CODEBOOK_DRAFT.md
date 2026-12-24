# Phase 2 Human Annotation Codebook — Draft

**Status: DRAFT / REQUIRES RESEARCHER REVIEW**

**Version:** `draft-0.2`

**Scope:** Article-level annotation preparation for the existing pilot dataset.

This document is a proposed pilot codebook, not a validated instrument.
The researcher is the final decision-maker. The definitions, anchors, and
examples below require researcher review before annotation begins. Professor
approval is not required for this workflow.

## General annotation rules

- Annotate the supplied article record. Do not use extraction-review
  decisions, quality flags, or event-relevance labels as research labels.
- Read the headline and available article body together when the construct
  requires both. Do not infer missing content from a URL, topic, publisher,
  or another record.
- Do not score an article as sensational merely because it reports a serious,
  tragic, or dramatic event. Judge the presentation against the evidence
  available in the supplied text.
- Keep source quality flags and extraction-review fields visible. They prompt
  review; they do not automatically exclude an article.
- If the supplied text is insufficient for a defensible construct judgment,
  leave that construct blank and explain the limitation in `notes`. Do not
  use a numeric score to represent missing information.
- If an extraction is known or suspected to be incomplete, do not treat
  missing portions as evidence that a claim is absent. Record the limitation
  in `notes`; leave affected judgments blank when the available material is
  insufficient.
- For `structural_distortion` (the historical dataset field for
  **Headline–Body Misalignment**), leave the score blank if either the
  headline or enough article body to assess it is unavailable.
- During calibration, annotators work independently and do not discuss
  individual labels until independent entries are complete. Then review
  disagreements, document decisions, revise rules if needed, and record the
  codebook version used.
- The existing 27-article calibration sample is an initial calibration
  pilot. Its size or preparation does not demonstrate that the instrument is
  reliable, and no calibration annotation is claimed to have occurred.
- The existing annotation batch contains placeholder annotator IDs and
  `codebook_version` `draft-0.1`. It has not been updated to this `draft-0.2`
  codebook. Do not treat its metadata as identifying this revision.

## Proposed pilot constructs and scales

The following definitions and scales are **DRAFT / REQUIRES RESEARCHER
REVIEW**. They are proposed pilot anchors, not validated measurements.
The examples are hypothetical illustrations only; they are not actual
research findings or labels for corpus records.

### Sensationalism

**Proposed operational definition:** the degree to which an article uses
exaggerated, emotionally provocative, or attention-intensifying language to
make the event appear more extraordinary or consequential than the available
evidence supports.

A serious event or a genuinely consequential development is not sensational
merely because it is serious or consequential. Consider whether the language
and emphasis go beyond what the supplied evidence supports.

**Proposed pilot scale (0–4):**

- `0` — No meaningful exaggeration or attention-intensifying presentation
  beyond the evidence. The language may describe serious facts plainly.
- `1` — Mild or isolated intensification; any overstatement is limited and
  does not substantially amplify the event.
- `2` — Noticeable exaggeration or emotional intensification in a prominent
  passage, while the overall account remains substantially evidence-aligned.
- `3` — Strong or repeated intensification that materially makes the event
  appear more extraordinary or consequential than the available evidence
  supports.
- `4` — Pervasive or extreme exaggeration, emotional provocation, or
  attention-seeking emphasis that substantially outstrips the available
  evidence.

**Hypothetical illustrations:**

- A plainly worded report of a severe storm, supported by the described
  damage, could receive `0`; severity alone is not sensationalism.
- A hypothetical headline calling a routine delay “a travel catastrophe”
  without evidence of extraordinary impact could support a higher score,
  depending on the article body and the approved final anchors.

**Still for researcher review:** examples of qualifying language, the
threshold for “materially” amplifying an event, and how to weigh a
sensational headline against a restrained body.

### Framing Intensity

**Proposed operational definition:** the degree to which an article
consistently emphasizes a particular interpretation, causal explanation,
responsibility assignment, or evaluative perspective.

Frame intensity is not sensationalism: a frame can be emphasized in neutral,
measured language. It is also distinct from frame direction or valence. This
scale measures how strongly and consistently a perspective organizes the
article, not whether the perspective is positive, negative, partisan, or
otherwise. Do not add political, ideological, or other frame-category labels
under this codebook.

**Proposed pilot scale (0–4):**

- `0` — No discernible interpretive perspective organizes the article; it
  mainly presents information without sustained emphasis on one explanation
  or evaluation.
- `1` — A perspective is suggested briefly or weakly, with little recurrence.
- `2` — A perspective is discernible and receives recurring but not dominant
  emphasis.
- `3` — A perspective consistently shapes several substantial parts of the
  article or its headline and body.
- `4` — A perspective strongly and consistently organizes the headline and
  most of the available article.

**Hypothetical illustration:** a neutral, factual article that consistently
explains a transit disruption through infrastructure constraints could show
strong framing intensity without sensational language. The frame's
direction/valence is not scored by this field.

**Still for researcher review:** how to treat multiple competing perspectives
and how much recurrence is needed to distinguish adjacent scale points.

### Headline–Body Misalignment

**Dataset field:** `structural_distortion` (preserve this historical field
name in existing data).

**Proposed operational definition:** the degree to which the headline
misrepresents, exaggerates, contradicts, or materially omits qualifications
from the available article body.

This variable is specifically about headline–body alignment. It does not
claim to capture every possible kind of structural distortion.

**Proposed pilot scale (0–4):**

- `0` — The headline's central claim and emphasis are supported by the
  available body, including material qualifications.
- `1` — Minor difference in emphasis or a minor omitted qualification; the
  headline remains a fair summary of the available body.
- `2` — Noticeable overstatement or omission of a material qualification,
  although the headline's central gist remains supported.
- `3` — Major misrepresentation or omission that could materially change a
  reader's understanding of the article's central claim.
- `4` — The headline's central claim is contradicted or substantially
  unsupported by the available body, or the headline creates a materially
  different account.

**Hypothetical illustration:** if a hypothetical headline says a policy “has
ended” while the available body says it was only proposed, that contradiction
could support a high misalignment score. If the body extraction does not
include the relevant qualification, the annotator must not infer the mismatch;
leave the score blank and explain the limitation.

**Still for researcher review:** what evidence is sufficient for
“contradicted,” how to handle headlines whose claims depend on missing body
context, and the threshold between scores `2` and `3`.

## Reason Score — planned, unresolved

`reason_score` remains a planned variable requiring a separate research
definition before it can be annotated or analyzed. No definition, proxy,
scoring scale, or inference rule is supplied here. Leave `reason_score` blank
throughout the current annotation and initial calibration round.

## Confidence and notes

- Do not collect a numerical `confidence` rating during the initial
  calibration round. Preserve the existing `confidence` column in the data
  schema and leave it blank for this round.
- Use the existing `notes` field for uncertainty, ambiguity, insufficient
  evidence, suspected incomplete extraction, or the reason a construct field
  was left blank.
- Do not put an unapproved research score in `notes`.

## Missing information, quality flags, and duplicate records

- A blank construct value means the supplied material was insufficient for a
  defensible judgment; explain why in `notes`. Never invent a score.
- When an article extraction is incomplete or the relevant passage may be
  missing, score only constructs that the available material supports.
  For Headline–Body Misalignment, unavailable headline or body evidence means
  leave the field blank.
- Duplicate-text, duplicate-URL, short-text, suspicious-title, and other
  quality flags prompt review. Do not automatically delete or exclude a
  flagged article. Record any review or eligibility decision and its reason.
- Distinguish possible research units: an article record/URL, a unique text,
  or an event. The current files preserve article records and URLs; this
  codebook does not change that unit. If the study later uses unique texts or
  events instead, document the decision, the mapping, and the consequences
  for sampling, annotation, and analysis before changing the unit.

## Calibration procedure

1. Use the existing 27-article file as the proposed initial pilot sample,
   subject to researcher confirmation of the records and assignment.
2. Confirm actual annotator identities and the codebook version before
   distributing annotation work. Existing `annotator_1`–`annotator_3` values
   are placeholders, not verified identities.
3. Have annotators label independently; do not discuss individual cases
   beforehand.
4. After independent work is complete, compare disagreements and record the
   discussion and decisions.
5. Revise ambiguous rules as needed and record the version used for each
   round. Do not treat this calibration pilot as evidence of reliability by
   itself.

**Calibration status:** preparation materials exist; independent annotation,
disagreement review, codebook revision based on observed disagreements, and
reliability assessment have not been completed in the files reviewed.

## Revision record

| Version | Status | Changes |
|---|---|---|
| `draft-0.1` | Prior draft | Initial proposed scales; Reason Score unresolved. |
| `draft-0.2` | DRAFT / REQUIRES RESEARCHER REVIEW | Clarified three pilot constructs and anchors; added hypothetical examples, missing-data and duplicate/quality guidance, calibration procedure; Reason Score remains unresolved and numerical confidence is deferred for the initial calibration round. |
