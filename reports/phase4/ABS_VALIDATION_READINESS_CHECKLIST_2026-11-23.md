# ABS Human-Validation Readiness Checklist (2026-11-23)

**Trigger for starting validation.** Validation starts only when all of the following hold:
- items H1–H5 are VERIFIED;
- decisions M1–M3 and S1–S2 are recorded in the ledger;
- the protocol is frozen and hashed (R6).

Then run `validate_against_human.py`. It enforces gates G1–G5 itself.

Status labels: AVAILABLE-VERIFIED / AVAILABLE / MISSING / WAITING ON HUMAN ANNOTATION / REQUIRES METHODOLOGICAL DECISION
/ REQUIRES SUPERVISOR DECISION.

## A. ABS side (ready)
| # | Item | Status | Evidence |
|---|---|---|---|
| R1 | Frozen ABS v1 outputs (out-of-fold predictions, C3a, C4) for every input group | AVAILABLE-VERIFIED | `run_20261122b`; rerun 2026-11-23 identical |
| R2 | Unit mapping (record → input group, unique) | AVAILABLE-VERIFIED | test `test_real_abs_table_builds` |
| R3 | Validation harness with refusal gates G1–G5 | AVAILABLE-VERIFIED (synthetic tests only) | `scripts/phase4_abs/validate_against_human.py`; 10 / 10 tests |
| R4 | Harness accepts the Phase 2 long format and `ROUND_ANALYSIS.json` without redesign | AVAILABLE-VERIFIED | the same column names as `p2common_draft05.LONG_COLUMNS`; the reliability record's `alpha` entries (construct, alpha, ci95_lo) are read as `round_analysis_draft05.py` writes them; a record with `provisional = true` (as the existing Calibration Round 1 record is) is refused by gate G3 (unit-tested) |
| R5 | Validation protocol | AVAILABLE (v1, not frozen) | `ABS_HUMAN_VALIDATION_PROTOCOL_v1.md` |
| R6 | Protocol frozen and hashed, with a ledger entry | MISSING (after M1–M3, S1–S2) | — |

## B. Human side (blocked)
| # | Item | Status | Blocker |
|---|---|---|---|
| H1 | Independent Calibration Round 1 A4 return | **WAITING ON HUMAN ANNOTATION** | every available A4 file contradicts independence (CAL1-A4-02) |
| H2 | Calibration passed; codebook draft-0.5 (or later) frozen | WAITING ON HUMAN ANNOTATION | depends on H1 (protocol draft-0.5 §5–§7) |
| H3 | Reliability round: ≥ 2 external annotators, fully crossed, random sample, verified self-declarations | WAITING ON HUMAN ANNOTATION | depends on H2; sample size set by protocol §6 |
| H4 | Rule A2 passed for S_body and D (and S_head for the secondary analyses) | WAITING ON HUMAN ANNOTATION | depends on H3 |
| H5 | Human data frozen (hash recorded) before linking to ABS | MISSING | depends on H3 |

## C. Decisions
| # | Decision | Type | Note |
|---|---|---|---|
| M1 | Is association-only validation of v0-trained outputs against draft-0.5 labels acceptable, or must validation wait for models retrained on human labels? | REQUIRES METHODOLOGICAL DECISION | protocol §2, §9 |
| M2 | Is there a scale mapping for agreement (v0 0–4 ↔ draft-0.5), or no agreement analysis at all? | REQUIRES METHODOLOGICAL DECISION | protocol §6.2; default: no agreement analysis |
| M3 | Precision target or sample size for validation | REQUIRES METHODOLOGICAL DECISION | protocol §3 |
| S1 | Acceptance criteria (protocol §7) | REQUIRES SUPERVISOR DECISION | currently proposed |
| S2 | Is held-out-event evidence (new events) required before any "measurement" claim? | REQUIRES SUPERVISOR DECISION | protocol §8 |

## D. Not changed in anticipation of human results
No ABS score, threshold, feature or model was altered. Any change after human results are seen requires a new frozen
specification (protocol §9).
