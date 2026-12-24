# Phase 2 Progress — Materials Audit Report

**Audit type:** Read-only review of existing Phase 2 preparation materials

**Last progress update:** 2026-10-20

**Status:** Preparation audit and initial codebook refinement are complete;
human calibration, annotation, and reliability assessment are **not** complete.

### Current Phase 2 status

**Completed**

- Initial dataset and annotation-batch audit.
- Inspection of the existing 27-article calibration sample.
- Initial codebook refinement to version `draft-0.2` for researcher review.

**In progress**

- Finalizing operational definitions and scoring anchors through researcher
  review.
- Defining the final missing-data and duplicate-review policies.
- Resolving the version mismatch between the revised codebook (`draft-0.2`)
  and the unchanged batch/script metadata (`draft-0.1`).

**Not started**

- Actual independent calibration annotation.
- Inter-annotator agreement assessment.
- Calibration disagreement resolution.
- Full annotation of the 759 unique source articles.

The statuses above describe tasks, not a percentage-complete estimate.
The detailed materials audit below is retained as project history and has
been updated where its earlier codebook findings were superseded.

## 1. File inventory

All four requested files were present and read successfully. CSV contents were
analyzed without running the preparation script.

| File | Purpose | Size recorded during initial audit | Columns or structure |
|---|---|---:|---|
| `data/processed/phase2_calibration_sample.csv` | Selected calibration articles | 141,342 bytes | 17 columns: `calibration_sample_id` plus the 16 fields from the review-ready dataset |
| `data/processed/phase2_annotation_batch.csv` | Article records repeated for annotator assignments | 9,756,005 bytes | 25 columns: 16 source fields and 9 annotation/assignment fields |
| `scripts/prepare_phase2_annotation_batch.py` | Prepares the multi-annotator CSV | 6,962 bytes | Constants and functions for schema validation, eligibility status, batch expansion, and guarded output |
| `PHASE2_ANNOTATION_CODEBOOK_DRAFT.md` | Proposed annotation definitions and scales | 5,454 bytes | Draft status/version, general instructions, proposed scales, unresolved Reason Score, approval record |

## 2. Calibration sample

**Verified facts:** The sample contains **27 rows, 27 unique URLs, and 9 event
IDs**. Each represented event has exactly three articles:

| Event | Articles |
|---|---:|
| E001 | 3 |
| E002 | 3 |
| E003 | 3 |
| E004 | 0 |
| E005 | 3 |
| E006 | 3 |
| E007 | 3 |
| E008 | 3 |
| E009 | 3 |
| E010 | 3 |

E004 is absent from this sample and from the annotation batch. The preparation
script lists E001–E010 as expected events, but its generated files do not
explain why E004 has no source records. **The upstream reason for E004's
absence could not be verified from these four files.**

No sample row has a blank title, URL, article text, or event ID. The sample
does not contain the research-label fields, so there are no research labels
to audit in that file.

### Sample review-flag totals

| Flag | Rows flagged |
|---|---:|
| `duplicate_text` | 5 |
| `duplicate_url` | 0 |
| `short_text` | 0 |
| `suspicious_title` | 2 |
| `needs_review` | 7 |
| `manually_reviewed` | 0 |

The seven flagged rows are:

- **E001, fox5dc.com**, “Travel disruptions expected to continue after end of
  government shutdown” — `duplicate_text`, `needs_review`.
- **E001, wglt.org**, “Why flight disruptions could linger even after the
  government shutdown ends” — `duplicate_text`, `needs_review`.
- **E005, rappler.com**, “IN PHOTOS: The aftermath of the magnitude 6.9
  earthquake in Cebu” — `suspicious_title`, `needs_review`.
- **E006, twincities.com**, “Trump invites teen lifeguard to White House
  following rescue at California beach” — `duplicate_text`, `needs_review`.
- **E006, dailypress.com**, same title — `duplicate_text`, `needs_review`.
- **E007, engadget.com**, “AMD at CES 2026: Live updates from CEO Lisa Su
  keynote presentation” — `suspicious_title`, `needs_review`.
- **E009, clickorlando.com**, “Cassandra Kulukundis wins inaugural casting
  Oscar, for One Battle After Another” — `duplicate_text`, `needs_review`.

No sample article is marked manually reviewed. These flags remain visible;
they do not establish that a record should be removed.

## 3. Duplicate and quality audit

Article-body text was compared across the sample and the 759 distinct article
URLs represented in the batch—not just titles or flag values.

### Exact duplicate article bodies

The sample contains **five records in four exact-body groups**. The compared
article-body strings are identical across URLs:

