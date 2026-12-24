"""RB-01 (research team decision 2026-11-21): document the four calibration label sets for the 27 calibration
records. Read-only on all data; writes one new document (never overwritten):
phase2_v1/05_run_B_decisions/RB-01_CALIBRATION_LABEL_SETS.md
"""
import hashlib, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
SRC = R / "phase2_v1/02_finalization/run_B_01/CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv"
OUT = R / "phase2_v1/05_run_B_decisions/RB-01_CALIBRATION_LABEL_SETS.md"
if OUT.exists(): sys.exit(f"Refusing to overwrite {OUT}")
c = pd.read_csv(SRC, dtype=str, keep_default_na=False)
f = lambda v: v[:-2] if v.endswith(".0") else (v or "—")
sets = [("calibration_ai_draft", "AI draft"), ("ai_confirmed_2026_10_25", "Confirmed 10-25"),
        ("researcher_2026_11_01", "Researcher 11-01"), ("final_dataset", "Final v0")]
rows = []
for _, r in c.sort_values(["event_id", "record_id"], key=lambda s: s.map(lambda x: int(x) if x.isdigit() else x)).iterrows():
    cells = [f"{r.event_id}", r.record_id]
    for k in "SFD":
        cells.append(" / ".join(f(r[f"{k}_{s}"]) for s, _ in sets))
    conflict = any(f(r[f"{k}_ai_confirmed_2026_10_25"]) != f(r[f"{k}_final_dataset"]) for k in "SFD")
    cells.append("YES" if conflict else "no")
    rows.append("| " + " | ".join(cells) + " |")
n_conf = sum(r.endswith("| YES |") for r in rows)
doc = f"""# RB-01 — Calibration label sets (27 records): decision and record

**Decision (research team, 2026-11-21): Option A.** The released Phase 2 v0 dataset
(`Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv`) stays unchanged as the historical
**label-of-record** dataset used for Phase 3 and Phase 4. All four label sets below are preserved unchanged.
No set is overwritten, converted or deleted, and Phase 3/4 are not rerun for this decision.

**None of the four sets is independent human annotation, and none is reliability evidence.** The AI draft
and the final v0 labels are AI-assisted; the 2026-10-25 set is AI proposals confirmed by the researcher;
the 2026-11-01 set was scored by the researcher after seeing the AI proposals (record 16 reconstructed from
a conversation summary; record 559 scored from the live web page). Keeping v0 as label of record
**preserves history only**: it does not resolve the disagreement and does not validate the final dataset.
Under codebook draft-0.5 none of these sets is used as a reference, anchor or training target.

## Documented discrepancy

For **{n_conf} of 27** records, at least one of S, F or D in the released v0 dataset differs from the value
the researcher confirmed on 2026-10-25. Identical-value counts (descriptive only, Run B
`CALIBRATION_PROVENANCE_AUDIT.md` §2): confirmed 10-25 vs final v0 — S 14/25, F 12/25, D 19/25. The
cause cannot be determined from the repository.

## All four label sets

Each cell: AI draft / Confirmed 10-25 / Researcher 11-01 / Final v0 (old scales: S 0–4, F intensity 0–4,
D 0–4; — = no value).

| Event | Record | S | F | D | Confirmed 10-25 ≠ final v0 |
|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

Source: `{SRC.relative_to(R).as_posix()}` (SHA-256 `{hashlib.sha256(SRC.read_bytes()).hexdigest()}`), which
reads the original files listed in `CALIBRATION_PROVENANCE_AUDIT.md` §1.
"""
OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "x", encoding="utf-8", newline="\n") as fh: fh.write(doc)
print(f"written {OUT.relative_to(R).as_posix()}; records with conflict: {n_conf}/27")
