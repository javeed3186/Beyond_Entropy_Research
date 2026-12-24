"""Consistency check: codebook draft-0.5 vs decision ledger, protocol, templates, existing scripts and data.

Read-only except for the report it writes (never overwritten):
  phase2_v1/04_codebook/CONSISTENCY_CHECK_draft-0.5.md
Checks marked CHECK must pass. Items marked OPEN are existing artifacts that do not yet reflect draft-0.5
decisions; they are reported for later implementation, not changed here.
"""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
CB = R / "phase2_v1/04_codebook"
OUT = CB / "CONSISTENCY_CHECK_draft-0.5.md"
if OUT.exists():
    sys.exit(f"Refusing to overwrite {OUT}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


code = (CB / "PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md").read_text("utf-8")
prot = (CB / "CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md").read_text("utf-8")
hist = (CB / "CODEBOOK_CHANGE_HISTORY.md").read_text("utf-8")
tmpl = (CB / "templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv").read_text("utf-8").strip().split(",")
ledger = {r["decision_id"]: r for r in csv.DictReader(open(R / "reports/Phase2/PHASE2_DECISION_LEDGER.csv", encoding="utf-8"))}
C, OPEN = [], []


def ck(name, ok, detail=""):
    C.append((name, bool(ok), detail))


# ---- 1. codebook encodes each decision
need = {
    "DP-F1": ["F1 Problem definition", "F2 Causal attribution", "F3 Moral evaluation", "F4 Remedy", "F5 One-sidedness", "secondary construct"],
    "DP-S1": ["S_head — headline only (0–2)", "S_body — body only (0–4)", "not combined", "no composite S"],
    "DP-S2": ["foregrounds or adopts", "Distancing", "Quotation marks alone", "quote_affected", "applies to **S** (§3) and **F** (§5)"],
    "DP-D1": ["Scale (3 levels)", "2 Unsupported / contradicted", "never converted", "Ambiguous between 1 and 2; not mapped", "withdrawn"],
    "DP-E1": ["| D ≥ 1 | Evidence span", "| S_body ≥ 2 |", "| S_head = 2 |", "F2, F3 or F4 = present", "F1 = present; any F5 score | Short rationale only", "own** evidence field", "counted as an error in calibration"],
    "DP-U1": ["longest body after removal of boilerplate lines and paywall text", "lowest record_id", "branding", "Headline-variation sub-study (committed)", "separate"],
    "DP-C1": ["designated training and calibration units", "40 Stage 1 pilot units are excluded from the reliability and final-validation sets", "never as anchor answers"],
    "DP-A1": ["point estimate ≥ 0.800 and a 95% bootstrap\n   CI lower bound ≥ 0.667", "counts as **failed**", "fewer than two of F2–F4", "at least one third", "N = 20 is used as a provisional value; it is\n   not empirically justified"],
}
for dp, phrases in need.items():
    miss = [p for p in phrases if p not in code]
    ck(f"Codebook encodes {dp}", not miss, f"missing: {miss}")

# ---- 2. ledger
for dp in need:
    r = ledger.get(dp, {})
    ck(f"Ledger {dp}: researcher decision recorded and dated", r.get("researcher_decision") and r.get("decision_date") == "2026-11-21"
       and r.get("status") in {"APPROVED", "IMPLEMENTED", "VERIFIED"}, r.get("status"))
others_touched = [k for k, r in ledger.items() if k not in need and r.get("decision_date") == "2026-11-21"
                  and k not in {"PRIOR-01", "PRIOR-02", "PRIOR-03", "PRIOR-04", "PROC-01"}]
ck("No other ledger rows carry a 2026-11-21 decision except earlier recorded ones", not others_touched, others_touched)
ck("Ledger statuses use the allowed vocabulary", all(r["status"] in {"NOT_REVIEWED", "READY_FOR_RESEARCHER", "APPROVED", "REJECTED", "MODIFIED",
                                                                    "IMPLEMENTED", "VERIFIED", "UNRESOLVED"} for r in ledger.values()))

# ---- 3. protocol and template agree with codebook
for ph in ["draft-0.5", "0.800", "0.667", "one third", "N = 20", "provisional, not empirically justified", "40 units are excluded",
           "S_head_evidence", "D_evidence", "F2_evidence", "F1_rationale", "F5_rationale", "S_body_quote_affected", "self-declaration"]:
    ck(f"Protocol contains '{ph}'", ph in prot)
ck("Template has per-row evidence_span, quote_affected and codebook_version",
   all(c in tmpl for c in ["evidence_span", "quote_affected", "codebook_version", "annotation_provenance", "ai_tools_used"]), tmpl)
ck("Change history covers all 8 decisions", all(dp in hist for dp in need))
ck("Change history records the G1/G7 deviation for DP-A1", "G7" in hist and "not met as written" in hist)

# ---- 4. preserved artifacts unchanged
hashes = {}
for line in (R / "phase2_v1/02_finalization/run_C_01/RUN_C_OUTPUT_HASHES.sha256").read_text("utf-8").splitlines():
    h, p = line.split(None, 1)
    hashes[p.lstrip("*").strip()] = h
changed = []
for p, h in hashes.items():
    q = R / p if (R / p).exists() else R / "phase2_v1/02_finalization/run_C_01" / p
    if q.exists() and sha(q) != h:
        changed.append(p)
ck("Run C outputs (incl. codebook v0.4, calibration protocol, reliability design) unchanged", not changed and hashes, changed)
ck("Phase 2 source dataset (AI labels) unchanged",
   sha(R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv").startswith("3f9c81f001a689dc"))
ck("Pilot returned annotations unchanged",
   sha(R / "stage1_pilot_reliability/returned/A1_sumanth_2026-11-21.xlsx").startswith("5f96eb84b02de0b4")
   and sha(R / "stage1_pilot_reliability/returned/A2_vasanth_2026-11-21.xlsx").startswith("0eb235838b2e1443"))

# ---- 5. OPEN: existing artifacts not yet reflecting draft-0.5
sf = pd.read_csv(R / "phase2_v1/02_finalization/run_A_01/sampling/sampling_frame_PROVISIONAL.csv", dtype=str, keep_default_na=False)
ds = pd.read_csv(R / "phase2_v1/02_finalization/run_A_01/dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", dtype=str,
                 keep_default_na=False).set_index("record_id")
key = pd.read_csv(R / "stage1_pilot_reliability/PRIVATE_key_do_not_share.csv", dtype=str, usecols=["record_id"])
pilot_units = set(ds.loc[key.record_id, "algorithm_unit_id"])
bad = sf[sf.canonical_unit_id.isin(pilot_units) & sf.exploratory_set.isin(["RELIABILITY", "FINAL_VALIDATION"])]
OPEN.append(("Sampling frame (provisional) places pilot units in RELIABILITY/FINAL_VALIDATION (DP-C1)",
             f"{len(bad)} of {len(pilot_units)} pilot units ({bad.exploratory_set.value_counts().to_dict()})",
             "Exclude when the frame is regenerated after Run A"))
src = pd.read_csv(R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", dtype=str, low_memory=False).set_index("record_id")
txt = pd.read_csv(R / "data/processed/pilot_text_dataset_review_ready.csv", dtype=str, low_memory=False).drop_duplicates("url").set_index("url")
multi = sf[sf.unit_n_records.astype(int) > 1]
differ = 0
for _, u in multi.iterrows():
    ids = [i for i in u.record_ids.split(";") if i]
    lens = {i: len(str(txt.at[src.at[i, "url"], "text"])) if src.at[i, "url"] in txt.index else -1 for i in ids}
    longest = sorted(ids, key=lambda i: (-lens[i], int(i)))[0]
    differ += longest != u.representative_record_id
OPEN.append(("Representative rule in Run A frame = lowest included record_id; draft-0.5 = longest text-quality-accepted body (DP-U1)",
             f"{differ} of {len(multi)} multi-record units would get a different representative by raw body length "
             "(indicative; boilerplate/paywall removal and text-quality review not yet applied)",
             "Implement in the unit-finalisation script after Run A"))
grep = subprocess.run(["git", "grep", "-n", "-I", "-e", "draft-0.4", "--", "scripts"], cwd=R, capture_output=True, text=True).stdout
untracked = [p for p in (R / "scripts").glob("*.py") if "draft-0.4" in p.read_text("utf-8", errors="ignore")]
OPEN.append(("Scripts that write codebook_version draft-0.4",
             ", ".join(sorted(p.name for p in untracked)) or "none",
             "Historical (pilot); future packet builders must write draft-0.5"))
tool = (R / "scripts/phase2_v1_runC_krippendorff_alpha.py").read_text("utf-8")
OPEN.append(("α tool computes ordinal/nominal α with bootstrap CI; it has no rule-A2 pass/fail logic",
             "ordinal and nominal supported: " + str("nominal" in tool and "ordinal" in tool),
             "Apply A2 in the main-round analysis script; tool itself is consistent"))
OPEN.append(("RELIABILITY_STUDY_DESIGN.md §7 says thresholds are still to be fixed; CALIBRATION_PROTOCOL.md applies to draft-0.4",
             "kept unchanged as history", "Superseded by CALIBRATION_AND_ANNOTATION_PROTOCOL_draft-0.5.md (stated in its header)"))
OPEN.append(("Research design gates G1 (CI lower bound ≥ α_min) and G7 (thresholds fixed before pilot)",
             "DP-A1 uses rule A2 and was set after the pilot", "Deviation recorded in CODEBOOK_CHANGE_HISTORY.md"))
OPEN.append(("Phase 3/4 analyses use AI-assisted S/F/D labels on draft-0.2/0.3 constructs",
             "not affected by this step", "Report as AI-label results of the old constructs"))

n_fail = sum(not ok for _, ok, _ in C)
L = ["# Consistency Check — codebook draft-0.5", "",
     f"Generated by `scripts/phase2_codebook_v05_consistency_check.py`. **{len(C) - n_fail} of {len(C)} checks passed.**", "",
     "| Check | Result | Detail |", "|---|---|---|",
     *[f"| {n} | {'PASS' if ok else 'FAIL'} | {'' if ok else str(d)[:200]} |" for n, ok, d in C], "",
     "## Open items: existing artifacts not yet reflecting draft-0.5 (not changed in this step)", "",
     "| Item | Finding | Resolution |", "|---|---|---|",
     *[f"| {a} | {b} | {c} |" for a, b, c in OPEN], ""]
with open(OUT, "x", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(L))
print("\n".join(L))
