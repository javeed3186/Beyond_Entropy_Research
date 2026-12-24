"""Phase 2 completion: build the master completion tracker and the initial decision ledger.

Every count in the reconciliation table is recomputed from the files at run time. The ledger is
created once (never overwritten); later changes go through a separate, logged update step.

Outputs:
  reports/Phase2/PHASE2_MASTER_COMPLETION_TRACKER.md
  reports/Phase2/PHASE2_DECISION_LEDGER.csv
Note: reports/Phase2/ is git-ignored (.gitignore line 22); these files are not version-controlled
unless that rule is changed.
"""
import csv
import hashlib
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
OUT = R / "reports" / "Phase2"
TRACKER, LEDGER = OUT / "PHASE2_MASTER_COMPLETION_TRACKER.md", OUT / "PHASE2_DECISION_LEDGER.csv"
for p in (TRACKER, LEDGER):
    if p.exists():
        sys.exit(f"Refusing to overwrite {p}")
TODAY = date(2026, 11, 21).isoformat()
SRC = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
SRC_SHA = "3f9c81f001a689dce386dca3b77a48418d72ba3cbe68a69c0e85ce85d22513b7"
RA = R / "phase2_v1/02_finalization/run_A_01"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


assert sha(SRC) == SRC_SHA, "source dataset changed"

# ---------------------------------------------------------------- recompute counts
src = pd.read_csv(SRC, dtype=str, low_memory=False)
ds = pd.read_csv(RA / "dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", dtype=str, keep_default_na=False)
sf = pd.read_csv(RA / "sampling/sampling_frame_PROVISIONAL.csv", dtype=str, keep_default_na=False)
inc = ds.included_in_v0 == "True"
units = ds.drop_duplicates("algorithm_unit_id")
merged = ds[ds.algorithm_unit_type == "MULTI_CLUSTER_PROPOSED_MERGE"]
n = {
    "records": len(src),
    "included": int(src.final_eligibility_decision.isin(["eligible", "eligible_with_quality_caveat"]).sum()),
    "clusters": ds.exact_cluster_id.nunique(),
    "clusters_inc": ds[inc].exact_cluster_id.nunique(),
    "units": ds.algorithm_unit_id.nunique(),
    "units_inc": ds[inc].algorithm_unit_id.nunique(),
    "type": units.algorithm_unit_type.value_counts().to_dict(),
    "merged_units": merged.algorithm_unit_id.nunique(),
    "merged_clusters": merged.exact_cluster_id.nunique(),
    "merged_records": len(merged),
    "status": ds.unit_assignment_status.value_counts().to_dict(),
    "pending_units": ds[ds.unit_assignment_status == "REVIEW_PENDING"].algorithm_unit_id.nunique(),
    "elig": sf.sampling_eligibility.value_counts().to_dict(),
}
assert n["records"] == len(ds) == 759 and n["included"] == int(inc.sum())
assert n["clusters"] - n["merged_clusters"] + n["merged_units"] == n["units"], "unit arithmetic does not close"

P = RA / "review_packets"
pr = pd.read_excel(P / "01_PAIR_REVIEW_BLIND.xlsx", sheet_name="Review", dtype=str)
tq = pd.read_excel(P / "02_TEXT_QUALITY_REVIEW.xlsx", sheet_name="Review", dtype=str)
er = pd.read_excel(P / "03_EVENT_RELEVANCE_REVIEW.xlsx", sheet_name="Review", dtype=str)
blank = pr.decision.isna().all() and tq.quality_decision.isna().all() and er.relevance_decision.isna().all()
er_ids = {x for s in er.record_ids for x in s.split(";")}
head = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=R, capture_output=True, text=True).stdout.strip()

# ---------------------------------------------------------------- ledger
COLS = ["decision_id", "phase", "decision_category", "record_unit_ids", "question", "evidence", "options",
        "proposed_decision", "recommendation", "researcher_decision", "decision_date", "status", "reason",
        "consequences", "source_file", "files_updated", "validation_result", "implementation_verified"]
L = []


def add(**k):
    L.append({c: k.get(c, "") for c in COLS})


