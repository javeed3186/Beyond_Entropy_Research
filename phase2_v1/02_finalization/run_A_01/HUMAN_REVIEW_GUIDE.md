# Human Review Guide — Run A

You have **three review workbooks** in `review_packets/`. Together they decide which records form one
article and which records are usable. Nothing has been decided for you: every decision cell is empty.

## Before you start

1. Close every other file from this project.
2. **Do not open** these folders until all three workbooks are finished:
   - `review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE/`
   - `analysis/`, `dataset/`, `sampling/`, `strategy_f_reproducible_run_02/`

   They show what the computer proposed. Seeing them first would bias your decisions.
3. Do not use ChatGPT, Claude or any AI tool, and do not use summaries. Read the original texts.
4. Work in a copy. Save it with your initials and the date, for example
   `01_PAIR_REVIEW_BLIND_AK_2026-11-24.xlsx`, in the same `review_packets/` folder.
   Keep the original workbook unchanged.

## Order of work (most important first)

| Order | Workbook | Items | Why first |
|---|---|---:|---|
| 1 | `01_PAIR_REVIEW_BLIND.xlsx` | 48 pairs | These decide which records are merged |
| 2 | `02_TEXT_QUALITY_REVIEW.xlsx` | 49 records | These decide which texts are usable |
| 3 | `03_EVENT_RELEVANCE_REVIEW.xlsx` | 28 records | These decide which records belong to their event |

You can stop between workbooks. Set `completed` to `YES` only for rows you have finished.

## Workbook 1 — pairs

Open **`01_PAIR_REVIEW_SIDE_BY_SIDE.html`** in your web browser to read Article A and Article B next to
each other. Click a pair number at the top to jump to it. Write your decisions in the Excel workbook.

For each pair choose one decision:

| Decision | Choose it when |
|---|---|
| `SAME_UNDERLYING_ARTICLE` | Both are versions of the same written article: identical, trimmed, re-headlined, edited or updated. |
| `SAME_EVENT_INDEPENDENT` | Same event, but written separately. Shared quotes or figures do not count as copying. |
| `QUOTATION_OR_PARTIAL_REUSE` | One article pastes a paragraph or a dispatch from the other but is otherwise a different article. |
| `DIFFERENT` | Different stories. |
| `UNRESOLVED` | You cannot decide from the text. Say why. |

Tips:

- Ignore subscription boxes, newsletter prompts, menus and "related stories" lists.
- A long article containing a short one is not automatically a copy: ask whether the long article is
  *the same article, extended*, or *a different article that quotes the short one*.
- Fill `rationale` with one or two sentences, `confidence` with LOW / MEDIUM / HIGH, your initials in
  `reviewer`, and the date as YYYY-MM-DD.

## Workbook 2 — text quality

For each record choose: `ACCEPTABLE_TEXT`, `SHORT_TEXT`, `PAYWALL_OR_TEASER`, `LIVEBLOG_OR_ROUNDUP`,
`BOILERPLATE_CONTAMINATION`, `CORRUPTED_TEXT` or `UNRESOLVED`. Ask: *could someone judge how this
article presents its story from this text alone?* If yes, `ACCEPTABLE_TEXT`.

This review is only partly blind: every record here was picked because its text may have a problem.

## Workbook 3 — event relevance

Each row shows the assigned event name and date. Choose `RELEVANT_TO_ASSIGNED_EVENT` if the event is a
substantive subject of the article, `NOT_RELEVANT_TO_ASSIGNED_EVENT` if it is about something else or
mentions the event only in passing, or `UNCERTAIN`.

## When you have finished

Tell Claude the file names of your completed copies. Claude will check that every row is complete, that
no text was changed, and will then compare your decisions with the proposals. Your decisions are
recorded as **researcher decisions**; the computer's proposals stay separate.

Some records appear in more than one workbook (for example laist.com records 459–461). Answer each
question on its own terms.
