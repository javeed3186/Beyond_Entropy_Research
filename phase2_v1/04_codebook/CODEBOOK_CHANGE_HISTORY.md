# Codebook Change History

| Version | Date | Status | File |
|---|---|---|---|
| draft-0.1 | — | No text exists (referenced in metadata only; Run B codebook audit) | — |
| draft-0.2 | before 2026-10-25 | Draft | `PHASE2_ANNOTATION_CODEBOOK_DRAFT.md` (repository root) |
| draft-0.3 | 2026-10-25 | Approved as working protocol by the researcher in chat (recorded in the STATUS_CORRECTED file; the two WORKING_COPY files contradict themselves) | `reports/Phase2/PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_STATUS_CORRECTED.md` |
| draft-0.4 | 2026-11-21 | Proposed (Run C); used for the Stage 1 pilot fields S_head, S_body, D | `phase2_v1/02_finalization/run_C_01/CODEBOOK_v0.4_PROPOSED.md` |
| **draft-0.5** | **2026-11-21** | **Decision points decided; not calibrated; not frozen** | `phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` |

Earlier files are kept unchanged.

## draft-0.4 → draft-0.5

| Change | Decision | Notes |
|---|---|---|
| F defined as F1–F4 framing functions + F5 one-sidedness, outlet voice, secondary; drop rule | DP-F1 | Replaces draft-0.3 "framing intensity 0–4". Phase 3/4 F results rest on AI labels of the old construct. |
| S split into S_head (0–2) and S_body (0–4); no composite; S_head anchors written | DP-S1 | Replaces draft-0.3 "consider headline and body together". |
| Quoted-language rule: foregrounded/adopted; distancing defined; one definition for S and F; `quote_affected` flag; fallback rule | DP-S2 | draft-0.3 had no quotation rule. |
| D on 3 levels; collapse rule; draft-0.4 historical mapping withdrawn and replaced by a descriptive mapping with old level 3 unmapped | DP-D1 | Old AI D labels are never converted. |
| Evidence spans required for D ≥ 1, S_body ≥ 2, S_head = 2, F2–F4 present; F1/F5 rationale only; per-construct field | DP-E1 | draft-0.4 required spans for S_head ≥ 1 and any F function. |
| Representative copy = most complete text-quality-accepted copy (longest body after boilerplate/paywall removal), lowest ID on ties; branding removed before variants; committed separate headline-variation sub-study | DP-U1 | draft-0.4 / Run A used the lowest included record_id. |
| Anchors only from designated training/calibration units; 40 pilot units excluded from reliability and final validation | DP-C1 | The provisional Run A allocation places 24 pilot units in RELIABILITY/FINAL_VALIDATION; to be corrected when the frame is finalised. |
| Reliability rule A2 (point α ≥ 0.800 and CI lower bound ≥ 0.667); F drop rule; quotation fallback trigger; D collapse N by simulation (provisional 20) | DP-A1 | Chosen after the pilot results were seen, from reference levels documented before the pilot. The research design's G1 wording (CI lower bound ≥ α_min) and G7 ("fixed before the pilot results are seen") are therefore not met as written; this deviation is recorded here. |
| Headline/body boundary defined (standfirst belongs to the body) | Wording | Needed to apply S_head/S_body; documented transparently. |
| Template: `quote_affected` column added; `codebook_version` = draft-0.5 | Implementation | New template file; draft-0.4 template kept. |

## Later amendments to draft-0.5 documents (no change to the codebook rules)

| Date | Document | Change | Decision |
|---|---|---|---|
| 2026-11-21 | `CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md` | §5a added: rule for rare-category enrichment using AI-assisted labels as candidate suggestions only | RB-04 |
| 2026-11-21 | `PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` | Part B §2: clarification DP-U1a — completeness of the representative copy is measured on the written article; appended different-format material (e.g. broadcast transcripts) does not count; texts are not edited. Corpus scan: affects records 112 and 245 only (Flights unit representative becomes 111 under the rule as written; researcher chose the universal rule over a one-off choice of 115). | DP-U1a |
| 2026-11-22 | `PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md` Part B §2 | DP-U1 operationalised by the written universal clutter list P1–P6 (R2) for choosing representatives; texts are not edited (`phase2_v1/06_run_A_amendments/FINALISATION_v1_RULES_AND_DECISIONS.md`) | AMR-RULE-01 / D-01 |
| 2026-11-22 | Part A §9 / protocol §3 | Clarification: Part A §9 describes the long format produced by script from the protocol §3 workbook; annotators see item IDs only | D-07 (CB-SPEC-01) |
| 2026-11-22 | Protocol §3 workbook | `insufficient_evidence_codes` entered as `construct=CODE; …`; per-construct evidence fields retained | D-08 (CB-SPEC-02) |
| 2026-11-22 | Protocol §2 | Outlet names in source text kept verbatim and listed confidentially; annotators told to ignore the publisher; pre-specified descriptive sensitivity analysis (with vs without mention) | A1 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §2 | Outlet branding suffix stripped from the shown headline (Part B §2 definition) | A2 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §3 / annotator instructions | `rationale` entered as one labelled sentence per required construct (`D: …; S_body: …`); a missing label is a missing rationale; no change to Part A rules | C01 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §3 / annotator instructions | `quote_affected` stays empty when S_head or S_body is blank with a code; no change to Part A rules | C04 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §10 / intake checklist | NOT_ACCEPTED returns corrected by the annotator in flagged cells only; original preserved and hashed; correction logged as a new version | C03 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §10 / annotator instructions | Returns must be `.xlsx` | D2 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §10 / intake checklist | Saving program and timestamps recorded as descriptive provenance evidence only; person-name fields not recorded | D3 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §5.1 / calibration procedure | Round 1 uses all 40 CALIBRATION units; later rounds 20 fresh units each by a pre-specified event-apportioned rank_key rule, excluding pilot units; researcher-only pilot list always passed to the builder | E1, C17 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §5.5 / calibration procedure | No researcher-scored real anchors before round 1; later anchors only from discussed and agreed disagreement cases | E3 (researcher decision 2026-11-22, after AI recommendation) |
| 2026-11-22 | Protocol §8 / coordinator doc 03 | α tool changed to `scripts/phase2_draft05/tools/alpha_draft05.py`; old script kept as history | F1 (researcher decision 2026-11-22, after AI recommendation) |
