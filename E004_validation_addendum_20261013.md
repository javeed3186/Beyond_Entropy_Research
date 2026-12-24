# E004 Validation Addendum - 13 October 2026

## Additional retrieval experiment: broad query

- Query: `("cancer" OR "cancer cases" OR "cancer diagnoses") AND (WHO OR "World Health Organization" OR IARC)`
- Collection window: 2026-07-08 to 2026-07-15
- Records returned: 200
- Collection status: Completed without reported failures
- Output:
  - `data/raw/online/mediacloud_staging/E004_cancer_broad_query/E004_mediacloud.csv`
  - `data/raw/online/mediacloud_staging/E004_cancer_broad_query/E004_mediacloud.json`
- Preliminary review file:
  - `data/raw/online/mediacloud_staging/E004_cancer_broad_query/E004_broad_relevance_review.csv`

## Data-quality audit

- 200 rows and 200 unique Media Cloud IDs.
- 200 unique article URLs.
- No missing values or exact duplicate rows in the CSV.
- Publication dates ranged from 2026-07-08 through 2026-07-15.
- The broad title screen selected 60 of 200 records for closer review.
- Five records matched the initial report-candidate screening rule; manual inspection identified three promising report-related headlines and two clear false positives.
- Normalized-title analysis identified 16 repeated-headline clusters containing 79 records. These clusters include unrelated and syndicated stories; they are not a count of duplicate relevant articles.
- The collector reached its configured limit of 200 records. Whether additional pages contain further relevant coverage has not been established.

## Assessment

The broad query completed technically but produced substantial off-topic coverage and repeated syndicated stories. It fails the current precision test for direct use in the event dataset.

The targeted query previously returned three promising report-related records, but relevance and coverage adequacy have not been fully established. Title screening is preliminary and may miss relevant articles.

## Decision and safeguards

- E004 remains a proposed candidate with validation pending.
- Do not merge staged results into the main dataset.
- Do not mark E004 approved based on record counts or title screening alone.
- Preserve the original and targeted experiment outputs.
- Keep this addendum separate from the main checkpoint until E004 validation is complete.

