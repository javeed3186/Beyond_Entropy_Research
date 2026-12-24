# ABS Human-Validation Protocol — v1 (prepared 2026-11-23; NOT EXECUTED)

**Status: prepared, not executed.** No valid independent human labels exist: Phase 2b is blocked (ledger CAL1-A4-01,
CAL1-A4-02).
- The harness `scripts/phase4_abs/validate_against_human.py` implements §4–§7. It is tested on synthetic data only and
  refuses non-qualifying data.
- Items marked **[SUPERVISOR]** or **[METHOD]** need a decision before execution, and that decision must be recorded
  in the ledger before any human label is linked to ABS outputs.
- Once the decisions are recorded, this protocol is frozen and hashed (as was done for the Phase 6 plan).

## 1. Objective
To estimate how far each existing ABS v1 output agrees with, and is associated with, independent human judgements of
the construct it is meant to indicate.

The objective is to evaluate the prototype **as it is**: no refitting, recalibration or re-thresholding. Retraining on
human labels is a separate, later study (§9).

## 2. Constructs and human reference variables
Codebook draft-0.5, frozen version, from the Phase 2 reliability round:

| ABS output | Intended construct | Human reference | Scale note |
|---|---|---|---|
| `S_oof` (C1) | sensationalism | `S_body` (0–4), secondary `S_head` (0–2) | v0 0–4 and draft-0.5 0–4 are **different codebook versions**: association only, no exact agreement |
| `D_oof` (C3b) | headline–body misalignment | `D` (0–2) | different scales: association and discrimination only |
| `cos_headline_lead`, `sbert_cos_headline_lead` (C3a) | alignment (inverse) | `D` | similarity vs misalignment: discrimination of D > 0 |
| `headline_device_count` (C4) | headline presentation devices | `S_head` | count vs ordinal |
| `F_oof` (C2) | framing intensity (v0) | **none**: draft-0.5 F1–F5 are different constructs | **not validatable** (reported as such) |

## 3. Sample and item matching
- **Units:** the **random** reliability sample of the Phase 2 RELIABILITY round, fully crossed (every annotator
  scores every unit). Enriched units are analysed separately (protocol draft-0.5 §5a).
- **Matching:** each unit's `representative_record_id` maps to exactly one Phase 4 input group (gate G5).
- **ABS values:** supervised ABS values are **out-of-fold** predictions only. They come from models trained on folds
  that do not contain that unit's content cluster.
- **Exclusions, fixed in advance:**
  - units without a Phase 4 output (label-conflict groups excluded in Phase 4);
  - units where a construct is blank for all annotators (insufficient evidence). These are reported, not imputed.
- **Not eligible:** calibration and training units, because they served codebook development (gate G2).
- **[METHOD] Sample size:** the reliability-round size is set by protocol draft-0.5 §6.
  - With n = 150 random units, a Spearman ρ of 0.30 has an approximate 95 % CI half-width of about ±0.15. This
    ignores clustering, so the real interval is wider.
  - Whether this precision is adequate for validation is a decision to be recorded.

## 4. Gates (data-quality and eligibility; the harness refuses on failure)
| Gate | Requirement |
|---|---|
| G1 | every row has `annotation_provenance = INDEPENDENT_HUMAN_BLIND` and `ai_tools_used = NONE`; pending-declaration data are refused |
| G2 | round = RELIABILITY |
| G3 | rule A2 passed for the construct in the reliability record of the same data (α ≥ 0.800 and CI lower bound ≥ 0.667); the record is not provisional |
| G4 | ≥ 2 independent annotators per unit |
| G5 | one-to-one unit ↔ input-group mapping |

**Blinding.**
- Annotators never see ABS outputs or AI labels; this is already required by the Phase 2 protocol.
- The analyst links ABS outputs only after the human data are frozen (hash recorded).
- No ABS-informed adjudication is allowed.

## 5. Primary analyses (pre-specified)
| ID | Question | Statistic | Uncertainty |
|---|---|---|---|
| **P1** | Does C1 rank articles as humans rank body sensationalism? | Spearman ρ(`S_oof`, mean human `S_body`) | 95 % percentile CI, content-cluster bootstrap (1,000, seed 20261122) |
| **P2** | Does C3b discriminate human-judged misalignment? | AUC of `D_oof` for mean human D > 0 | same |