| Event | Sample record(s) | Full-dataset matching evidence |
|---|---|---|
| E001 | fox5dc.com, “Travel disruptions expected to continue after end of government shutdown” | Exact body also appears at fox10phoenix.com, fox2detroit.com, fox4news.com, and fox6now.com: 5 records total. |
| E001 | wglt.org, “Why flight disruptions could linger even after the government shutdown ends” | Exact body appears at 10 other publisher domains, including wamc.org, kpbs.org, and capeandislands.org: 11 records total. |
| E006 | twincities.com and dailypress.com, “Trump invites teen lifeguard to White House following rescue at California beach” | Both sample URLs contain the same 3,777-character body. The same body appears at 16 other publisher domains: 18 records total. |
| E009 | clickorlando.com, “Cassandra Kulukundis wins inaugural casting Oscar…” | Exact body appears at ksat.com, clickondetroit.com, news4jax.com, and wsls.com: 5 records total. |

This is verified textual equality, not a conclusion about article provenance.
The files do not establish why publishers share the text. No records are
recommended for automatic deletion.

### Same or similar headlines with different article bodies

The batch's 759 unique articles include cases where headline text matches or
is similar but the body differs. Body distinction was checked using differing
normalized-body hashes and lengths.

- **E001, wglt.org**, “Why flight disruptions could linger even after the
  government shutdown ends” (3,271 characters) has the same normalized
  headline as:
  - houstonpublicmedia.org (7,724 characters),
  - biztoc.com (5,072 characters), and
  - northcountrypublicradio.org (7,729 characters).
  Their bodies differ from the WGLT body.
- The WGLT headline is also similar to NPR's “Why flight disruptions could
  linger even after the shutdown: NPR” (headline-string similarity 0.871);
  the body lengths are 3,271 and 3,328 characters, and body hashes differ.
- **E009, clickorlando.com**, “Cassandra Kulukundis wins inaugural casting
  Oscar…” has similar headlines with different bodies at
  timesofindia.indiatimes.com (similarity 0.855; 2,734-character body) and
  winnipegfreepress.com (0.879; 3,819-character body), compared with the
  2,722-character ClickOrlando body.

Similarity values are a text-comparison aid, not research labels or a
decision rule.

### Duplicate URLs and flagged records

- The calibration sample has **no duplicate URLs**.
- Each annotator has 759 URLs and no repeated URL within that annotator's rows.
- Each source URL appears three times in the overall batch—once per
  annotator—by design.
- The sample flags and records are listed in Section 2. No sample row has
  `short_text` set.

## 4. Annotation batch

**Verified facts:** The batch has **2,277 rows**, 25 columns, 759 distinct
URLs, and nine event IDs. It contains records with nonblank article titles,
URLs, and text—not empty article placeholders. External publication validity
was not checked.

| Event | Batch rows | Distinct articles |
|---|---:|---:|
| E001 | 513 | 171 |
| E002 | 432 | 144 |
| E003 | 18 | 6 |
| E004 | 0 | 0 |
| E005 | 72 | 24 |
| E006 | 312 | 104 |
| E007 | 33 | 11 |
| E008 | 444 | 148 |
| E009 | 411 | 137 |
| E010 | 42 | 14 |

The 759 source records are repeated once each for `annotator_1`,
`annotator_2`, and `annotator_3`. These are placeholder IDs, not verified
annotator identities. The article set is the same for each, with no duplicate
URL/article-assignment pair.

All six fields intended for annotation are blank on every row:
`sensationalism`, `framing_intensity`, `structural_distortion`, `reason_score`,
`confidence`, and `notes`. The batch therefore contains no completed
annotations.

The script-derived eligibility statuses are:

| `annotation_eligibility_status` | Batch rows | Distinct articles |
|---|---:|---:|
| `eligible_pending_researcher_confirmation` | 1,401 | 467 |
| `quality_review_recommended` | 864 | 288 |
| `extraction_review_required` | 12 | 4 |

These are preparation statuses, not researcher-approved inclusion decisions.
The underlying quality flags are retained in the CSV. Across one copy of each
source article, `needs_review` is set for 290 records; six records are marked
`manually_reviewed`. The script's status logic is described below.

**Assessment:** The batch is structurally usable for data entry, but **not
ready for approved research annotation without further preparation**: the
codebook remains a draft, IDs are placeholders, Reason Score is unresolved,
and quality/extraction-review statuses still need researcher decisions. It is
also the full 759-article corpus repeated for three annotators, not a
27-article calibration assignment.

## 5. Codebook and script review

### Codebook contents

The revised [Phase 2 codebook](</D:/Beyond_Entropy_Research/PHASE2_ANNOTATION_CODEBOOK_DRAFT.md>)
is version `draft-0.2` and marked **DRAFT / REQUIRES RESEARCHER REVIEW**.
Researcher review remains pending; the definitions and scales are proposals,
not validated measurements.

It retains proposed 0–4 pilot scales for Sensationalism and Framing Intensity,
and names the former structural-distortion construct **Headline–Body
Misalignment** while preserving the existing CSV field `structural_distortion`.
It adds hypothetical examples and clarifies missing-text handling, duplicate
and quality flags, article-record versus unique-text/event units, and the
independent calibration sequence.

