"""Phase 2 frame finalisation — DRY RUN (decisions D-01, D-02b, D-06; 2026-11-22). Read-only on the project.
Usage (repo root): python -I -B finalize_dryrun.py OUT_DIR PILOT_UNITS_CSV
Writes the proposed frame and change logs to OUT_DIR only."""
import hashlib, json, re, sys
from pathlib import Path
import pandas as pd

OUT, PILOT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=False)
A = "phase2_v1/06_run_A_amendments/"; RA = "phase2_v1/02_finalization/run_A_01/"
SEED = "20261121"
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
fr0 = rd(A + "sampling_frame_PROVISIONAL_AMENDED_after_TQ4.csv"); fr = fr0.copy()
us = rd(A + "unit_status_after_TQ4.csv").set_index("record_id")
src = pd.read_csv("Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", dtype=str, low_memory=False).set_index("record_id")
ct = rd(RA + "strategy_f_reproducible_run_02/cluster_texts_original_and_content_PROVISIONAL.csv").set_index("exact_cluster_id")
runA = rd(RA + "sampling/sampling_frame_PROVISIONAL.csv")
pil = set(rd(PILOT).unit_after_TQ4); assert len(pil) == 40
rk = lambda u: hashlib.sha256(f"{SEED}|{u}".encode()).hexdigest()

# ---------------- D-01 R2: written, universal clutter list (applied line by line to the boilerplate-removed content text)
R2 = [("P1 advertisement marker", r"^\s*(advertisement|advertisements|sponsored content)\s*$"),
      ("P2 copyright / rights line", r"^\s*(copyright\b|©)|all rights reserved"),
      ("P3 credit-only line", r"^\s*(the associated press|associated press|-+\s*ians|\(with [a-z ]+ inputs\)|[a-z .,'&-]+ contributed to this report\.?)\s*$"),
      ("P4 inline link / teaser line", r"^\s*-?\s*(related story|in case you missed it|also read|read more|check out|learn more|see also|in pictures)\s*[:|]"),
      ("P5 listen / video widget", r"^\s*-?\s*(click here to listen to this article|recommended videos?)\s*$")]
R2C = [(n, re.compile(p, re.I)) for n, p in R2]
APPENDED = re.compile(r"^(Transcript:?|Audio transcript|Video transcript|Podcast transcript)\s*$", re.I)   # DP-U1a
norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()


BOILER = set(rd(RA + "strategy_f_reproducible_run_02/boilerplate_lines_removed_PROVISIONAL.csv").line_text.map(norm))


def words_r2(r, use_r2=True):
    """Original text lines -> minus existing boilerplate lines -> minus R2 lines -> cut at appended material (DP-U1a)."""
    lines = ct.at[us.at[r, "exact_cluster_id"], "original_text_unmodified"].splitlines()
    kept, hits, first = [], [], True
    for ln in lines:
        if APPENDED.match(ln.strip()):
            hits.append("DP-U1a appended material"); break
        if norm(ln) in BOILER:
            continue
        if use_r2 and first and ln.strip():
            first = False
            if norm(ln) == norm(str(src.at[r, "title"])):
                hits.append("P6 headline repeated as first body line"); continue
        m = next((n for n, c in R2C if c.search(ln)), None) if use_r2 else None
        if m:
            hits.append(m); continue
        kept.append(ln)
    return len(" ".join(kept).split()), hits


def usable(r):
    d = [x for x in us.at[r, "decided_items"].split(";") if x]
    return us.at[r, "included_in_v0"] == "True" and all(x.endswith("=ACCEPTABLE_TEXT") for x in d if x.startswith("T")) \
        and all(x.endswith("=RELEVANT_TO_ASSIGNED_EVENT") for x in d if x.startswith("E"))


rep_log = []
for i, u in fr.iterrows():
    recs = u.record_ids.split(";")
    if u.sampling_eligibility != "ELIGIBLE" or len(recs) < 2:
        continue
    use = [r for r in recs if usable(r)]
    scored = {r: words_r2(r) for r in use}
    new = sorted(use, key=lambda r: (-scored[r][0], int(r)))[0]
    old = u.representative_record_id
    rep_log.append({"unit": u.canonical_unit_id, "set": u.exploratory_set, "old_rep": old, "new_rep": new, "changed": old != new,
                    "old_rep_words_R2": scored.get(old, ("n/a",))[0], "new_rep_words_R2": scored[new][0],
                    "removed_line_types_old": "; ".join(sorted(set(scored.get(old, (0, []))[1]))), "removed_line_types_new": "; ".join(sorted(set(scored[new][1])))})
    fr.at[i, "representative_record_id"] = new