**Human reference:** the per-unit mean of the annotators' **pre-adjudication** scores. It is not ground truth: it is
the average of reliable but fallible human judgements.

**Ceiling:** report the mean pairwise human–human Spearman ρ on the same units. ABS–human association cannot be
expected to exceed it.

**Multiplicity:** two primary analyses. Each is judged by its own pre-specified criterion (§7); no p-value-based
claims are made.

## 6. Secondary analyses
- **6.1 Other criterion associations:**
  - S1: `S_oof` vs `S_head`;
  - S2: Spearman `D_oof` vs D;
  - S3 and S4: AUC of (1 − cosine) for D > 0;
  - S5: device count vs `S_head`.
- **6.2 Agreement (only if a [METHOD] mapping between scales is decided in advance):** quadratic-weighted κ and exact
  agreement. Without such a mapping, **agreement is not computed**; association is not agreement.
- **6.3 Discriminant checks:**
  - ρ of each ABS output with body length (`n_words`) on the validation units, compared with its ρ with the human
    reference;
  - event η²_H of the ABS output vs of the human reference.

  An output that tracks length or event more than it tracks the human construct fails discriminant validity.
- **6.4 Score distributions:** predicted vs human class distributions; classes never predicted.
- **6.5 Error analysis:** discrepancy by human class, by event, by length tertile and by syndication, with every
  unit listed. Cases are not cherry-picked.
- **6.6 Sensitivity:**
  - adjudicated labels instead of means;
  - one record per content cluster;
  - excluding units with quote-affected S scores;
  - excluding very short bodies (< 100 words).

## 7. Acceptance criteria — **[SUPERVISOR] proposed, not yet approved**
These are proposed so that results cannot be judged after the fact. They were chosen for interpretability, not
because they are likely to be met.

| Level | P1 (Spearman) | P2 (AUC) |
|---|---|---|
| No evidence of criterion association | CI includes 0 | CI includes 0.5 |
| Weak association | CI lower > 0 and ρ < 0.30 | CI lower > 0.5 and AUC < 0.70 |
| Usable for exploratory research | ρ ≥ 0.30 with CI lower > 0, **and** passes §6.3 | AUC ≥ 0.70 with CI lower > 0.5, **and** passes §6.3 |
| Usable as a measurement instrument | not decidable from this study alone (needs new events, §8) | same |

## 8. Interpretation rules
| Analysis | Can conclude | Cannot conclude |
|---|---|---|
| Agreement (κ, exact) | whether ABS and humans give the same scores on a shared scale | anything, if the scales were not mapped in advance |
| Correlation (ρ) | whether ABS ranks units similarly to humans | that the scores are equal; that ABS measures the construct |
| Predictive performance (AUC, F1) | how well ABS separates human-defined classes on these units | that it generalises to new events or outlets |
| Criterion validity | association with a human criterion measure of the same construct | construct validity on its own |
| Discriminant validity | whether ABS tracks the construct more than length, event or outlet | the absence of all other confounds |
| Construct validity | needs converging evidence: criterion **plus** discriminant **plus** generalisation across events **plus** theory | a single coefficient never establishes it |

Additional rules:
- All validation units come from the 9 pilot events, and the models were trained on the same events (on other
  folds). A positive result is therefore **within-event-pool** evidence only.
- Generalisation needs units from events that were never used for training.
- Results apply to the frozen codebook version and to these annotators.

## 9. Out of scope
- Retraining any component on human labels.
- Redesigning C3b to model headline–body relations.
- Removing or adding features.
- Any composite ABS.

Each of these needs a new specification, frozen before analysis, with untouched event-held-out test data.

## 10. Limitations
- Scale and version mismatch (v0 vs draft-0.5).
- Small reliability sample.
- Two or three annotators; the human mean is not ground truth.
- Clustered units.
- Every validation unit belongs to the training event pool.
- C2 cannot be validated with the draft-0.5 codebook.
