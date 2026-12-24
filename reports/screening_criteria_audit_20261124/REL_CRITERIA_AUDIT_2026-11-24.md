# Audit of Phase 1 relevance criteria REL-1 to REL-5 (read-only, 2026-11-24)

**Status of this document.** This is an audit only. It does not approve, change or apply any criterion, and no
screening decision was made.
- The official texts are unchanged:
  - `reports/research_planning/phase1_quality_control/PHASE1_V2_ARTICLE_QC_PROTOCOL_20261124.md`;
  - `phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md`;
  - `scripts/v2_screening/RELEVANCE_DECISION_GUIDE.md`;
  - `event_list.csv`.
- Every example below is **synthetic**: fictional events and invented headlines, not project articles.

**Sources inspected (static documents only):**
- QC protocol §1 (relevance), §4 (article types), §14–15 (multi-event linkage);
- codebook draft-0.5 §6–7 (MULTI_STORY, live blogs, very short text);
- `RELEVANCE_DECISION_GUIDE.md` and `SCREENING_INSTRUCTIONS.md`;
- `event_list.csv` (event names, keywords, anchor notes);
- Recovery Research Design §A (research question).

**Not inspected:** collection tables, logs and article data. They are in use by the running archive fallback, and
reading article text would also amount to pre-screening.

**Status of the criteria in the source.** The QC protocol header reads "PLANNING / DESIGN — NOT VALIDATED, NOT
IMPLEMENTED, NOT APPROVED FOR EXECUTION".
- REL-1, REL-3, REL-4 and REL-5 are category **[A]** (theoretically justified).
- REL-2 is **[B]** (provisional; its paragraph counts await the pilot).

**Synthetic events used in the examples:**
- **SYN-α:** "Hurricane Aster reaches Category 5 in the eastern Pacific". Anchor day D; window D to D+6. Register-style
  note: "anchor on the Category 5 designation rather than the full storm lifecycle".
- **SYN-β:** "The film *Northern Lights* wins Best Picture at the Academy Awards". Anchor day D. Note: "anchor on the
  Best Picture announcement".

---

## Cross-cutting finding: what is "the event"?
REL-1 refers to "the event as defined in the event register (who, what, where, when)". The register defines each event
by:
- a one-line name;
- keywords;
- an **anchor note** that deliberately narrows the event. Real register notes include: "anchor on the Category 5
  designation rather than the full storm lifecycle", "anchor on the PHEIC declaration date rather than the full ongoing
  epidemic", "narrowed to one flagship CES keynote rather than the full multi-day conference", and "anchor on the
  resolution/reopening vote rather than the full shutdown period".

Two readings are possible, and they give very different populations:

| Reading | The event is… | Consequence |
|---|---|---|
| **Narrow (anchor occurrence)** | the specific occurrence named (the Category 5 designation; the Best Picture award) | storm-impact, ceremony-wide and broader-epidemic stories become off-event or passing mentions; smaller, more homogeneous population |
| **Episode (story within the window)** | the news story the anchor belongs to, within the 7-day window (the storm while at or after Category 5; the ceremony and the winning film) | follow-ups, impacts and ceremony coverage are in; larger, more varied population |

The anchor notes were written to choose the **window and the query**, not explicitly to define relevance. The
criteria inherit that ambiguity. **This is the single most consequential open decision** (D-A below).

---

## REL-1 — Main subject