rep = pd.DataFrame(rep_log); rep.to_csv(OUT / "D01_representatives_R2.csv", index=False)

# ---------------- rank keys for rebuilt units (D-06)
rebuilt = [u for u in fr.canonical_unit_id if fr.loc[fr.canonical_unit_id == u, "rank_key"].iloc[0] != rk(u)]
fr["rank_key"] = fr.canonical_unit_id.map(rk)

# ---------------- verify the Run A fill convention before reusing it
conv_ok = True
for e, g in runA[runA.sampling_eligibility == "ELIGIBLE"].groupby("event_id"):
    g = g.sort_values("rank_key"); seq = [s for s in g.exploratory_set if s]
    order = {"TRAINING": 0, "CALIBRATION": 1, "RELIABILITY": 2, "FINAL_VALIDATION": 3}
    conv_ok &= seq == sorted(seq, key=order.get) and all(s for s in list(g.exploratory_set)[:len(seq)])
quota = pd.crosstab(runA.event_id, runA.exploratory_set).drop(columns=[""], errors="ignore")

# ---------------- D-02b and D-06: removals
alloc_log = []
u487 = fr[fr.record_ids.str.split(";").map(lambda s: "487" in s)].canonical_unit_id.iloc[0]
for i, u in fr.iterrows():
    s, cid = u.exploratory_set, u.canonical_unit_id
    if cid == u487 and s:
        alloc_log.append((cid, u.event_id, s, "", "D-02b: record 487 (aggregator page) removed from allocation"))
        fr.at[i, "exploratory_set"] = ""
    elif cid in pil and s in ("RELIABILITY", "FINAL_VALIDATION", "CALIBRATION"):
        alloc_log.append((cid, u.event_id, s, "", "D-06: pilot unit removed (DP-C1; calibration units must be fresh)"))
        fr.at[i, "exploratory_set"] = ""; fr.at[i, "anchor_example_eligible"] = "False"
    elif cid in pil and s == "TRAINING":
        fr.at[i, "anchor_example_eligible"] = "False"
        alloc_log.append((cid, u.event_id, s, s, "D-06: pilot unit kept in TRAINING, anchor flag off"))

# ---------------- D-06 option B: fill gaps per (set, event) to the Run A quota with next-ranked eligible units
pool_ok = lambda u: u.sampling_eligibility == "ELIGIBLE" and not u.exploratory_set and u.canonical_unit_id not in pil and u.canonical_unit_id != u487
short = []
for s in ["TRAINING", "CALIBRATION", "RELIABILITY", "FINAL_VALIDATION"]:
    for e in quota.index:
        have = ((fr.exploratory_set == s) & (fr.event_id == e)).sum(); need = int(quota.at[e, s]) - have
        if need <= 0:
            continue
        cand = fr[(fr.event_id == e) & fr.apply(pool_ok, axis=1)].sort_values("rank_key")
        take = cand.index[:need]
        for i in take:
            fr.at[i, "exploratory_set"] = s
            fr.at[i, "anchor_example_eligible"] = "True" if s in ("TRAINING", "CALIBRATION") else "False"
            alloc_log.append((fr.at[i, "canonical_unit_id"], e, "", s, f"D-06: next-ranked eligible unit in {e} fills {s} gap"))
        if len(take) < need:
            short.append((s, e, need - len(take)))
for i, u in fr.iterrows():
    if u.exploratory_set in ("TRAINING", "CALIBRATION"):
        fr.at[i, "allocation_status"] = "FIXED FOR ANNOTATION (D-06, 2026-11-22)"
    elif u.exploratory_set in ("RELIABILITY", "FINAL_VALIDATION"):
        fr.at[i, "allocation_status"] = "PROVISIONAL SIZE — FINAL SIZE AFTER PROTOCOL §6 (D-06)"
    else:
        fr.at[i, "allocation_status"] = "NOT ALLOCATED"
fr.loc[fr.canonical_unit_id == u487, "sampling_notes"] = fr.loc[fr.canonical_unit_id == u487, "sampling_notes"] + " | D-02b: excluded from allocation (aggregator page)"
al = pd.DataFrame(alloc_log, columns=["unit", "event", "set_before", "set_after", "reason"]); al.to_csv(OUT / "D06_allocation_changes.csv", index=False)
fr.to_csv(OUT / "sampling_frame_FINALISED_DRYRUN.csv", index=False)

