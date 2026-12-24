# Phase 4 — Limitations and Validity

1. **No human ground truth.** Every supervised target is a v0 AI-assisted, researcher-approved label (RB-04;
   P4-01 exploratory). Metrics measure agreement with those labels, not with the constructs.
2. **Label inconsistency.** Identical texts received different AI-assisted labels (S: 4 input groups, F: 6, D: 3,
   e.g. 13 identical copies labelled S = 0, 1 and 2). These were excluded, not resolved.
3. **No event generalisation.** Leave-one-event-out performance falls to near or below the majority baseline for
   C1, C2 and the C3 classifier (D: QWK 0 on every held-out event). Within-pool scores partly reflect event/topic.
4. **Rare categories.** S 3–4 (11 units), F 4 (9), D 3–4 (4): never predicted correctly.
5. **Construct mismatch.** v0 F ("framing intensity") is withdrawn in codebook draft-0.5; v0 D is on 0–4 while
   draft-0.5 uses 0–2. Results do not transfer to the draft-0.5 constructs.
6. **Similarity ≠ distortion ≠ truth.** The C3 lexical and SBERT similarity proxies show no association with D
   (AUC CIs include 0.5). Similarity must not be reported as misalignment or factual accuracy.
7. **No engagement data.** C4 measures surface presentation only; most devices are rare in this mainstream-news
   corpus, all-caps counts include acronyms, and the device count is unrelated to S.
8. **No composite.** No theory, no target, overlapping components (S–F ρ = 0.54).
9. **No untouched test set.** Hyperparameters were fixed a priori to avoid test reuse, but all estimates are CV
   estimates on 9 events of one corpus (online news, GDELT, 2025–2026 events).
10. **Earlier Phase 4 work:** S eligibility rules were set after an error review (4 of 6 removals were model
    errors), and the training code for the 19 Nov models is missing from the repository; those results are not
    reproducible from the repository and are not used here.
11. Naming: resolved 2026-11-23 — **Attention-Bias Score (ABS)** (ledger P4-NAME-01).
12. **No human reference at scale.** The only available human annotation is A3's Calibration Round 1 return
    (40 units, draft-0.5 scales, provenance unverified; the A4 return is compromised — ledger CAL1-A4-01).