| Item | Audit |
|---|---|
| **Wording** | "The article's **main subject** is the event as defined in the event register (who, what, where, when); a passing mention is not enough." [A] |
| **Intended meaning** | Relevance is decided by topical centrality, not by keyword presence. It addresses the V1 problems of off-event items and multi-story pages. |
| **Ambiguities** | (1) Narrow vs episode event scope (above). (2) "Main subject" in mixed articles: what if the event is one of two co-equal topics? (3) Who/what/where/when are not written out per event; the register gives names and keywords, not structured fields. (4) No rule for **pre-event** pieces (previews, predictions) published inside the window. (5) Relevance of **reaction** pieces (statements, condolences, markets) whose subject is the reaction to the event. |
| **False positives** | Articles framed around the event but substantively about something else (e.g. a market report that opens with the event and then covers unrelated stocks). Long features whose ostensible hook is the event. |
| **False negatives** | Under the narrow reading: impact and consequence stories that readers and the outlet treat as "the story". Articles whose main subject is the event but which name it obliquely (a storm referred to only as "the storm"). |
| **Suggested clarification** | Add per-event **scope cards**: the core occurrence; what counts as the same story (impacts, reactions, follow-ups within the window); what does not (previews before the occurrence, separate episodes). Add a co-equal-topic rule (e.g. "main subject" = at least half the body concerns the event, or the headline and lead are about it). |
| **Clearly eligible (synthetic)** | SYN-α: "Aster becomes first Category 5 storm of the season" — lead and most paragraphs describe the upgrade, wind speeds and forecasts. |
| **Clearly ineligible (synthetic)** | SYN-α: "City council approves new budget" — one closing sentence mentions that Aster may bring rain. |
| **Ambiguous (synthetic)** | SYN-α: "Beach towns brace for dangerous surf as Aster churns offshore" (D+2), entirely about coastal surf warnings caused by the storm. On-event under the episode reading; arguably off-event under the narrow reading. |

## REL-2 — Operational test (provisional paragraph counts)

| Item | Audit |
|---|---|
| **Wording** | "Operational test: the event (or its defining actor and action) appears in the headline **or** the first 3 paragraphs, **and** ≥ 1 further body paragraph concerns it." [B] |
| **Intended meaning** | A reproducible proxy for REL-1: early prominence plus some sustained treatment. |
| **Ambiguities** | (1) **Logical status:** is REL-2 *necessary*, *sufficient*, or a *heuristic aid* to REL-1? The text calls it an "operational test" but REL-1 remains the criterion. If the two disagree, which governs? (2) **"Paragraph"** is undefined for extracted text: extraction may merge or split paragraphs, include standfirsts, captions, bylines or "Read more" lines. (3) **"Defining actor and action"** is not specified per event (for SYN-β: the film? the director? "Best Picture"?). (4) "Further" paragraph: does it mean a paragraph other than the one that satisfied the first clause, and does a headline-only first clause then require any body paragraph? (5) Very short items (one or two paragraphs) cannot meet "first 3 + 1 further" in a natural way. |
| **False positives** | An unrelated article with the event in the headline teaser and one paragraph of context. Pages where trafilatura captured a related-links block that mentions the event (the T3 audit found exactly this: a keyword appearing only in a "Read more" line). |
| **False negatives** | Feature-style articles with an anecdotal lede that names the event only in paragraph 4 or 5. Short wire briefs of 1–2 paragraphs (complete stories under 150 words exist in the T3 sample). Articles that refer to the event by an unlisted name. |
| **Suggested clarification** | (a) State REL-2 as a **screening aid**: REL-1 governs; REL-2 failure alone never excludes and REL-2 success alone never includes. This matches REL-5 and the protocol's "pre-screen never excludes". (b) Define a paragraph as a non-empty text block of at least about 10 words, excluding captions, bylines and link lists. (c) List the defining actor and action terms per event on the scope card. (d) Exempt items of 2 paragraphs or fewer from the "further paragraph" clause. (e) Keep the [B] status until the pilot reports how often REL-1 and REL-2 disagree. |
| **Clearly eligible (synthetic)** | SYN-β: headline "*Northern Lights* takes Best Picture"; paragraph 1 describes the win; paragraphs 4–6 cover reactions to it. |
| **Clearly ineligible (synthetic)** | SYN-β: a restaurant review whose final paragraph says the chef watched *Northern Lights* win. The event is not in the headline or first 3 paragraphs and gets no further treatment. |
| **Ambiguous (synthetic)** | SYN-β: a 2-paragraph wire brief, "*Northern Lights* named best picture; ceremony ratings dip". Paragraph 1 is about the award, paragraph 2 about TV ratings. The first clause passes, but "≥ 1 further paragraph concerns it" is unclear, and the main subject is split. |