`reason_score` remains blank and unresolved; no definition or proxy was added.
Numerical `confidence` collection is deferred during initial calibration;
the existing schema field is retained and left blank. The sample remains an
initial calibration pilot, not evidence that the instrument is reliable.

### Script behavior and alignment

The preparation script uses `draft-0.1`, creates three default placeholder
annotator IDs, copies required source fields, leaves research
labels/confidence/notes blank, and assigns a status based on extraction-review
and quality flags. Its output-open mode refuses to overwrite an existing
file.

The script's behavior still matches the blank-label preparation intent, but
the revised codebook and unchanged prepared files now have a version mismatch.
The script default and existing batch remain at `draft-0.1`, while the
codebook is `draft-0.2`. The script and CSV were intentionally not changed as
part of this documentation update. Do not treat the existing batch's version
field as identifying the revised codebook. Before generating or distributing
a batch for this codebook, decide how to align the version metadata; no code
or data change has been made.

Other verified behaviors and limitations:

1. **The script's default input is the full review-ready dataset**, not the
   27-row calibration sample. It does not automatically create a calibration
   batch.
2. It does not carry `calibration_sample_id` into its output; its output
   columns are explicitly selected from required source and annotation
   columns.
3. The batch contains the full source set for all three annotator IDs. The
   calibration sample and batch are therefore different-size artifacts and
   are not linked by a sample identifier.
4. `annotation_eligibility_status` is defined by script logic. The revised
   codebook treats these flags/statuses as prompts for review, not automatic
   exclusions, but a final researcher decision on eligibility handling is
   still needed.
5. The script validates blank research fields when preparing the file, but it
   does not validate labels after annotators fill them, enforce an approved
   scale, randomize or blind assignments, or compute inter-annotator
   agreement.
6. The script's `eligible_pending_researcher_confirmation` status explicitly
   remains pending researcher confirmation. It should not be interpreted as
   final approval to annotate or include.

The calibration CSV provides a reproducible sample marker but has no
annotator, round, or codebook-version fields. The batch has assignment fields
but no calibration marker. The files do not document whether the sample has
been assigned or annotated.

## 6. Phase 2 completion checklist

| Status | Remaining task | Why needed | Existing evidence | Decision owner | Completion evidence |
|---|---|---|---|---|---|
| In progress | Review the revised definitions and scoring anchors | Scales remain proposed and have unresolved boundaries | Codebook `draft-0.2` | Researcher | Researcher-reviewed version with remaining decisions resolved or explicitly deferred |
| In progress | Finalize missing-data, incomplete-extraction, duplicate, and quality-review policies | Guidance is drafted but needs a final consistent operational decision | Codebook guidance; CSV flags and eligibility statuses | Researcher | Documented policy applied consistently, with flags and source records preserved |
| In progress | Resolve codebook-version metadata mismatch before using the existing batch | Revised codebook is `draft-0.2`; batch and generator default remain `draft-0.1` | Codebook, annotation batch, preparation script | Researcher | Explicit decision and aligned metadata before distribution; no alignment change is made in this report |
| Not started | Confirm actual annotator identities and calibration assignments | Existing IDs are placeholders; sample has no assignment fields | Annotation batch and calibration sample | Researcher | Actual roster and documented assignments |
| Not started | Finalize the 27-article calibration assignment and record the codebook version | Calibration file exists but is not linked to actual annotators or revised codebook version | Calibration sample and codebook | Researcher | Assignment record with sample identity, annotator IDs, round, and codebook version |
| Not started | Conduct independent calibration annotation | No research labels are currently completed | Blank calibration sample/batch fields | Human annotators | Completed independent entries with provenance |
| Not started | Compare disagreements and assess appropriate reliability | No agreement results or disagreement record exist | Completed calibration labels (not yet available) | Researcher, using an appropriate method | Documented disagreement review and reliability assessment |
| Not started | Revise the codebook if calibration identifies ambiguity | Draft anchors may need refinement after real independent use | Codebook and calibration results (not yet available) | Researcher | Versioned changes linked to observed issues and decisions |
| Not started | Begin full annotation of the 759 unique source articles | Batch labels are blank; full annotation has not begun | Annotation batch | Human annotators under researcher direction | Completed annotations using the reviewed codebook and documented data-handling decisions |
| Not started | Decide whether and how E004's missing articles affect the study | E004 has no rows in the inspected Phase 2 data | Calibration sample, annotation batch, expected-event list | Researcher | Documented treatment of E004; no records inferred or fabricated |

## 7. Next Actions

1. Review the revised codebook and resolve any remaining research decisions.
2. Confirm actual annotator identities and calibration assignments.
3. Finalize the calibration sample and record the codebook version.
4. Conduct independent annotation on the calibration sample.
5. Compare annotator disagreements and assess appropriate reliability.
6. Revise the codebook if needed.
7. Begin full annotation only after calibration is complete.

This report documents preparation and review only. No calibration annotation,
full annotation, or reliability assessment has occurred. **Phase 2 is not
complete.**
