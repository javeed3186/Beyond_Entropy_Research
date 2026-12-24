> **SUPERSEDED (2026-11-25).** The researcher approved decisions D-A to D-G (Command 9). The rules for screening are
> now in the SP-v1 bundle: `protocol/SP-v1/01_RELEVANCE_CRITERIA.md` (criteria) and `protocol/SP-v1/04_SCREENING_GUIDE.md`
> (screener guide). SP-v1 is a DRAFT until frozen. The text below is kept unchanged as history. In particular, the
> REL-2 paragraph-count test no longer applies, and `REL_PRE_EVENT` and `NOT_AN_ARTICLE` are now screening codes.

# Relevance decision guide — existing V2 QC wording

## Status and scope

This is a verbatim concise rendering of §1 of `reports/research_planning/phase1_quality_control/PHASE1_V2_ARTICLE_QC_PROTOCOL_20261124.md`. That source is explicitly marked **not validated, not implemented, not approved for execution**. It is not an approved protocol. Do not silently treat it as one.

The event definitions are taken from the unchanged root `event_list.csv`. Context fields in the interface display the event name, category, anchor date, keywords, notes, and the collection window rule. The event list has 10 definitions; E004's note says it is proposed and pending relevance and coverage validation.

## Relevance rules as written in the QC design

- **REL-1 [A]:** The article's main subject is the event as defined in the event register (who, what, where, when); a passing mention is not enough.
- **REL-2 [B]:** The event (or its defining actor and action) appears in the headline or the first 3 paragraphs, and at least one further body paragraph concerns it. Paragraph counts are provisional.
- **REL-3 [A]:** Follow-up and consequence pieces count if the event is their main subject.
- **REL-4 [A]:** Round-ups and “what you need to know” pieces count only if a single main story dominates; otherwise `MULTI_STORY`.
- **REL-5 [A]:** Keyword match alone (discovery) is never sufficient.

The protocol also says an automated pre-screen flags candidates but never excludes. This workflow does not import the AI-generated title-only query relevance samples or other model/downstream fields.

## Applying the three decision options

- **RELEVANT:** the reviewer finds the event is the article's main subject using the event definition and guide. Do not rely on the discovery query alone.
- **NOT_RELEVANT:** use only the existing relevance exclusion codes: `REL_OFF_EVENT`, `REL_PASSING_MENTION`, or `REL_MULTI_STORY`, as applicable.
- **UNCERTAIN:** preserve the unresolved decision until the reviewer personally re-reviews and changes it. The QC design does not define a reason code for uncertainty; leave the code blank and explain in notes when useful.

The source protocol does not define a reason code for `RELEVANT`, either. Do not invent one. Any article with unavailable text is not eligible for a confident relevance decision in this interface; keep it `UNCERTAIN` until the text can be reviewed.

## Borderline cases to flag, not reinterpret

1. **REL-2 paragraph counts:** category [B], provisional. Do not silently turn the “first 3” or “further paragraph” language into a different threshold.
2. **`MULTI_STORY`:** the source points to codebook §7, but where the captured article does not make a single dominant story clear, retain `UNCERTAIN` and describe the ambiguity rather than inventing a dominance test.
3. **Event identity and boundaries:** use the unchanged event register as supplied. If who/what/where/when is unclear, record `UNCERTAIN` and note what needs resolution.
4. **Missing, teaser-only, or partial text:** do not infer article relevance from a keyword or headline. Keep `UNCERTAIN` pending full-text review/recovery; text usability is a separate QC issue.
5. **Multiple event linkage:** preserve the article's event-specific screening rows. If the main event cannot be determined from the given wording, mark `UNCERTAIN`; do not choose a primary event using a new rule.
6. **Protocol approval:** a final decision to adopt REL-2's [B] operational test, resolve borderline interpretation, or approve the QC protocol must be made by the researcher before results are represented as protocol-final.
