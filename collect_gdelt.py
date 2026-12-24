"""
Phase 1 pilot collector -- GDELT.

Usage:
    python collect_gdelt.py
        -> collect all events

    python collect_gdelt.py E005
        -> collect only E005

The E005-only mode is useful for controlled source comparisons.
"""

import json
import os
import sys
import time

import pandas as pd
import requests


RAW_DIR = "data/raw/online"
os.makedirs(RAW_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (phase1-research-pilot/0.3)"
}

# Conservative delay because GDELT has been returning 429 responses.
SECONDS_BETWEEN_REQUESTS = 30

MAX_RETRIES_ON_429 = 2

# Important:
# Use the same maximum request size as the MediaCloud pilot.
MAX_RECORDS = 200


def query_gdelt(query, start_date, end_date):
    """
    Query the GDELT DOC API.
    """

    params = {
        "query": query,
        "mode": "artlist",
        "format": "json",
        "maxrecords": MAX_RECORDS,
        "startdatetime": start_date,
        "enddatetime": end_date,
    }

    resp = requests.get(
        "https://api.gdeltproject.org/api/v2/doc/doc",
        params=params,
        headers=HEADERS,
        timeout=30,
    )

    if resp.status_code == 429:
        print(
            "-> GDELT Retry-After: "
            f"{resp.headers.get('Retry-After', 'not provided')}"
        )
        print(
            f"-> GDELT response: {resp.text[:500]}"
        )

    return resp

def to_gdelt_datetime(date_str):
    """
    Convert DD-MM-YYYY to GDELT YYYYMMDDHHMMSS.
    """

    return pd.to_datetime(
        date_str,
        format="%d-%m-%Y"
    ).strftime("%Y%m%d000000")


def collect_event(row):
    """
    Collect one event from GDELT.
    """

    event_id = row["event_id"]
    query = row["gdelt_query"]
    anchor = row["anchor_date"]

    if pd.isna(anchor) or pd.isna(query):
        print(
            f"[{event_id}] missing anchor_date or gdelt_query, skipping"
        )
        return False

    start = to_gdelt_datetime(anchor)

    end_ts = (
        pd.to_datetime(
            anchor,
            format="%d-%m-%Y"
        )
        + pd.Timedelta(days=7)
    )

    end = end_ts.strftime("%Y%m%d000000")

    print()
    print("=" * 70)
    print(f"EVENT: {event_id}")
    print(f"QUERY: {query}")
    print(f"START: {start}")
    print(f"END:   {end}")
    print(f"MAX RECORDS: {MAX_RECORDS}")
    print("=" * 70)

    # ---------------------------------------------------------
    # Initial request
    # ---------------------------------------------------------

    try:

        resp = query_gdelt(
            query,
            start,
            end
        )

    except requests.exceptions.RequestException as exc:

        print(
            f"-> request failed "
            f"({type(exc).__name__}): {exc}"
        )

        return False

    print(f"Status: {resp.status_code}")

    # ---------------------------------------------------------
    # Retry 429 responses
    # ---------------------------------------------------------

    attempt = 0

    while (
        resp.status_code == 429
        and attempt < MAX_RETRIES_ON_429
    ):

        attempt += 1

        wait = 30 * attempt

        print(
            f"-> 429 rate limit"
            f" | retry {attempt}/{MAX_RETRIES_ON_429}"
            f" | waiting {wait}s"
        )

        time.sleep(wait)

        try:

            resp = query_gdelt(
                query,
                start,
                end
            )

        except requests.exceptions.RequestException as exc:

            print(
                f"-> retry failed "
                f"({type(exc).__name__}): {exc}"
            )

            return False

        print(
            f"Status after retry: {resp.status_code}"
        )

    # ---------------------------------------------------------
    # Successful response
    # ---------------------------------------------------------

    if resp.status_code == 200:

        try:

            result = resp.json()

            articles = result.get(
                "articles",
                []
            )

            output_file = (
                f"{RAW_DIR}/{event_id}_gdelt.json"
            )

            with open(
                output_file,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    result,
                    f,
                    indent=2
                )

            print(
                f"SUCCESS: {len(articles)} articles saved"
            )

            print(
                f"File: {output_file}"
            )

            return True

        except json.JSONDecodeError:

            output_file = (
                f"{RAW_DIR}/{event_id}_raw.txt"
            )

            with open(
                output_file,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(resp.text)

            print(
                "WARNING: GDELT returned HTTP 200 "
                "but response was not valid JSON."
            )

            print(
                f"Raw response saved to: {output_file}"
            )

            return False

    # ---------------------------------------------------------
    # Rate limit after retries
    # ---------------------------------------------------------

    if resp.status_code == 429:

        print(
            "FAILED: GDELT still returned 429 "
            "after retries."
        )

        print(
            "Do not repeatedly retry immediately."
        )

        return False

    # ---------------------------------------------------------
    # Other HTTP errors
    # ---------------------------------------------------------

    print(
        f"FAILED: HTTP {resp.status_code}"
    )

    print(
        f"Response: {resp.text[:500]}"
    )

    return False


def main():

    events = pd.read_csv(
        "event_list.csv"
    )

    # ---------------------------------------------------------
    # Optional event ID argument
    # ---------------------------------------------------------

    if len(sys.argv) > 1:

        requested_event = sys.argv[1].strip().upper()

        matching = events[
            events["event_id"].astype(str).str.upper()
            == requested_event
        ]

        if matching.empty:

            print(
                f"ERROR: Event '{requested_event}' "
                f"was not found in event_list.csv"
            )

            print(
                "Available events:"
            )

            print(
                events["event_id"].tolist()
            )

            sys.exit(1)

        events = matching

        print(
            f"Running ONLY event: {requested_event}"
        )

    else:

        print(
            "No event ID supplied."
        )

        print(
            "Running all events."
        )

    # ---------------------------------------------------------
    # Process selected events
    # ---------------------------------------------------------

    successful = []
    failed = []

    for index, (_, row) in enumerate(
        events.iterrows()
    ):

        event_id = row["event_id"]

        success = collect_event(row)

        if success:

            successful.append(event_id)

        else:

            failed.append(event_id)

        # Don't wait after the final event.
        if index < len(events) - 1:

            print()
            print(
                f"Waiting "
                f"{SECONDS_BETWEEN_REQUESTS}s "
                f"before next event..."
            )

            time.sleep(
                SECONDS_BETWEEN_REQUESTS
            )

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    print()
    print("=" * 70)
    print("GDELT COLLECTION SUMMARY")
    print("=" * 70)

    print(
        f"Successful: {successful if successful else 'None'}"
    )

    print(
        f"Failed:     {failed if failed else 'None'}"
    )

    print(
        f"Maximum records requested per event: "
        f"{MAX_RECORDS}"
    )

    print(
        f"Output directory: {RAW_DIR}"
    )


if __name__ == "__main__":
    main()