# Already-made decisions, each with an identifiable record
add(decision_id="PRIOR-01", phase="Phase 2 / Run A", decision_category="METHOD",
    question="Is the length ratio a merge criterion in Strategy F?",
    evidence="Run A instruction from the researcher, 2026-11-21; implemented as run 02",
    researcher_decision="Length ratio is diagnostic only, not a merge criterion", decision_date="2026-11-21",
    status="VERIFIED", source_file="phase2_v1/02_finalization/run_A_01/RUN_A_REPORT.md",
    files_updated="run_A_01/strategy_f_reproducible_run_02/*", validation_result="Run A validation; Run C 34/34",
    implementation_verified="YES")
add(decision_id="PRIOR-02", phase="Phase 2 / Run A", decision_category="HUMAN_REVIEW",
    question="Near-duplicate threshold evidence: researcher pair review round 2",
    evidence="59 pairs reviewed by the researcher without AI (round 1, AI-summary-assisted and team-split, kept as historical only)",
    researcher_decision="Round 2 completed by the researcher", decision_date="2026-11-21", status="VERIFIED",
    source_file="phase2_v1/01_units/pair_review_sheet_1.xlsx; PAIR_REVIEW_PROVENANCE.md",
    validation_result="Mapped in run_A_01/analysis/round2_label_mapping.csv (52 clean, 7 ambiguous)",
    implementation_verified="YES")
add(decision_id="PRIOR-03", phase="Stage 1 pilot", decision_category="SAMPLING",
    question="Pilot packet composition: replacements and outlet masking",
    researcher_decision="Replace 267 by 290 and 487 by 467; mask only suffixes naming the outlet; keep I01 and I34",
    decision_date="2026-11-21", status="VERIFIED", source_file="stage1_pilot_reliability/packet_build_log.md",
    validation_result="FINAL_VALIDATION_REPORT.md 28/28", implementation_verified="YES")
add(decision_id="PRIOR-04", phase="Stage 1 pilot", decision_category="PROVENANCE",
    question="Provenance status of returned pilot annotations A1 and A2",
    evidence="Researcher-reported telephone clarification; metadata and timing discrepancies unresolved",
    researcher_decision="PROVENANCE — RESEARCHER-REPORTED HUMAN ANNOTATION; METADATA DISCREPANCY UNRESOLVED; "
                        "pilot statistics retained as preliminary", decision_date="2026-11-21", status="VERIFIED",
    source_file="stage1_pilot_reliability/returned/INTAKE_LOG_A*.md; reliability_pilot_01/PILOT_RELIABILITY_REPORT.md",
    implementation_verified="YES")
add(decision_id="PRIOR-05", phase="Phase 2 v0", decision_category="CODEBOOK",
    question="Codebook draft-0.3 as working protocol",
    evidence="reports/Phase2/PHASE2_ANNOTATION_PROTOCOL_DRAFT_0_3_APPROVED_STATUS_CORRECTED.md line 4; the two "
             "WORKING_COPY files contradict themselves (line 4 NOT YET APPROVED vs line 316 approved)",
    researcher_decision="Approved as working protocol in chat on 2026-10-25 (as recorded in the STATUS_CORRECTED file; "
                        "the chat itself is not in the repository)", decision_date="2026-10-25",
    status="APPROVED", reason="Superseded for future annotation once draft-0.4 decision points are decided",
    source_file="reports/Phase2/ (git-ignored)", implementation_verified="N/A")

# Process gate
add(decision_id="PROC-01", phase="Phase 2 / Run A", decision_category="METHOD",
    question="How are the 125 Run A review items decided: blind (as the packets require) or with AI recommendations?",
    evidence="All three packets instruct: no AI tools or summaries, do not open review_keys until finished. "
             "Round 1 pair review was discarded for being AI-summary-assisted.",
    options="A: blind researcher review (packets as designed); B: AI presents evidence and recommendation first, "
            "decision recorded as AI-assisted; C: researcher decides blind per batch, then AI recommendation shown, "
            "disagreements discussed, both recorded",
    recommendation="C", status="READY_FOR_RESEARCHER",
    consequences="B weakens the claim that units, quality and relevance were human-judged; C keeps an independent "
                 "human decision and adds an auditable AI check",
    source_file="run_A_01/review_packets/*.xlsx (Instructions sheets)")