# ---------------- checks
C = []
def ck(n, c, d=""): C.append((n, bool(c), str(d)[:200]))
recs_all = sorted(sum([x.split(";") for x in fr.record_ids], []), key=int)
# control: with R2 off, the line-based measure must reproduce the representatives that DP-U1 already chose in earlier batches
reeval = fr0[fr0.sampling_notes.str.contains("researcher review complete") & (fr0.sampling_eligibility == "ELIGIBLE") & (fr0.record_ids.str.contains(";"))]
ctrl = []
for u in reeval.itertuples():
    use = [r for r in u.record_ids.split(";") if usable(r)]
    pick = sorted(use, key=lambda r: (-words_r2(r, use_r2=False)[0], int(r)))[0]
    ctrl.append((u.canonical_unit_id, u.representative_record_id, pick))
ck(f"Control: with R2 off the measure reproduces all {len(ctrl)} DP-U1 representatives chosen in earlier batches (incl. DP-U1a unit)",
   all(a == b for _, a, b in ctrl) and len(ctrl) > 0, [c for c in ctrl if c[1] != c[2]])
ck("Fill convention of the Run A allocation verified (rank order TRAINING<CALIBRATION<RELIABILITY<FINAL_VALIDATION within event)", conv_ok)
ck("All 759 records in exactly one unit; 493 units; membership unchanged", recs_all == sorted(us.index, key=int) and len(fr) == 493 and (fr.record_ids == fr0.record_ids).all())
ck("Eligibility unchanged for every unit", (fr.sampling_eligibility == fr0.sampling_eligibility).all())
ck("No pilot unit in CALIBRATION, RELIABILITY or FINAL_VALIDATION", not fr[fr.canonical_unit_id.isin(pil) & fr.exploratory_set.isin(["CALIBRATION", "RELIABILITY", "FINAL_VALIDATION"])].shape[0])
ck("Pilot units in TRAINING: anchor flag False", (fr[fr.canonical_unit_id.isin(pil) & (fr.exploratory_set == "TRAINING")].anchor_example_eligible == "False").all())
ck("Unit with record 487 unallocated", fr.loc[fr.canonical_unit_id == u487, "exploratory_set"].iloc[0] == "")
ck("Every allocated unit ELIGIBLE", (fr[fr.exploratory_set != ""].sampling_eligibility == "ELIGIBLE").all())
ck("Every representative is a member and a usable copy (eligible units)", all(r.representative_record_id in r.record_ids.split(";") and usable(r.representative_record_id) for r in fr[fr.sampling_eligibility == "ELIGIBLE"].itertuples()))
ck("Sets disjoint (one set per unit)", fr.canonical_unit_id.is_unique)
ck("Per-event quotas met for every set (no shortfall)", not short, short)
ck("Anchor flag True exactly for non-pilot TRAINING/CALIBRATION units", ((fr.anchor_example_eligible == "True") == (fr.exploratory_set.isin(["TRAINING", "CALIBRATION"]) & ~fr.canonical_unit_id.isin(pil))).all())
cols = [c for c in fr0.columns if c not in ("representative_record_id", "rank_key", "exploratory_set", "anchor_example_eligible", "allocation_status", "sampling_notes")]
ck("No other column changed for any unit", fr[cols].equals(fr0[cols]))
kept = set(fr0[(fr0.exploratory_set != "") & ~fr0.canonical_unit_id.isin(pil) & (fr0.canonical_unit_id != u487)].canonical_unit_id)
ck("Every non-pilot allocated unit (except 487) keeps its set (option B)", all(fr.set_index("canonical_unit_id").at[u, "exploratory_set"] == fr0.set_index("canonical_unit_id").at[u, "exploratory_set"] for u in kept))
for n, c, d in C:
    print(("PASS " if c else "FAIL ") + n + ("" if c else f"  [{d}]"))
summ = {"sets_before": fr0.exploratory_set.replace("", "(none)").value_counts().to_dict(), "sets_after": fr.exploratory_set.replace("", "(none)").value_counts().to_dict(),
        "rep_units_checked": len(rep), "rep_changed": int(rep.changed.sum()), "rebuilt_rank_keys": rebuilt, "u487": u487, "shortfalls": short,
        "removals": int((al.set_after == "").sum()), "additions": int((al.set_before == "").sum()), "r2_patterns": R2}
json.dump(summ, open(OUT / "summary.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in summ.items() if k != "r2_patterns"}, ensure_ascii=False))
