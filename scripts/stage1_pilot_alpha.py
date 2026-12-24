"""Stage 1 pilot reliability: Krippendorff's alpha for the A1/A2 returned packets.

Follows phase2_v1/02_finalization/run_C_01/RELIABILITY_STUDY_DESIGN.md section 6:
  * ordinal alpha for S_head, S_body and D, computed with the tested Run C tool
    (scripts/phase2_v1_runC_krippendorff_alpha.py), 95% percentile bootstrap over units,
    10,000 resamples, seed 20261121;
  * random and enriched items analysed separately (enriched items are never pooled silently;
    the pooled 40-item figure is labelled as pooled);
  * per-category agreement, confusion matrices, prevalence, pairable units, per-event alpha
    where assessable, and scorability.
The private key is read only for `stratum` and `event_id`. AI-assisted scores are not read.
No pass/fail decision is made: alpha thresholds were not fixed before the round.

Outputs (never overwritten) in stage1_pilot_reliability/reliability_pilot_01/.
Usage: python scripts/stage1_pilot_alpha.py
"""
import hashlib
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
PKT = ROOT / "stage1_pilot_reliability"
OUT = PKT / "reliability_pilot_01"
TOOL = ROOT / "scripts" / "phase2_v1_runC_krippendorff_alpha.py"
FILES = {"A1": (PKT / "returned" / "A1_sumanth_2026-11-21.xlsx",
                "5f96eb84b02de0b4dfaf510605a6a877c08fc5f2869ca22f15f6c7f739c860ef"),
         "A2": (PKT / "returned" / "A2_vasanth_2026-11-21.xlsx",
                "0eb235838b2e1443cdba3b15f53c00dd41061cdcdd480ac1b8d499d343325c96")}
CONSTRUCTS = {"S_head": [0, 1, 2], "S_body": [0, 1, 2, 3, 4], "D": [0, 1, 2]}
SEED, BOOT = 20261121, 10000
MIN_UNITS_EVENT = 5  # per-event alpha reported only with >= 5 pairable units (declared here, before results)
REF = "reference levels 0.800 / 0.667 (Krippendorff 2019; verify wording before citing); thresholds not pre-fixed"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


LONG, REPORT = OUT / "pilot_annotations_long.csv", OUT / "PILOT_RELIABILITY_REPORT.md"
for p in (LONG, REPORT):
    if p.exists():
        sys.exit(f"Refusing to overwrite existing {p}")
for k, (p, h) in FILES.items():
    if sha(p) != h:
        sys.exit(f"{k} intake copy hash mismatch; stop.")

spec = importlib.util.spec_from_file_location("kalpha", TOOL)
ka = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ka)
st = subprocess.run([sys.executable, "-I", str(TOOL), "--selftest"], capture_output=True, text=True, encoding="utf-8")
if st.returncode != 0:
    sys.exit("Alpha tool self-test failed:\n" + st.stdout)

key = pd.read_csv(PKT / "PRIVATE_key_do_not_share.csv", dtype=str, usecols=["item_id", "event_id", "stratum"])
ann = {k: pd.read_excel(p, dtype=str).fillna("")[["item_id", *CONSTRUCTS]] for k, (p, _) in FILES.items()}
assert list(ann["A1"].item_id) == list(ann["A2"].item_id) == list(key.item_id)

rows = []
for coder, df in ann.items():
    for _, r in df.iterrows():
        for c in CONSTRUCTS:
            v = r[c].strip()
            v = v[:-2] if v.endswith(".0") else v
            rows.append({"canonical_unit_id": r.item_id, "annotator_id": coder, "construct": c, "value": v,
                         "annotation_provenance": "INDEPENDENT_HUMAN_BLIND", "codebook_version": "draft-0.4",
                         "annotation_round": "stage1_pilot_01"})
long = pd.DataFrame(rows)
OUT.mkdir(exist_ok=True)
with open(LONG, "x", encoding="utf-8", newline="") as fh:
    long.to_csv(fh, index=False)

