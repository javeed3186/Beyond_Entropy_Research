# Phase 1 Closure: Data-Quality Actions and Shortest Path (2026-11-24)

**Purpose:** turn the post-fallback QC findings into actions, and nothing more. No state was changed in producing this
document.

**Record list:** `PHASE1_CLOSURE_TREATMENT_LIST.csv` (this folder). It holds 72 records needing treatment plus 52
short texts for a quick manual pass. It was built read-only from the collection tables.

**Population at stake:** 4,082 articles that passed automated QC and await relevance screening (post-fallback QC report
§C).

**Action-status vocabulary:**
- **AUTO** = auto-resolvable under existing rules;
- **DECISION** = researcher decision required;
- **MANUAL** = manual review required;
- **NONE** = no action required.

**Rules relied on:**
- **Approved:** the T3 acquisition workflow §4.5 (archive fallback "only after a publisher 403/406/429/5xx/network
  error, **or a soft block (HTTP 200 but no article text, without a paywall)**"), and the researcher's Internet Archive
  authorisation (technical failures only; no paywall or robots circumvention).
- **Documented in the QC protocol** (not itself approved for execution):
  - TX-2: short items are *not* excluded automatically;
  - TX-5: BODY_MISMATCH by human check;
  - TX-3: truncation flag [B];
  - TX-6: UNREADABLE (threshold [C], not set).

---

## Critical findings (they affect what enters screening)

### 1. Soft-block pages recorded as article text: 65 records
- **What they are:** script walls (54), bot or access checks (5), navigation-only extraction (6), across 8 events
  (E003 has 49). The publisher returned HTTP 200 but no article text. The extractor captured the wall or menu.
- **Existing rule:** the approved T3 §4.5 defines exactly this case as a soft block (technical failure, eligible for the
  archive fallback). The only missing piece is *detection*: the collector's EMPTY rule caught empty pages, not wall or
  menu text.
- **Status: DECISION.** Confirm two things:
  - (a) these 65 are soft blocks (the detection patterns are listed in the CSV);
  - (b) treatment: either the **restricted archive fallback** under the existing rules (at most 65 Wayback requests,
    same rate limits, same capture window); or **close as TEXT_FAILED** without archive requests.
- **Blocks closure: yes.** Otherwise 65 non-articles enter the screening population as articles.

### 2. "Contact us for full story" teasers: 3 records
- **What they are:** subscription teasers (for example "Please email … for full details").
- **Existing rule:** QC protocol §7: TEXT_PARTIAL (teaser) means the headline is usable and the body is not; never
  sent to the archive. This is the same treatment already applied to 29 teasers.
- **Status: AUTO**, a superseding QC row with reason TEXT_PARTIAL_TEASER, logged.
- **Blocks closure:** yes, but trivial.

### 3. Body mismatch (wrong story served): 4 records
- **What they are:** one unrelated story (a Pacific security pact) served under 4 URLs filed under E002 and E003.
- **Existing rule:** TX-5 → BODY_MISMATCH, by human check.
- **Status: MANUAL.** A 2-minute check, then a superseding row with reason BODY_MISMATCH.
- **Blocks closure:** no. If skipped, the screener would reject them as off-event, though under a less precise code.

## Noncritical findings (do not block)

### 4. Very short texts (under 50 words), not covered above: 52 records
- **What they are:** genuine short briefs, short video captions that the URL-path video rule missed, and a few junk
  pages (one reads "Test Test").
- **Existing rule:** TX-2 says no automatic exclusion.
- **Status: MANUAL** (optional, about 10 minutes). Mark obvious non-articles NOT_AN_ARTICLE; leave everything else for
  screening.
- **Blocks closure:** no. Without the pass, junk reaches the screener, who can only reject it with a relevance code.

### 5. Page headline differs from the discovery title: 151 records
- **Status: NONE.** Sites routinely append outlet names or update headlines. Screening uses the page headline and text;
  real wrong-page cases surface as Finding 3.

### 6. Paywall marker on pages with 150 words or more: 225 records
- **Status: NONE** for closure. Markers were shown to be noisy (T3: false flags on complete texts), and texts of 150
  words or more are usable. Record as a limitation; the TX-3 truncation check remains [B] (provisional).

### 7. Encoding artefacts: 19 records
- **Status: NONE.** The texts remain readable. TX-6 has no threshold set, so there is nothing to apply.

### 8. One archive capture dated a day before the recorded publication date (`A38c0a7462449ee53`)
- **Status: NONE.** It is within the approved "on or before pubdate + 2 days" rule. Noted in the report.

### 9. Near-duplicate and syndication grouping not yet run
- **Status: DECISION** (freeze τ_low/τ_high once, via the documented decile review). Exact-body clusters already exist
  (110 clusters, 397 articles).
- **Blocks closure: yes** (the frame unit is the syndication group). It does not block the *start* of screening if
  screening is per article or per exact-body cluster (workload decision W-4).

---

## Consolidated action table
| Issue | Number of records | Recommended action | Existing rule sufficient? | Researcher decision required? | Blocks Phase 1 closure? |
|---|---:|---|---|---|---|
| 1. Soft-block pages (script wall 54, bot check 5, navigation-only 6) | 65 | confirm as soft blocks; then archive fallback (≤ 65 requests) **or** close TEXT_FAILED | treatment yes (T3 §4.5); detection no | **yes** (confirm detection + choose treatment) | **yes** (critical) |
| 2. Contact-for-full teasers | 3 | supersede → TEXT_PARTIAL_TEASER | yes (QC §7, as for the 29 existing teasers) | no | yes (trivial) |
| 3. Body mismatch | 4 | human check → BODY_MISMATCH | yes (TX-5) | no (manual check only) | no |
| 4. Short (< 50 words), other | 52 | optional quick pass; obvious non-articles → NOT_AN_ARTICLE | partly (TX-2 forbids automatic exclusion) | no | no |
| 5. Headline ≠ discovery title | 151 | none | — | no | no |
| 6. Paywall marker, ≥ 150 words | 225 | none; record as a limitation | — | no | no |
| 7. Encoding artefacts | 19 | none | — | no | no |
| 8. Capture one day before pubdate | 1 | none | yes | no | no |
| 9. Near-duplicate / syndication grouping | all with text | freeze τ via decile review; build groups | procedure documented (unapproved) | **yes** (τ values) | **yes** |

**Critical blockers:** Issues 1 and 9. **Trivial but required:** Issue 2. **Everything else:** noncritical
imperfections (record as limitations).

---

## Shortest defensible path to Phase 1 completion
1. **Researcher decides Issue 1:** confirm the 65 soft blocks, and choose archive fallback or close as failed.
2. **Apply the data-quality actions** (one logged batch of superseding QC rows; append-only):
   - 65 soft blocks per the decision (plus, if chosen, the bounded archive fallback and QC on any recovered text);
   - 3 teasers → TEXT_PARTIAL_TEASER;
   - 4 body mismatches after the 2-minute check;
   - optionally, obvious non-articles among the 52 short texts.

   Then a checkpoint, and the full-registry QC re-run.
3. **Researcher decides the screening criteria D-A…D-G** (criteria decision audit), and freezes REL table v1.
4. **Syndication:** run the near-duplicate candidates, review the τ deciles once, freeze τ, record the merge decisions,
   build the groups.
5. **Freeze the Phase 1 collection frame:** manifest, hashes and a final population table.
6. **Researcher decides the workload items W-1…W-6** (scope, allocation, unit), then the seeded draw and the blinded
   screening package rebuilt from the frozen frame.
7. **Relevance screening** (human) and the intra-rater re-screen (D-H). **Phase 1 closes** when the screening targets
   are met and the stability report is recorded.

Steps 1–2 make the collection clean; 3–6 make it screenable; 7 completes Phase 1. Steps 3 and 4 can run in parallel.
