# Phase 2 annotation protocol draft-0.3: approval evidence (read-only check, 2026-11-22)

| File (reports/Phase2/) | SHA-256 (12) | Modified | Line 4 status |
|---|---|---|---|
| `PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_FOR_APPROVAL.md` | f7bd5eb06926 | 2026-10-25 18:44 | PROPOSED FOR RESEARCHER APPROVAL — NOT YET APPROVED |
| `PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_WORKING_COPY.md` | 305abd7579a7 | 2026-10-25 18:46 | PROPOSED FOR RESEARCHER APPROVAL — NOT YET APPROVED (but adds an "Approval record" section stating approval on 2026-10-25) |
| `PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_WORKING_COPY (1).md` | 305abd7579a7 | 2026-10-25 18:50 | byte-identical duplicate of the above |
| `PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_STATUS_CORRECTED.md` | 3078fb4e13da | 2026-10-25 19:26 | APPROVED AS WORKING PROTOCOL BY RESEARCHER IN CHAT ON 2026-10-25 |

Content comparison (line diff):
- FOR_APPROVAL → WORKING_COPY: 7 changed lines (version label "Proposed" → "Working"; an "Approval record" section added). No change to the rules.
- WORKING_COPY → STATUS_CORRECTED: 6 changed lines (status line corrected to APPROVED; approval-record sentence in the header). No change to the rules.
- The protocol text is therefore the same draft-0.3 text in all four files; the files differ only in status/approval statements.

Approval evidence found:
- Self-statement inside `..._APPROVED_STATUS_CORRECTED.md` lines 4 and 8 ("approved … in the project conversation on 2026-10-25").
- Decision ledger PRIOR-05: "Approved as working protocol in chat on 2026-10-25 (as recorded in the STATUS_CORRECTED file; the chat itself is not in the repository)".
- `phase2_v1/04_codebook/CODEBOOK_CHANGE_HISTORY.md`: draft-0.3 "Approved as working protocol by the researcher in chat … the two WORKING_COPY files contradict themselves".
- Timestamp evidence: all four files exist, byte-identical to the working tree, in git commit `09ed203` (2026-11-01 11:55 +0530, ref `refs/agents/ac5ad7c5-…/checkpoints/turn/*`, an agent checkpoint, not a branch). `reports/Phase2/` is git-ignored (`.gitignore` line 22), so there is no earlier commit history.

**Conclusion: APPROVED VERSION NOT VERIFIED (independently).** The approved content is identifiable (the draft-0.3 text, identical across the four files), and the approval is researcher-recorded in `..._APPROVED_STATUS_CORRECTED.md` and ledger PRIOR-05, but the approval itself (the chat) is not in the repository and cannot be independently verified. The two WORKING_COPY files are internally contradictory. Draft-0.3 is superseded for Phase 2 v1 by codebook draft-0.5.
