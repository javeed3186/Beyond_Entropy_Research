"""Consistency check for Run B decisions RB-01..RB-04 (research team, 2026-11-21).

Read-only except for its report (never overwritten):
  phase2_v1/05_run_B_decisions/RUN_B_DECISIONS_CONSISTENCY_CHECK.md
Usage: python scripts/phase2_runB_decisions_consistency_check.py SNAPSHOT.sha256
SNAPSHOT: sha256sum output of the v0 dataset and Phase 4 files taken before RB-04 was implemented.
"""
import csv
import hashlib
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
RB = R / "phase2_v1/05_run_B_decisions"
AM = R / "phase2_v1/06_run_A_amendments"
OUT = RB / "RUN_B_DECISIONS_CONSISTENCY_CHECK.md"
if OUT.exists():
    sys.exit(f"Refusing to overwrite {OUT}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


C = []


def ck(n, ok, d=""):
    C.append((n, bool(ok), d))


led = {r["decision_id"]: r for r in csv.DictReader(open(R / "reports/Phase2/PHASE2_DECISION_LEDGER.csv", encoding="utf-8"))}
for rb in ["RB-01", "RB-02", "RB-03", "RB-04"]:
    r = led.get(rb, {})
    ck(f"Ledger {rb}: decision recorded, dated 2026-11-21, IMPLEMENTED",
       r.get("researcher_decision") and r.get("decision_date") == "2026-11-21" and r.get("status") == "IMPLEMENTED", r.get("status"))
ck("Ledger RA-E029 exists, NOT_REVIEWED, records 746;748", led.get("RA-E029", {}).get("status") == "NOT_REVIEWED"
   and led["RA-E029"]["record_unit_ids"] == "746;748")
ck("Ledger P4-01 exists as an open Phase 4 design item (not decided)", led.get("P4-01", {}).get("status") in {"READY_FOR_RESEARCHER", "UNRESOLVED"}
   and not led["P4-01"]["researcher_decision"])
ck("RB-04 decision text does not authorise Phase 4 training targets",
   "not authorise" in led["RB-04"]["researcher_decision"].lower() or "separate" in led["RB-04"]["researcher_decision"].lower())

# RB-01
d1 = (RB / "RB-01_CALIBRATION_LABEL_SETS.md").read_text("utf-8")
ck("RB-01 document lists 27 records and states no set is independent or reliability evidence",
   d1.count("\n| E0") == 27 and "None of the four sets is independent human annotation" in d1)
# RB-02
v = pd.read_csv(RB / "VOIDED_SCORES_REGISTER.csv", dtype=str)
ck("Void register: record 559 S=2 F=2 D=0 VOID — OUTSIDE-SOURCE SCORING, no permitted uses",
   len(v) == 1 and v.iloc[0].record_id == "559" and (v.iloc[0][["S", "F", "D"]].tolist() == ["2", "2", "0"])
   and v.iloc[0].status == "VOID — OUTSIDE-SOURCE SCORING" and v.iloc[0].permitted_uses.startswith("NONE"))
ck("Historical 2026-11-01 workbook unchanged (hash in void register)",
   sha(R / v.iloc[0].score_source_file) == v.iloc[0].source_file_sha256)
# RB-03
am = pd.read_csv(AM / "RUN_A_AMENDMENTS.csv", dtype=str)
ck("Run A source files unchanged since amendment (hashes in amendment register)",
   all(sha(R / r.target_file) == r.target_file_sha256 for r in am.itertuples()))
orig = pd.read_csv(R / am.iloc[0].target_file, dtype=str, keep_default_na=False)
amd = pd.read_csv(AM / "sampling_frame_PROVISIONAL_AMENDED.csv", dtype=str, keep_default_na=False)
diff = (orig != amd).any(axis=1)
ck("Amended frame differs from Run A frame in exactly one unit (U_0d7be1a3c797)",
   diff.sum() == 1 and amd[diff].canonical_unit_id.iloc[0] == "U_0d7be1a3c797")
u = amd[amd.canonical_unit_id == "U_0d7be1a3c797"].iloc[0]
ck("Unit 746/748 REVIEW_PENDING and in no sampling set", u.sampling_eligibility == "REVIEW_PENDING_NOT_YET_ELIGIBLE" and u.exploratory_set == "")
add = pd.read_excel(AM / "03b_EVENT_RELEVANCE_REVIEW_ADDENDUM.xlsx", sheet_name=None, dtype=str)
ck("Addendum item E029 = 746;748, blank decision, blindness limitation stated",
   add["Review"].iloc[0].item_id == "E029" and add["Review"].iloc[0].record_ids == "746;748"
   and add["Review"].relevance_decision.isna().all() and add["Instructions"].Topic.str.contains("Blindness").any())
# RB-04
p = (RB / "RB-04_AI_ASSISTED_LABEL_USE_POLICY.md").read_text("utf-8")
ck("RB-04 policy states permitted, prohibited, reporting rule and Phase 4 exclusion",
   all(s in p for s in ["human screening", "not the sole candidate-discovery method", "analysed separately",
                        "gold standards", "training targets", "results involving\nAI-assisted labels", "does **not** authorise"]))
prot = (R / "phase2_v1/04_codebook/CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md").read_text("utf-8")
code = (R / "phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md").read_text("utf-8")
ck("Protocol draft-0.5 carries the RB-04 enrichment rule (§5a)", "5a. Rare-category enrichment (RB-04" in prot)
ck("Codebook draft-0.5 Part B §1 consistent with RB-04 (never reference/anchor/training target; never converted)",
   "never used as a\nreference, gold standard, anchor or training target" in code and "**never converted**" in code)
# protected files
snap = {}
for line in Path(sys.argv[1]).read_text("utf-8").splitlines():
    h, f = line.split(None, 1)
    snap[f.lstrip("*").strip()] = h
changed = [f for f, h in snap.items() if sha(R / f) != h]
ck(f"v0 dataset and {len(snap) - 1} Phase 4 files unchanged since before RB-04", not changed, changed)

n_fail = sum(not ok for _, ok, _ in C)
L = ["# Run B Decisions — Consistency Check", "",
     f"Generated by `scripts/phase2_runB_decisions_consistency_check.py`. **{len(C) - n_fail} of {len(C)} checks passed.**", "",
     "| Check | Result | Detail |", "|---|---|---|",
     *[f"| {n} | {'PASS' if ok else 'FAIL'} | {'' if ok else str(d)[:200]} |" for n, ok, d in C], ""]
with open(OUT, "x", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(L))
print("\n".join(L))
