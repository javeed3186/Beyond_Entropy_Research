# Screening Guide (SP-v1, DRAFT): researcher-facing

One screener: the researcher. For each item, read the event's scope card and then the article text. You see only the
screening ID, the event, the headline, the text and its length.

**Hidden from you by design:** outlet, domain, URL, dates, archive status, retrieval metadata and duplicate or
syndication status. Do not look them up.

## 1. Is it an article? (step 1)
- **Yes:** the text contains substantive news content (something reported as having happened, being done, said or
  claimed). A three-sentence brief counts.
- **No → `NOT_RELEVANT` + `NOT_AN_ARTICLE`:**
  - a headline alone;
  - a menu or navigation text;
  - a "JavaScript disabled" or bot-check page;
  - a sign-up or "contact us for the full story" page;
  - a list of links or headlines;
  - a caption or video-player text that reports nothing.
- **Length never decides.**

## 2. Is it about the event? (step 2, REL-1, which decides)
- **`RELEVANT` if the article's substantive subject is:**
  - the event on the scope card; or
  - a substantive consequence, response, development or impact that the **text itself explicitly connects** to the
    event.
- **The headline does not need to mention the event.** Read the full text when the headline or opening does not
  mention it.

## 3. Consequences and responses
Aftermath, official responses, investigations, reactions, impacts, recovery and future implications count when the
article states the link to the event. If the link is only your inference, the article is `REL_OFF_EVENT`.

## 4. Pre-event predictions
- **`REL_PRE_EVENT`:** the central subject is a prediction or an outcome that, according to the text, **has not
  happened yet** (previews, "what to expect", forecasts, how to watch).
- **Not pre-event:** reporting *after* the event about what happens next.

## 5. Roundups
`REL_MULTI_STORY` when the event is one item among several separately developed stories (a briefing, news-in-brief, a
top-stories list, live updates on unrelated topics). There is no word-count rule.

## 6. Passing mentions
- **`REL_PASSING_MENTION`:** a single-story article on another subject that mentions the event incidentally or
  briefly.
- **`REL_OFF_EVENT`:** the subject is something else and there is no clear connection to the event.

## 7. Short articles
Short is fine. Judge a short item by steps 1 and 2 like any other. Never exclude for length.

## 8. Ambiguous cases
- **`UNCERTAIN` + a note** saying what is unclear. Use it only after reading the full text.
- **Revisit `UNCERTAIN` items in a later session** (at least 24 h later). Changing a decision is allowed; it is logged
  automatically, and the old decision is kept.
- **If still undecidable, leave it `UNCERTAIN`.**

## 9. REL-1 and REL-2
- **REL-1 (main subject) is the decision.**
- **REL-2 (the event in the headline or lead) is only a hint:** it helps you find the subject quickly. Its absence
  never excludes, and its presence never includes.

## 10. Recording decisions
- **Choose one decision:** `RELEVANT`, `NOT_RELEVANT` or `UNCERTAIN`.
- **For `NOT_RELEVANT`, choose exactly one code** in this order of checking:
  1. `NOT_AN_ARTICLE`;
  2. `REL_MULTI_STORY`;
  3. `REL_PRE_EVENT`;
  4. `REL_PASSING_MENTION`;
  5. `REL_OFF_EVENT`.
- **Leave the code blank** for `RELEVANT` and `UNCERTAIN`.
- **Notes** are optional, but expected for borderline decisions.
- **Never use** keyword matches, the outlet or the writing style as reasons.
- **Every save is appended** to `decision_audit.jsonl`. Nothing is overwritten.

**Tool operation** (build, serve, validate, export): see `scripts/v2_screening/SCREENING_INSTRUCTIONS.md`.