## REL-3 — Follow-ups and consequences

| Item | Audit |
|---|---|
| **Wording** | "Follow-up and consequence pieces count if the event is their main subject." [A] |
| **Intended meaning** | Coverage after the occurrence (aftermath, investigations, reactions) is not excluded merely for being later. |
| **Ambiguities** | (1) Interaction with the narrow anchor notes: a consequence piece's main subject is often the consequence, not the anchored occurrence. (2) Time limit: the window (D to D+6) bounds discovery, but REL-3 sets no distance in causal steps. (3) It is silent on **pre-event** pieces (previews, predictions, "how to watch"). |
| **False positives** | Second-order stories (a market move attributed partly to the event; a celebrity outfit at the ceremony) counted as consequences. |
| **False negatives** | If the narrow reading is applied, genuine aftermath reporting is excluded although REL-3 intends to keep it. |
| **Suggested clarification** | Define "consequence" as a direct effect of the anchored occurrence that is the article's main subject. Add an explicit rule for previews: include or exclude, with a reason code (none of the three existing codes fits; the closest is REL_OFF_EVENT). |
| **Clearly eligible (synthetic)** | SYN-α: "Evacuations ordered as Category 5 Aster approaches coast" (D+1). |
| **Clearly ineligible (synthetic)** | SYN-α: "Insurance stocks fall on weak quarterly earnings", which mentions in passing that storm season "including Aster" adds uncertainty. |
| **Ambiguous (synthetic)** | SYN-β: "Who wore what: best looks from the awards night" (D+1). It is a consequence of the ceremony, but its main subject is fashion, not the Best Picture win. |

## REL-4 — Round-ups, live blogs, multi-story pages

| Item | Audit |
|---|---|
| **Wording** | "Round-ups and 'what you need to know' pieces count only if a single main story dominates, otherwise MULTI_STORY (codebook §7)." [A]. Codebook §7: MULTI_STORY = "several unrelated stories and no single article can be identified"; live blogs are judged on the captured snapshot. |
| **Intended meaning** | Keep pages that are about one story even if formatted as a round-up; exclude digests whose units are unrelated. |
| **Ambiguities** | (1) **"Dominates"** has no threshold (share of text? the headline topic? the first item?). (2) The codebook's MULTI_STORY definition ("unrelated stories") is stricter than REL-4's ("single main story dominates"): a digest of *related* sub-stories (all about the ceremony) is neither clearly dominated nor "unrelated". (3) Live blogs: the snapshot depends on capture time (publisher fetch vs archive capture), so the same URL could pass or fail depending on the source. |
| **False positives** | Hourly news digests whose first item happens to be the event. |
| **False negatives** | Live blogs devoted entirely to the event but containing many short entries, misread as "multi-story". |
| **Suggested clarification** | Define dominance operationally (e.g. the headline names the event and at least about half of the text concerns it). Align with the codebook: MULTI_STORY when no single story covers at least half the body. Record the snapshot source (publisher or archive) for live blogs; this is already available in the provenance. |
| **Clearly eligible (synthetic)** | SYN-α live page "Aster live: latest updates", where every entry concerns the storm. |
| **Clearly ineligible (synthetic)** | "Morning briefing: five things to know today", with five unrelated items, one of them a single sentence on Aster. |
| **Ambiguous (synthetic)** | SYN-β: "Awards night recap: all the winners", a list of every category. Best Picture is the headline item but takes about 15 % of the text. Single event (the ceremony) but no dominance of the anchored award. |

## REL-5 — Keyword match is never sufficient