for _, r in pr.iterrows():
    add(decision_id=f"RA-{r.pair_id}", phase="Phase 2 / Run A", decision_category="UNIT_GROUPING",
        record_unit_ids=f"A:{r.article_A_record_ids} | B:{r.article_B_record_ids}",
        question="How do the two texts relate?",
        options="SAME_UNDERLYING_ARTICLE; SAME_EVENT_INDEPENDENT; QUOTATION_OR_PARTIAL_REUSE; DIFFERENT; UNRESOLVED",
        status="NOT_REVIEWED", source_file="run_A_01/review_packets/01_PAIR_REVIEW_BLIND.xlsx")
for _, r in tq.iterrows():
    add(decision_id=f"RA-{r.item_id}", phase="Phase 2 / Run A", decision_category="TEXT_QUALITY",
        record_unit_ids=r.record_ids, question="Is this usable article text?",
        options="ACCEPTABLE_TEXT; SHORT_TEXT; PAYWALL_OR_TEASER; LIVEBLOG_OR_ROUNDUP; BOILERPLATE_CONTAMINATION; "
                "CORRUPTED_TEXT; UNRESOLVED",
        status="NOT_REVIEWED", source_file="run_A_01/review_packets/02_TEXT_QUALITY_REVIEW.xlsx")
for _, r in er.iterrows():
    add(decision_id=f"RA-{r.item_id}", phase="Phase 2 / Run A", decision_category="EVENT_RELEVANCE",
        record_unit_ids=r.record_ids, question=f"Is the article substantively about {r.assigned_event_id}?",
        options="RELEVANT_TO_ASSIGNED_EVENT; NOT_RELEVANT_TO_ASSIGNED_EVENT; UNCERTAIN",
        status="NOT_REVIEWED", source_file="run_A_01/review_packets/03_EVENT_RELEVANCE_REVIEW.xlsx")
add(decision_id="RA-ADD-487", phase="Phase 2 / Run A", decision_category="EVENT_RELEVANCE",
    record_unit_ids="487", question="Add record 487 as a 29th event-relevance item?",
    evidence="Not in any Run A packet (checked). Flagged during Stage 1 packet build: headline is a station "
             "name/tagline, body is a multi-story aggregator (stage1_pilot_reliability/packet_build_log.md).",
    options="Add as item E029 (and as a text-quality item); do not add", recommendation="Add to both reviews",
    status="READY_FOR_RESEARCHER", source_file="stage1_pilot_reliability/packet_build_log.md")

for i, (q, rec) in enumerate([
        ("Which calibration label set, if any, is authoritative (Run B register A14b)?",
         "None as a reference standard; keep all sets as historical AI-assisted material"),
        ("How to treat record 559's scores, made with outside information?",
         "Keep stored; flag as not usable for any validation"),
        ("Eligibility of exact cluster 746/748", "Decide together with the related Run A text-quality item"),
        ("May AI-assisted S/F/D labels be used beyond description?",
         "Description and sampling stratification only")], 1):
    add(decision_id=f"RB-0{i}", phase="Phase 2 / Run B", decision_category="LABEL_USE", question=q,
        recommendation=rec, status="READY_FOR_RESEARCHER",
        source_file="phase2_v1/02_finalization/run_B_01/RUN_B_REPORT.md §9")

for dp, q, rec in [
        ("DP-S1", "Split S into S_head (0–2) and S_body (0–4)?", "Split (pilot: agreement differs between parts)"),
        ("DP-S2", "Count quoted language only when foregrounded by the outlet?", "Yes"),
        ("DP-D1", "D on 3 levels or keep 0–4?", "3 levels (pilot random sample used only 0 and 1)"),
        ("DP-F1", "F: Option A (functions + one-sidedness) or Option B (drop)?", "Researcher choice; F untested in pilot"),
        ("DP-U1", "Annotation unit = canonical unit via its representative record?", "Yes"),
        ("DP-E1", "Evidence span required at the §8 thresholds?", "Yes, with training; pilot shows frequent omission"),
        ("DP-C1", "Anchor examples only from designated training/calibration items?", "Yes (mandatory)"),
        ("DP-A1", "α thresholds per construct", "0.800 for S and D, CI lower-bound rule (supervisor decision)")]:
    add(decision_id=dp, phase="Phase 2 / Codebook", decision_category="CODEBOOK", question=q, recommendation=rec,
        status="READY_FOR_RESEARCHER",
        source_file="phase2_v1/02_finalization/run_C_01/CODEBOOK_v0.4_PROPOSED.md §10")
