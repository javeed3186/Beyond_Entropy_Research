# Final Validation Report — Stage 1 Pilot Reliability Packet

Validation of the **actual generated files**, performed independently of the build script by re-reading the workbooks, the key, the Phase 2 dataset, the Phase 4 text source, the calibration file and the Run A units.

| Check | Result | Detail |
|---|---|---|
| the 4 generated files exist and are non-empty | PASS |  |
| folder contains only the requested files (before this report) | PASS |  |
| A1 and A2 have exactly the requested columns | PASS |  |
| A1 and A2 identical cell-by-cell (content and order) | PASS |  |
| 40 items, IDs I01-I40 in order | PASS |  |
| rating fields S_head, S_body, D, evidence, notes, minutes blank | PASS |  |
| workbooks contain only the Items sheet | PASS |  |
| key: 40 rows; item IDs match packets | PASS |  |
| key columns as requested | PASS |  |
| item order matches the approved final checkpoint | PASS |  |
| strata: 30 random, 5 enrich_S, 5 enrich_D | PASS |  |
| 40 unique clusters | PASS |  |
| no two items share a Run A unit | PASS |  |
| no calibration record | PASS |  |
| all items eligible in Phase 3 | PASS |  |
| all nine events represented | PASS |  |
| key events and AI scores equal the source dataset | PASS |  |
| enrichment criteria hold (key only) | PASS |  |
| dropped records 267 and 487 absent; replacements 290 and 467 present in the random group | PASS |  |
| every body identical to the Phase 4 text source (unmodified) | PASS |  |
| every headline identical to the source title (masking rule changed none) | PASS |  |
| no URL, event ID, cluster ID or AI-score field in the packets | PASS |  |
| build log records seed, both replacements, calibration-copy clusters, masking rule and blinding statement | PASS |  |
| build log shows all 19 pre-generation checks passing | PASS |  |
| script saved under scripts/ | PASS |  |
| git HEAD unchanged; tracked changes unchanged; nothing staged | PASS |  |
| only new entries: stage1_pilot_reliability/ and the build script | PASS |  |
| Phase 2 source dataset unchanged | PASS |  |

**28 of 28 checks passed.**

## Files

| File | SHA-256 |
|---|---|
| `stage1_pilot_reliability/annotation_packet_A1.xlsx` | `3697d200012e8b8149bd87790d5971c1d3f326e01e8f126cde735ed068c781ab` |
| `stage1_pilot_reliability/annotation_packet_A2.xlsx` | `3697d200012e8b8149bd87790d5971c1d3f326e01e8f126cde735ed068c781ab` |
| `stage1_pilot_reliability/PRIVATE_key_do_not_share.csv` | `2b02ebdd991f3377383d18adc89036887140e945b704ca3fcb7c8496bfce0506` |
| `stage1_pilot_reliability/packet_build_log.md` | `62b28481b664545f2ad079fa0cd70e4bce68b00bf27c85c41827f3dd16f4d1f7` |

Build script: `scripts/build_stage1_pilot_packet.py` (SHA-256 `f55646d10544c98c258647314a0651c2aecf98165ca13eaeb022064d52f98b82`)

## Composition

- Items per event: {'E001': 4, 'E002': 12, 'E003': 1, 'E005': 1, 'E006': 5, 'E007': 1, 'E008': 9, 'E009': 6, 'E010': 1}
- Strata: {'random': 30, 'enrich_D': 5, 'enrich_S': 5}
- Replacements: record 267 -> 290 (E002; shared Run A unit with record 12); record 487 -> 467 (E006; not an article-level item; record 487 flagged for event-relevance review).

## Blinding

Blinded to AI scores and to record, event, cluster and URL identifiers. **Partially masked** for outlet identity: no headline was changed under the masking rule, and the bodies of I01, I04, I05, I12, I17, I21, I22, I23, I24, I27, I32, I38 still name their outlet (unmodified).

## Known item characteristics (kept by researcher decision)

- I01: live blog (2,825 words). I34: short text (127 words). Annotators use the notes / blank-rating rule where needed.
- The packet uses the proposed draft-0.4 fields (S_head, S_body, D); the codebook is not yet approved.

## Reminders

- `PRIVATE_key_do_not_share.csv` must not be given to annotators.
- The two annotators must work independently and without AI tools.
- The AI scores in the key are unvalidated AI-assisted labels (Run B) and are not a reference standard.