| Item | Audit |
|---|---|
| **Wording** | "Keyword match alone (discovery) is never sufficient." [A] |
| **Intended meaning** | Discovery by query, and any automated keyword pre-screen, cannot establish relevance; a human judgment under REL-1 is required. |
| **Ambiguities** | (1) Does it extend to **headline** matches from the title-field queries (used for E007 and E009)? By wording, yes, but this should be explicit. (2) Is a highlighted keyword in the interface "keyword-based" assistance? The blinded interface does not highlight keywords, which is consistent. |
| **False positives** | Not applicable: REL-5 only prevents inclusion. Its risk is a screener relying on the query, which it guards against. |
| **False negatives** | None directly. |
| **Suggested clarification** | Add: "This includes title-field query matches and automated pre-screen results; neither is shown to the screener." |
| **Clearly eligible (synthetic)** | Any article meeting REL-1 on reading, regardless of how it was found. |
| **Clearly ineligible (synthetic)** | SYN-β: an article matched by the query because the idiom "northern lights" appears in a travel piece about aurora tours. Keyword match, wrong subject. |
| **Ambiguous (synthetic)** | SYN-β: a headline containing the film's title, "Is *Northern Lights* overrated?" (D+3), whose body debates the film's merits without mentioning the award. Keyword and actor match; is the award the subject? |

---

## Consistency with the research question
**Research question:** can presentation-related signals help identify confidently incorrect predictions that entropy
misses?
- **Role of the corpus.** The confirmatory tests use the benchmark (D-B). The screened news corpus (D-C) serves
  measurement: codebook development, stability, construct description and proxy training.
- **Two requirements follow for D-C:**
  1. events must be well-defined units for event-level comparison and event-held-out evaluation;
  2. presentation must not be **selected on**.

**Consistent:**
- REL-1 to REL-5 are **content-relevance** criteria. None refers to style, sensationalism, framing, outlet or veracity,
  so they do not build the measured constructs into the sample. This is the main validity requirement, and it is met.
- REL-5 and the blinding (outlet and URL hidden) reduce outlet-prestige and keyword anchoring.

**Risks to report or decide:**
1. **Format-correlated exclusions.** REL-4 (round-ups, live blogs), the REL-2 length structure and the narrow event
   reading may disproportionately exclude formats with distinctive presentation (live blogs, short briefs, soft-news
   follow-ups). This is not circular, but it shifts the construct distributions. The exclusions by type should be
   counted and reported (the reason codes allow this).
2. **Event-scope heterogeneity.** If scope cards differ in strictness across events, event differences in S, F or D
   may partly reflect the screening scope rather than coverage. One scope rule applied uniformly across events
   (narrow or episode) protects the event comparisons.
3. **Single screener.** The protocol's "double screening on ≥ 20 %" cannot be met. Consistency can only be estimated
   intra-rater; that limitation affects how the frame is described, not the research question itself.

---

## Incidental finding (documentation)
`scripts/v2_screening/SCREENING_INSTRUCTIONS.md` still describes the pre-blinding interface: outlet, retrieval and
quality filters, and the original URL. It should be updated to match the blinded tool before screening starts. It
was not changed in this read-only audit.

---

## Decisions requiring the researcher's approval
| ID | Decision | Options (no recommendation is binding) |
|---|---|---|
| D-A | **Event scope** | (i) narrow anchor occurrence; (ii) the news episode within the window. Apply one reading uniformly to all 10 events. |
| D-B | **Logical status of REL-2** | (i) necessary condition; (ii) screening aid with REL-1 governing (consistent with REL-5 and "pre-screen never excludes"); (iii) sufficient condition. |
| D-C | **Paragraph definition and short items** | define "paragraph"; decide whether items of 2 paragraphs or fewer are exempt from "further paragraph". |
| D-D | **Pre-event pieces** (previews, predictions, how-to-watch) | include, or exclude with which reason code (no existing code fits exactly). |
| D-E | **Round-up dominance threshold** | e.g. the headline names the event and at least half the body concerns it; align the codebook's MULTI_STORY wording. |
| D-F | **Per-event scope cards** | approve a short card per event listing the core occurrence, the defining actor and action terms, what counts as consequence, and the exclusions. |
| D-G | **Approval of REL-1…REL-5** as operational criteria (with or without D-A to D-F) | needed before screening decisions can be called protocol decisions rather than provisional ones. |
| D-H | **Agreement estimate** | replace "double screening ≥ 20 %" with an intra-rater re-screen (size to be decided). |