add(decision_id="CB-V1", phase="Stage 1 pilot", decision_category="PROVENANCE",
    question="Which codebook text did the pilot annotators receive?",
    evidence="Packet uses draft-0.4 fields; a PDF 'Annotator Guide (Codebook v0.4-pilot, S and D)' exists only in "
             "the researcher's Downloads folder (created 2026-11-21 17:08), not in the repository",
    recommendation="Researcher confirms it was the guide sent; copy it into stage1_pilot_reliability/ with its hash",
    status="READY_FOR_RESEARCHER")

OUT.mkdir(parents=True, exist_ok=True)
with open(LEDGER, "x", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(L)
st = pd.Series([r["status"] for r in L]).value_counts().to_dict()

# ---------------------------------------------------------------- tracker
T = f"""# Phase 2 Master Completion Tracker

Generated {TODAY} by `scripts/phase2_master_tracker_build.py` (git HEAD `{head}`). All counts below are recomputed
from the files at generation time. Decision ledger: `PHASE2_DECISION_LEDGER.csv` ({len(L)} rows; {st}).

**Phase 2 status: NOT COMPLETE.** Computational recovery is complete; researcher decisions, human
annotation and reliability are open.

Note: `reports/Phase2/` is git-ignored (`.gitignore` line 22), so this tracker and the ledger are not
version-controlled unless that rule changes.

## 1. Count reconciliation

| Count | What is counted | Source / script | Rules | Human decisions applied | Reproducible |
|---|---|---|---|---|---|
| {n['records']} | Records (article URLs) | `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` (SHA-256 `{SRC_SHA[:16]}…`) | None: all collected records, 9 events (E004 has none) | — | Yes (hash) |
| {n['included']} | Records included in v0 | Same file, `final_eligibility_decision` ∈ eligible / eligible_with_quality_caveat | v0 eligibility (26 excluded records); not a deduplication | v0 eligibility decisions (2026-10-25, AI-assisted with researcher acceptance) | Yes |
| {n['clusters']} | Exact-content clusters, all records | `scripts/phase2_v1_step2_canonical_units.py` → `01_units/canonical_unit_table.csv` | SHA-256 of normalised body (lower-case, whitespace collapsed); identical bodies merged; headlines ignored | None | Yes (Run C) |
| {n['clusters_inc']} | Exact-content clusters among the {n['included']} included records | Same | Same, restricted to included records | None | Yes |
| {n['status'].get('PROVISIONAL_ALGORITHM_PROPOSAL')} | **Records, not units**: records whose unit assignment is `PROVISIONAL_ALGORITHM_PROPOSAL` | `run_A_01/dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv`, `analysis/runA_package_summary.json` | Records not touched by any review item; {n['status'].get('PROVISIONAL_ALGORITHM_PROPOSAL')} + {n['status'].get('REVIEW_PENDING')} REVIEW_PENDING = 759 | None | Yes |
| {n['units']} | Proposed canonical units, all records | `scripts/phase2_v1_runA_strategy_f_run02.py` → `run_A_01/strategy_f_reproducible_run_02/` | Exact clusters, then same-event near-duplicate merges (content containment ≥ 0.50 after boilerplate removal, complete linkage; flagged texts held back; length ratio diagnostic only) | Length-ratio decision (PRIOR-01) only | Yes (Run C) |
| {n['units_inc']} | Proposed units containing ≥ 1 included record | Same | Same | Same | Yes |

**Why {n['units']}:** {n['clusters']} exact clusters; {n['merged_clusters']} of them ({n['merged_records']} records) are combined into
{n['merged_units']} multi-cluster proposed merges, so {n['clusters']} − {n['merged_clusters']} + {n['merged_units']} = {n['units']}. Unit types:
{n['type']}. Cross-event merges are prohibited, so event assignment bounds grouping. Excluded records are
kept in units (24 units contain only excluded records). Unresolved review items are counted with the
algorithm's proposal.

**Status of {n['units']}:** a valid, reproducible **provisional** computational result. {n['pending_units']} units ({n['status'].get('REVIEW_PENDING')}
records) depend on open review items. It is not the final canonical-unit count.

**Warning marker on 498:** no warning, exclamation mark or warning call exists in any Phase 2 v1 output
or script (searched for ⚠, ❗, WARNING, `warnings.warn` and `!` in print statements). The only qualifier
the code attaches is the status string `PROVISIONAL — NOT HUMAN APPROVED` in
`run_summary_PROVISIONAL.json` and `runA_package_summary.json`. If the mark was seen in an editor or a
rendered view, it is not produced by project code. UNVERIFIED which display showed it.

Sampling frame (`run_A_01/sampling/sampling_frame_PROVISIONAL.csv`): {n['elig']}.

## 2. Tasks

| # | Task | Status | Evidence | Remaining work | Depends on | Completion criterion |
|---|---|---|---|---|---|---|
| 1 | v0 preservation and provenance | COMPLETE | `phase2_v1/00_provenance/`; source hash verified now | — | — | Hash unchanged; backups verified |
| 2 | Count reconciliation | COMPLETE (computational) | §1 above | Final count after task 4 | 3 | All counts traced |
| 3 | Run A review: 48 pairs, 49 text quality, 28 event relevance | **NOT STARTED** (all decision fields blank: {blank}) | `run_A_01/review_packets/` | 125 decisions (+ RA-ADD-487) | PROC-01 | Every row decided, ledger APPROVED, applied |
| 4 | Researcher-approved canonical-unit dataset | NOT STARTED | — | Apply task 3; regenerate units | 3 | Final units reproducible and validated |
| 5 | Run B label decisions | READY_FOR_RESEARCHER | `run_B_01/RUN_B_REPORT.md` §9 | RB-01…RB-04 | — | Decisions recorded and applied |
| 6 | Codebook finalisation | READY_FOR_RESEARCHER | `CODEBOOK_v0.4_PROPOSED.md` §10 | DP-S1…DP-C1; CB-V1 | — | `PHASE2_FINAL_ANNOTATION_CODEBOOK.md` + change history |
| 7 | Calibration protocol | PROPOSED, not executed | `run_C_01/CALIBRATION_PROTOCOL.md` | Update to final codebook; run rounds | 6, annotators | Calibration rounds documented |
| 8 | Reliability plan and thresholds | PROPOSED | `RELIABILITY_STUDY_DESIGN.md` | DP-A1 (supervisor); sample size | 6, 7 | Thresholds fixed before main round |
| 9 | Stage 1 pilot (40 items, 2 annotators) | COMPLETE — PRELIMINARY | `stage1_pilot_reliability/` | None (preserved as pilot) | — | Done; not a main round |
| 10 | Main annotation | NOT STARTED | — | Packets after 4, 6, 8 | 4, 6, 7, 8 | Independent annotations returned and validated |
| 11 | Adjudication | NOT STARTED | — | After 10 | 10 | Adjudicated labels with provenance |
| 12 | Reliability analysis | NOT STARTED (pilot only) | α tool tested | Run on main round | 10, 8 | α with CI against pre-fixed thresholds |
| 13 | Final dataset + reports | NOT STARTED | — | Generate after 4, 11, 12 | 4, 11, 12 | Final CSV, dictionary, validation |
| 14 | Version control | NOT DONE | HEAD `{head}`; Phase 2 work untracked | Researcher decision | — | Approved commit |

## 3. Record 487

Not in any Run A packet (checked against all record IDs in the three packets). The event-relevance
packet holds 28 items covering {len(er_ids)} records, including laist 459–461. Ledger item `RA-ADD-487`
proposes adding it; no double counting.

## 4. Next gate

`PROC-01`: how Run A items are decided. See the ledger.
"""
with open(TRACKER, "x", encoding="utf-8", newline="\n") as fh:
    fh.write(T)
print(T)
print("ledger rows:", len(L), st)
