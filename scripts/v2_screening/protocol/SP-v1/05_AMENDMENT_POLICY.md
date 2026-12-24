# SP-v1 — Freeze, Decision-Change and Amendment Policy (D-G)

**Status: DRAFT. The freeze is NOT executed.**

## 1. What is frozen together (the SP-v1 bundle)

| File | Content |
|---|---|
| `01_RELEVANCE_CRITERIA.md` | criteria and decision hierarchy; article-status, pre-event, roundup, ambiguity and propagation rules |
| `02_EVENT_SCOPE_CARDS.md` | the 10 scope cards |
| `03_REASON_CODES.csv` | the reason codes |
| `04_SCREENING_GUIDE.md` | the researcher-facing screening guide |
| `05_AMENDMENT_POLICY.md` | this policy |
| `06_DECISION_LOG.md` | the decision log |
| `07_WORKED_EXAMPLES.json` | machine-checked synthetic examples of the code mapping |

**Codebook:** the codebook version in force (`phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md`) is
recorded by reference only. It governs Phase 2 annotation, not screening, and is not changed by SP-v1.

**Implementation that must match the bundle** (checked by tests):
- `scripts/v2_screening/screening_workflow.py` `REASON_CODES`;
- `scripts/v2_data/v2_schema.py` `REASON_CODES`.

## 2. Freeze procedure (to be run only after the researcher's approval)
1. The researcher reviews every file, resolves the [VERIFY] items on the scope cards and records approval in
   `06_DECISION_LOG.md`.
2. Run `python -I -B scripts/v2_screening/protocol/build_sp_manifest.py --freeze`. This writes `MANIFEST.json` with
   status `FROZEN`, the date and the SHA-256 of every file.
3. Change `PROTOCOL_VERSION` in `screening_workflow.py` from `SP-v1-DRAFT` to `SP-v1`. Every exported decision then
   carries the version.
4. Commit the bundle to git. This needs the researcher's explicit permission at that time.

## 3. After the freeze
- **No file in the bundle changes** without a documented amendment.
- **An amendment** creates `SP-v1.1`, `SP-v1.2` and so on as a new folder; the old bundle is kept. It records:
  - the reason;
  - the exact change;
  - the date;
  - the approver;
  - how many decisions were made under the previous version;
  - whether those are re-screened. The default is no; decisions are reported by version.
- **Non-substantive clarifications** (typos, formatting) are also logged as amendments, marked "non-substantive".
- **A substantive amendment is justified by** a recurring case the rules do not cover, for example a growing
  `UNCERTAIN` pattern. It is never justified by yield, by sample targets, or by the intra-rater re-screen result
  alone.

## 4. Decision changes during screening
- **How a decision changes:** only through the tool, which appends a superseding audit row with the previous decision
  and a note. History is never edited.
- **Revisiting `UNCERTAIN` items** in a later session is part of the procedure (guide §8). It is not an amendment.
- **Re-screen consistency check:** first decisions stand as the analysis decisions (re-screen design W-6).
