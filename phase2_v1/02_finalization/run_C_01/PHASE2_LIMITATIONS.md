# Phase 2 Limitations

Ordered by how much each limits the claims Phase 2 can support.

1. **No independent human annotation.** All 759 S/F/D labels are AI-assisted: 389 unvalidated carried-forward
   drafts, 352 batch-accepted proposals with keyword-scan rationales, and 18 pending. None is a human
   judgement (Run B A01–A04).
2. **No reliability evidence.** Independent inter-annotator reliability is not established. No valid data
   exist from which to estimate it (Run B calibration audit).
3. **Labels are internally inconsistent.** Identical texts received different labels in 8 of 31
   exact-duplicate clusters (171 records), 6 of them with identical input. The cause cannot be determined
   (Run B A08–A10b).
4. **The constructs are not yet sound.** S is truth-dependent in the codebook used; F rests on an unresolved
   recurrence rule; D's thresholds are unresolved. Draft-0.4 proposes fixes but is not approved or tested.
5. **Process did not follow the protocol.** Approval was batch-level; 407 unapproved labels are presented as
   final; semantic review was never completed; codebook versions are inconsistent (Run B A02–A07).
6. **Researcher non-blindness.** The researcher has seen the AI labels for every pilot record and cannot serve
   as a blind annotator on them.
7. **Pilot corpus.** Nine non-randomly chosen pilot events (the event-selection framework treats them as
   feasibility cases); E004 has no data; E003 (6 records), E007 (11) and E010 (14) are very small; strong
   source skew. Findings cannot generalize to unseen events.
8. **Canonical units are proposals.** 97 units (141 records) await researcher review. The threshold (content
   containment ≥ 0.50), the boilerplate rule and the short-text cut-off (150 tokens) come from one corpus and
   one reviewer's 59 judgements, and are not validated. Length ratio is diagnostic only, so some excerpts or
   quotations may be merged until reviewed.
9. **Text-quality problems remain.** 49 flagged clusters (short texts, live blogs, paywalls, contaminated
   extractions such as laist 459–461, corrupted texts), and 28 records with doubtful event relevance, await
   decisions.
10. **v0 eligibility is AI-assisted** and was re-examined only through the event-relevance packet.
11. **Label distributions are skewed.** D is 0 for 87.6% of included records; S ≥ 3 occurs 11 times. Even
    with human labels, rare categories will need targeted sampling.
12. **Calibration history is weak.** The calibration labels are AI-confirmed or non-blind; one is
    reconstructed; one (record 559) was scored from the live web page; the confirmed calibration labels
    were not carried into the final dataset.
13. **Sampling sizes are placeholders.** No sample-size calculation exists yet; it requires calibration data.
14. **Methodological weaknesses found during recovery.** Round-1 pair judgements were made from AI
    summaries; the round-2 notes contain factual errors about paywall pages; review packets other than the
    pair review are only partly blind.
