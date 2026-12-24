# SP-v1 — Relevance Criteria and Decision Hierarchy

**Status: DRAFT, NOT FROZEN.** Prepared 2026-11-25 from researcher decisions D-A to D-G (Command 9). It takes effect
only when the researcher approves the bundle and the freeze manifest is written (see `05_AMENDMENT_POLICY.md`).

**What it replaces:** the provisional REL-1 to REL-5 wording of the Phase 1 V2 Article QC Protocol §1 (2026-11-24),
for screening purposes. In particular, the REL-2 paragraph-count test no longer applies.

**Unit:** one article–event candidate in the blinded screening queue. The queue contains only records whose current
QC state is RELEVANCE_PENDING and that have body text.

---

## 1. Decision hierarchy (apply in this order)

| Step | Question | If NO | If YES |
|---|---|---|---|
| 1. Article status | Does the text contain **substantive news content** (a reported event, development, fact, response, consequence or claim)? | `NOT_RELEVANT` + `NOT_AN_ARTICLE` | go to step 2 |
| 2. Event relevance (REL-1) | Is the article's **substantive subject** the target event, or a substantive consequence, response, development or impact **explicitly connected** to it? | go to step 3 to choose the exclusion code | go to step 4 |
| 3. Exclusion code | Choose exactly one: `REL_MULTI_STORY` (separate-story roundup), `REL_PRE_EVENT` (an outcome not yet occurred), `REL_PASSING_MENTION` (event incidental or brief), `REL_OFF_EVENT` (another subject; connection absent or unclear) | — | — |
| 4. Window | Within the event window? This is applied by the system (QC protocol DT-2), not judged by the screener | — | `RELEVANT` |

**When step 1 or step 2 cannot be decided** after reading the full text: `UNCERTAIN`, with a note (§7).

**Article status ≠ relevance.** A genuine article can be irrelevant (step 2 → `REL_*`). A page with no news content
is excluded at step 1 (`NOT_AN_ARTICLE`), whatever its topic.

## 2. REL-1 — Event relevance (D-A; the governing criterion)
An article is **RELEVANT** when its substantive subject concerns:
- **(a)** the target event itself, as defined on its scope card; **or**
- **(b)** a substantive consequence, response, development or impact that the text **explicitly connects** to the
  target event;

and it falls within the event window (anchor date to anchor + 6 days inclusive; system-applied).

Further rules:
- **Headline not required.** The event does **not** need to appear in the headline or the opening paragraph.
- **Exclusions:**
  - a relationship to the event that is merely incidental → `REL_PASSING_MENTION`;
  - a relationship that is unclear or not stated → `REL_OFF_EVENT`.
- **The connection must be in the text.** "Explicitly connected" means the article itself states the link (for
  example "after the declaration …", "following the blast …", "as a result of the storm …"). The screener's
  background knowledge does not supply a missing link.

## 3. REL-2 — Prominence (D-B; a screening aid only)
- **What it is:** an event mention in the headline or lead is *evidence* that helps locate the subject.
- **What it is not:** its absence never excludes, and its presence never includes. REL-2 never overrides REL-1.
- **When it is absent:** read the full text before deciding.

## 4. Article status and short items (D-C)
- **Length alone is never an exclusion criterion.** There is no minimum word or paragraph count.
- **Article-status consideration:** a short item (a brief, an alert, a one-paragraph report) goes forward if it
  contains substantive news content.
- **`NOT_AN_ARTICLE`** applies to:
  - headline-only content;
  - navigation or menu text;
  - script, cookie or bot walls;
  - sign-up, subscription or "contact us for the full story" pages;
  - link or headline lists;
  - photo or video captions or player text that report nothing;
  - any text without substantive news reporting.

## 5. Pre-event material (D-D)
- **`REL_PRE_EVENT`:** the article's **central subject** is a prediction of an outcome, or a description of the
  event as something that **has not yet occurred** according to the event scope. Examples: previews, "what to
  expect", how to watch, forecasts.
- **Not pre-event (judge by REL-1):** post-event reporting that discusses future implications, consequences, policy,
  response or recovery.
- **In-progress reporting** of the event as it happens is not pre-event.

## 6. Roundups and multi-story content (D-E)
- **`REL_MULTI_STORY`:** the target event is one item among **multiple independently developed stories**. Examples:
  news-in-brief, daily briefings, newsletters, "today's live updates" across unrelated topics, top-stories listings.
- **`REL_PASSING_MENTION`:** a single-story article in which the target event is incidental or briefly mentioned
  rather than substantively covered.
- **No word-count or percentage thresholds** are used.
- **A single-story article about the event** that also gives context or background is judged by REL-1. It is not a
  roundup.

## 7. Ambiguity
- **Mark `UNCERTAIN`, with a note naming the unclear point, only after reading the full text.** For example: "link to
  the event not explicit", "unclear whether the outcome had occurred", "possibly a briefing".
- **Return to `UNCERTAIN` items in a later session** (at least 24 h later) and decide them. Each change is logged
  automatically as a superseding audit row.
- **Items still undecidable stay `UNCERTAIN`.** They are reported as such; no decision is forced.

## 8. REL-5 — Information that never decides
- **Never decisive:** keyword matches, discovery queries, title-field hits, automated pre-screen results, outlet
  reputation, presentation style or tone.
- **Hidden from the screener:** outlet, domain, URL, dates, archive status, retrieval metadata, QC metadata and
  duplicate or syndication status.

## 9. Exact-duplicate propagation (Part 2 rules)
- **When it applies:** a decision may be propagated only to **confirmed exact copies** with:
  - the same event;
  - an identical normalised body (SHA-256);
  - an identical normalised headline;
  - no decision of their own.
- **How it is recorded:** rule `PROPAGATED-EXACT-v1`, decided_by RULE, citing the source screening ID and audit ID.
- **Never propagated:**
  - to near-duplicates or syndication-group members;
  - across events;
  - where decided copies disagree.
