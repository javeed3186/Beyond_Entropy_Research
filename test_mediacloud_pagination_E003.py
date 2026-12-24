import json
import sys
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import mediacloud.api

import collect_mediacloud as collector


EVENT_ID = "E003"
PAGE_SIZE = 25
MAX_PAGES = 20

STAGE_DIR = (
    Path("data/processed/mediacloud_staging")
    / EVENT_ID
)

CSV_PATH = STAGE_DIR / f"{EVENT_ID}_paginated.csv"
JSON_PATH = STAGE_DIR / f"{EVENT_ID}_paginated.json"
REPORT_PATH = STAGE_DIR / f"{EVENT_ID}_pagination_report.json"

EXPECTED_COLUMNS = [
    "event_id",
    "mediacloud_id",
    "title",
    "media_name",
    "media_url",
    "publish_date",
    "indexed_date",
    "language",
    "url",
]


def main():
    # Safety checks: never overwrite existing staged outputs.
    existing_outputs = [
        path for path in [CSV_PATH, JSON_PATH, REPORT_PATH]
        if path.exists()
    ]

    if existing_outputs:
        print("STOP: Existing staging output detected.")
        for path in existing_outputs:
            print(" ", path)
        print("No output files were written.")
        return

    events = collector.load_events()
    matches = events[
        events["event_id"].astype(str).str.strip().str.upper()
        == EVENT_ID
    ]

    if matches.empty:
        raise RuntimeError(f"Event {EVENT_ID} was not found.")

    row = matches.iloc[0]
    query = collector.clean_query(row["gdelt_query"])
    start_date, end_date = collector.build_date_window(
        row["anchor_date"]
    )
    collection_ids = collector.get_collection_ids()

    print("=== E009 PAGINATED STAGING COLLECTION ===")
    print("Query:", query)
    print("Date window:", start_date, "to", end_date)
    print("Collection IDs:", collection_ids)
    print("Page size:", PAGE_SIZE)
    print("Maximum pages:", MAX_PAGES)
    print("Output directory:", STAGE_DIR)

    api = mediacloud.api.SearchApi(collector.get_api_key())
    collector.validate_api(api)

    raw_stories = []
    seen_ids = set()
    seen_urls = set()
    duplicate_ids = 0
    duplicate_urls = 0
    page_summaries = []
    token = None
    pagination_exhausted = False
    stop_reason = None

    for page_number in range(1, MAX_PAGES + 1):
        kwargs = {
            "query": query,
            "start_date": start_date,
            "end_date": end_date,
            "collection_ids": collection_ids,
            "source_ids": [],
            "platform": collector.PLATFORM,
            "page_size": PAGE_SIZE,
        }

        if token:
            kwargs["pagination_token"] = token

        try:
            stories, next_token = api.story_list(**kwargs)
        except Exception as exc:
            stop_reason = (
                f"API error on page {page_number}: "
                f"{type(exc).__name__}: {exc}"
            )
            print("STOP:", stop_reason)
            break

        page_ids = set()
        page_urls = set()
        page_duplicate_ids = 0
        page_duplicate_urls = 0

        for story in stories:
            story_id = story.get("id")
            url = story.get("url")

            if story_id is not None:
                story_id = str(story_id)
                if story_id in seen_ids:
                    duplicate_ids += 1
                    page_duplicate_ids += 1
                else:
                    seen_ids.add(story_id)
                    page_ids.add(story_id)

            if url:
                url = str(url).strip()
                if url in seen_urls:
                    duplicate_urls += 1
                    page_duplicate_urls += 1
                else:
                    seen_urls.add(url)
                    page_urls.add(url)

        raw_stories.extend(stories)

        page_summaries.append({
            "page": page_number,
            "stories_returned": len(stories),
            "new_unique_ids": len(page_ids),
            "new_unique_urls": len(page_urls),
            "duplicate_ids_on_page": page_duplicate_ids,
            "duplicate_urls_on_page": page_duplicate_urls,
            "continuation_token_available": bool(next_token),
        })

        print(
            f"Page {page_number}: {len(stories)} stories; "
            f"{len(seen_ids)} unique IDs; "
            f"{len(seen_urls)} unique URLs; "
            f"next token={bool(next_token)}"
        )

        if not stories:
            stop_reason = "Empty page returned."
            if not next_token:
                pagination_exhausted = True
            break

        if not next_token:
            pagination_exhausted = True
            stop_reason = "Pagination exhausted."
            break

        token = next_token

    # Convert using the project's existing row-cleaning function.
    rows = [
        collector.clean_story(story, EVENT_ID)
        for story in raw_stories
    ]

    df = pd.DataFrame(rows, columns=EXPECTED_COLUMNS)

    report = {
        "event_id": EVENT_ID,
        "query": query,
        "start_date": str(start_date),
        "end_date": str(end_date),
        "collection_ids": collection_ids,
        "platform": collector.PLATFORM,
        "page_size": PAGE_SIZE,
        "max_pages": MAX_PAGES,
        "pages_fetched": len(page_summaries),
        "stories_received": len(raw_stories),
        "unique_story_ids": len(seen_ids),
        "unique_urls": len(seen_urls),
        "repeated_story_ids": duplicate_ids,
        "repeated_urls": duplicate_urls,
        "pagination_exhausted": pagination_exhausted,
        "stop_reason": stop_reason,
        "page_summaries": page_summaries,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "note": (
            "Staging collection only. Results have not been relevance-"
            "reviewed and do not replace the existing dataset."
        ),
    }

    # Do not create empty outputs after an API failure.
    if not raw_stories:
        print("No stories collected; no output files written.")
        print("Report:", json.dumps(report, indent=2))
        return

    STAGE_DIR.mkdir(parents=True, exist_ok=True)

    # Recheck immediately before writing.
    if any(path.exists() for path in [CSV_PATH, JSON_PATH, REPORT_PATH]):
        raise RuntimeError(
            "A staging output appeared during collection; refusing to overwrite."
        )

    df.to_csv(CSV_PATH, index=False, encoding="utf-8")

    with JSON_PATH.open("w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=2, ensure_ascii=False)

    with REPORT_PATH.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)

    print("\n=== COLLECTION SUMMARY ===")
    print("Rows saved:", len(df))
    print("Unique story IDs:", len(seen_ids))
    print("Unique URLs:", len(seen_urls))
    print("Repeated IDs:", duplicate_ids)
    print("Repeated URLs:", duplicate_urls)
    print("Pagination exhausted:", pagination_exhausted)
    print("Stop reason:", stop_reason)
    print("CSV:", CSV_PATH)
    print("JSON:", JSON_PATH)
    print("Report:", REPORT_PATH)
    print("\nExisting raw dataset was not intentionally modified.")


if __name__ == "__main__":
    main()