cli = {}
for c in CONSTRUCTS:
    r = subprocess.run([sys.executable, "-I", str(TOOL), "--data", str(LONG), "--construct", c, "--metric", "ordinal",
                        "--boot", str(BOOT), "--seed", str(SEED)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit("Alpha tool refused or failed:\n" + r.stdout + r.stderr)
    cli[c] = r.stdout.strip()

wide = key.copy()
for coder, df in ann.items():
    for c in CONSTRUCTS:
        wide[f"{coder}_{c}"] = pd.to_numeric(df[c].str.replace(r"\.0$", "", regex=True), errors="coerce")
groups = {"Random sample (primary, n=30)": wide[wide.stratum == "random"],
          "Enriched items (enrich_S + enrich_D, n=10)": wide[wide.stratum != "random"],
          "Pooled, all 40 items (random + enriched; not a representative estimate)": wide}


def units_of(df, c):
    return {r.item_id: [v for v in (getattr(r, f"A1_{c}"), getattr(r, f"A2_{c}")) if not math.isnan(v)]
            for r in df.itertuples()}


def fmt(x):
    return "undefined" if isinstance(x, float) and math.isnan(x) else f"{x:.3f}"


def stats(df, c):
    u = units_of(df, c)
    a, chk = ka.alpha(u, "ordinal"), ka.alpha_pairwise(u, "ordinal")
    lo, hi, nb = ka.bootstrap_ci(u, "ordinal", BOOT, SEED)
    x, y = df[f"A1_{c}"], df[f"A2_{c}"]
    return {"n": int(sum(len(v) >= 2 for v in u.values())), "alpha": a, "check": chk, "lo": lo, "hi": hi, "nb": nb,
            "exact": (x == y).mean(), "within1": ((x - y).abs() <= 1).mean()}


L = ["# Stage 1 Pilot Reliability Report — A1 / A2", "",
     "**Status:** pilot reliability estimate on draft-0.4 (codebook **not approved**; decision points open). "
     "Two annotators, 40 items. Thresholds were **not** fixed before the round, so no construct is declared "
     f"passed or failed; values are shown against {REF}.", "",
     "## Inputs", "",
     "| Input | SHA-256 |", "|---|---|",
     *[f"| `{p.relative_to(ROOT).as_posix()}` | `{h}` |" for p, h in FILES.values()],
     f"| `{TOOL.relative_to(ROOT).as_posix()}` (tool) | `{sha(TOOL)}` |",
     f"| `{LONG.relative_to(ROOT).as_posix()}` (generated long data) | `{sha(LONG)}` |", "",
     "Units are packet items (one exact-content cluster each; no two items share a Run A unit). Key read only "
     "for `stratum` and `event_id`; AI-assisted scores not read. Metric: ordinal α. "
     f"Bootstrap: {BOOT} resamples over units, seed {SEED}.", "",
     "Alpha tool self-test (run before analysis):", "", "```", st.stdout.strip(), "```", "",
     "Tool command-line output on the pooled 40 items (cross-check of the in-script values):", "",
     "```", *cli.values(), "```", ""]
for g, df in groups.items():
    L += [f"## {g}", "", "| Construct | Pairable units | α (ordinal) | Cross-check | 95% CI | Exact agreement | "
          "Within ±1 |", "|---|---:|---:|---:|---|---:|---:|"]
    for c in CONSTRUCTS:
        s = stats(df, c)
        ci = "—" if s["nb"] == 0 else f"{fmt(s['lo'])} – {fmt(s['hi'])} ({s['nb']} valid)"
        L.append(f"| {c} | {s['n']} | {fmt(s['alpha'])} | {fmt(s['check'])} | {ci} | {s['exact']:.1%} | "
                 f"{s['within1']:.1%} |")
    L.append("")
L += ["## Category detail (random sample, primary)", ""]
rnd = groups["Random sample (primary, n=30)"]
for c, cats in CONSTRUCTS.items():
    x, y = rnd[f"A1_{c}"].astype(int), rnd[f"A2_{c}"].astype(int)
    cm = pd.crosstab(pd.Categorical(x, cats), pd.Categorical(y, cats), dropna=False)
    L += [f"### {c}", "", "Confusion matrix (rows A1, columns A2):", "",
          "| A1 \\ A2 | " + " | ".join(map(str, cats)) + " |", "|---|" + "---:|" * len(cats),
          *[f"| {i} | " + " | ".join(str(int(cm.loc[i, j])) for j in cats) + " |" for i in cats], "",
          "| Category | A1 count | A2 count | Prevalence (both) | Specific agreement |", "|---|---:|---:|---:|---:|"]
    for k in cats:
        a, b, both = int((x == k).sum()), int((y == k).sum()), int(((x == k) & (y == k)).sum())
        sa = "—" if a + b == 0 else f"{2 * both / (a + b):.1%}"
        L.append(f"| {k} | {a} | {b} | {(a + b) / (2 * len(x)):.1%} | {sa} |")
    L.append("")
L += ["## Per-event α (random sample)", "",
      f"Rule fixed in the script before results: α reported only with ≥ {MIN_UNITS_EVENT} pairable units; "
      "otherwise \"not assessable\" (not a pass).", "",
      "| Event | Items | " + " | ".join(CONSTRUCTS) + " |", "|---|---:|" + "---:|" * len(CONSTRUCTS)]
for e, df in rnd.groupby("event_id"):
    cells = []
    for c in CONSTRUCTS:
        if len(df) < MIN_UNITS_EVENT:
            cells.append("not assessable")
        else:
            cells.append(fmt(ka.alpha(units_of(df, c), "ordinal")))
    L.append(f"| {e} | {len(df)} | " + " | ".join(cells) + " |")
L += ["", "## Scorability (scored vs blank)", "",
      "Neither annotator left any S_head, S_body or D blank, so scorability α is undefined (no variation) and "
      "not assessable in this round.", "",
      "## Interpretation limits", "",
      "- 2 annotators and 30 random items: wide confidence intervals; this is a pilot, not the reliability round "
      "(RELIABILITY_STUDY_DESIGN.md requires calibration, a sample-size calculation and pre-fixed thresholds).",
      "- Codebook draft-0.4 is proposed, not approved; scores use the proposed scales (S_head 0–2, S_body 0–4, D 0–2).",
      "- Where one category dominates (e.g. D = 0), α should be read with the category table, per design §8.",
      "- Annotation process as reported in the two intake logs; `minutes` is not used.",
      "- No comparison with AI-assisted scores was made.", ""]
with open(REPORT, "x", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(L))
print("\n".join(L))
