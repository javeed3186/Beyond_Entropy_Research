# Attention-Bias Score (ABS) — Final Technical Report (Phase 4 v1, 2026-11-22; name confirmed 2026-11-23)

**Bottom line: Phase 4 v1 delivers a tested, reproducible, modular prototype of four separate ABS components. None is
validated, none generalises across events, and no composite ABS is produced. ABS is NOT ready for research use as a
measurement instrument; it is usable only for clearly labelled exploratory analysis.**

Decisions applied (researcher, 2026-11-22): P4-01 = AI-assisted labels as exploratory targets; components only, no
composite; v0 constructs; 9-event pool. Documents: `reports/phase4/` (initial audit, WP1–WP6, limitations, reproducibility).

## What was developed
| | Status | Key result (CV, cluster-grouped; 95 % CI) | Across events (LOEO) |
|---|---|---|---|
| C1 Sensationalism (TF-IDF LR) | EXPERIMENTAL — NOT VALIDATED | macro-F1 0.327 [0.29, 0.44]; QWK 0.42 [0.32, 0.52]; accuracy 0.566 vs baseline 0.551 | macro-F1 0.25; fails (E008 accuracy 0.31 vs baseline 0.66) |
| C2 Framing intensity (TF-IDF LR) | EXPERIMENTAL — NOT VALIDATED; construct withdrawn in draft-0.5 | macro-F1 0.428 [0.38, 0.47]; QWK 0.54 [0.45, 0.61] | macro-F1 0.21; fails |
| C3a Alignment proxy (TF-IDF / SBERT cosine) | EXPERIMENTAL; **does not track D** | AUC 0.48–0.54, all CIs include 0.5 | — |
| C3b D classifier (TF-IDF LR) | EXPERIMENTAL; **not usable** | accuracy 0.776 < baseline 0.848; QWK 0.25 [0.13, 0.37] | QWK 0 on every event |
| C4 Presentation formatting | EXPERIMENTAL descriptive features; **not engagement** | device count vs S ρ = 0.007 | — |
| Composite ABS | **Not built** (decision; no theory or target; S–F ρ = 0.54) | — | — |

## What was validated
Software behaviour (21/21 tests; byte-identical re-run of 25 outputs; leakage audit: 0 clusters across folds).
**Nothing was validated as a measurement**: there are no human labels for the corpus.

## Main limitations
AI-assisted targets with internal inconsistency; event/topic shortcut learning; rare high categories; withdrawn F
construct; similarity is not alignment, distortion or truth; no engagement data; no untouched test set
(`PHASE4_LIMITATIONS_AND_VALIDITY.md`).

## Can a composite ABS legitimately be produced?
No, not with current evidence: no theory of combination, no defensible target, overlapping S and F, and label-free
components unrelated to the rest. Status: BLOCKED — REQUIRES RESEARCHER DECISION and new evidence.

## Future work required before research use
1. Human labels on the draft-0.5 constructs (Phase 2 calibration and reliability round), then re-train/evaluate
   C1 and C3 against human labels with an untouched, event-held-out test set.
2. Replace C2 with the draft-0.5 F1–F5 framing functions, if F passes its reliability gate.
3. For C3, a supervised headline–body model trained on human D labels (similarity alone is not adequate).
4. Engagement data from a source that records it, if engagement is to be studied.
5. Resolve the ABS name and supervisor approval of the scope (Recovery Research Design §I).
