"""Apply one batch of researcher Run A review decisions (blind decision + sealed AI check + final decision).

Inputs: a batch JSON (list of items, see below). Run A outputs are never modified; everything is written to
phase2_v1/06_run_A_amendments/ (files are never overwritten; outputs are versioned by batch name):
  RUN_A_REVIEW_DECISIONS.csv                      cumulative decision register (append; refuses duplicate items)
  unit_status_after_<BATCH>.csv                   record-level unit and review status after all decisions so far
  sampling_frame_PROVISIONAL_AMENDED_after_<BATCH>.csv   frame with decided units re-evaluated
  0X_*_REVIEW_FILLED_after_<BATCH>.xlsx           copies of the review packets with all decisions so far filled in
and appends AMD rows to RUN_A_AMENDMENTS.csv.

Checks (the batch is refused if any fails): sealed-file hashes; transitive consistency of pair decisions
(no IND/QUOTE/DIFF pair ends up inside one SAME-connected component); every item exists in a packet.

Version 6 (2026-11-22, TQ4, draft): text-quality addendum 02b (blind batch TQ4; items TQ4-01.. map to records via the
opened TQ4 mapping); decision_mode PRIOR_AI_JUDGMENT_EXPOSURE_NO_AI_CHECK (no AI file; ai fields NONE); units that are not
REVIEW_PENDING but contain records decided in this batch are re-evaluated: eligibility by the existing rule; an
existing usable representative is kept (R3), otherwise DP-U1 among usable copies; a unit that becomes ineligible
loses its provisional allocation (old set recorded in sampling_notes and the AMD row).
Version 5 (2026-11-22, AMR): pair-review addendum 01b (automatic-merge review items, read as PAIR items; every
record of an addendum item gets that item as a review item); explicit split step (a reviewed separate decision inside
one unit splits it into its SAME-connected parts, refused unless every pair of parts has a separating decision);
split parts rebuilt in the frame from the original unit row and re-evaluated (DP-U1 within each part); confirmed
algorithm merges keep their representative (researcher choice R3, 2026-11-22); register columns decision_mode and
provenance_note (existing rows are backfilled only from DECISION_MODE_BACKFILL.csv, which must cover every existing
item exactly once with a valid mode; values BLIND_RESEARCHER_PROC01 / PROC01_PRIOR_AI_SUMMARY_EXPOSURE /
PROC01_PRIOR_AI_JUDGMENT_EXPOSURE / RESEARCHER_AFTER_AI_RECOMMENDATION / AI_ASSISTED_RESEARCHER_APPROVED);
optional ai_key (lookup key in the AI file, default item_id); BE_ROOT override.
Version 4 (2026-11-21, before BATCH03 write): --dry-run; cumulative rebuild fix; MERGE_REVIEW_RECOMMENDED resolved when
reviewed SAME decisions connect the unit; DP-U1a: completeness = written-article words (appended transcripts excluded).
Version 2 (2026-11-21, before batch STORMS): a unit is ELIGIBLE if at least one included copy has text not rejected
by review (failed copies only cannot be representative); representative chosen by DP-U1 (longest body after
boilerplate removal, lowest record_id on ties); researcher-merged units are rebuilt in the frame with a new ID;
units whose algorithm merges are not covered by reviewed SAME decisions are labelled
ALGORITHM_MERGE_NOT_FULLY_REVIEWED. Version 1 produced the OSCARS outputs (no merges, no rejected text: unaffected).

Batch JSON item: {"item_id","blind_decision","blind_confidence","blind_rationale","final_decision",
"final_confidence","final_rationale","change_reason","ai_file","ai_sha256", optional "decision_mode", "provenance_note", "ai_key", "reviewer"}
(decision_mode other than BLIND_RESEARCHER_PROC01: blind fields are left empty and not validated)
Usage: python scripts/phase2_runA_apply_decisions.py BATCH_NAME batch.json REVIEWER YYYY-MM-DD
"""
import csv
import hashlib
import itertools
import json
import os
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
import importlib.util
_spec = importlib.util.spec_from_file_location("phase2_safe_backup", Path(__file__).resolve().parent / "phase2_safe_backup.py")
safe_backup_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(safe_backup_mod)   # loaded by explicit path: python -I isolation is kept
R = Path(os.environ["BE_ROOT"]) if os.environ.get("BE_ROOT") else Path(__file__).resolve().parents[1]
RA = R / "phase2_v1/02_finalization/run_A_01"
AM = R / "phase2_v1/06_run_A_amendments"
batch, items, reviewer, rdate = sys.argv[1], json.loads(Path(sys.argv[2]).read_text("utf-8")), sys.argv[3], sys.argv[4]
DRY_RUN = "--dry-run" in sys.argv[5:]   # compute and report everything, write nothing
_a = sys.argv[5:]
PAIR_ADD = Path(_a[_a.index("--pair-addendum") + 1]) if "--pair-addendum" in _a else None  # dry-run testing only
BACKFILL = Path(_a[_a.index("--backfill") + 1]) if "--backfill" in _a else None            # dry-run testing only
if (PAIR_ADD or BACKFILL) and not DRY_RUN:
    sys.exit("--pair-addendum / --backfill are only allowed with --dry-run")
REG = AM / "RUN_A_REVIEW_DECISIONS.csv"
OUTS = {"units": AM / f"unit_status_after_{batch}.csv", "frame": AM / f"sampling_frame_PROVISIONAL_AMENDED_after_{batch}.csv",
        "p": AM / f"01_PAIR_REVIEW_FILLED_after_{batch}.xlsx", "t": AM / f"02_TEXT_QUALITY_REVIEW_FILLED_after_{batch}.xlsx",
        "e": AM / f"03_EVENT_RELEVANCE_REVIEW_FILLED_after_{batch}.xlsx"}
for p in OUTS.values():
    if p.exists():
        sys.exit(f"Refusing to overwrite {p}")
PAIR = {"SAME": "SAME_UNDERLYING_ARTICLE", "IND": "SAME_EVENT_INDEPENDENT", "QUOTE": "QUOTATION_OR_PARTIAL_REUSE",
        "DIFF": "DIFFERENT", "UNRES": "UNRESOLVED"}
TQ = {"OK": "ACCEPTABLE_TEXT", "SHORT": "SHORT_TEXT", "PAYWALL": "PAYWALL_OR_TEASER", "LIVEBLOG": "LIVEBLOG_OR_ROUNDUP",
      "BOILER": "BOILERPLATE_CONTAMINATION", "CORRUPT": "CORRUPTED_TEXT", "UNRES": "UNRESOLVED"}
EV = {"REL": "RELEVANT_TO_ASSIGNED_EVENT", "NOTREL": "NOT_RELEVANT_TO_ASSIGNED_EVENT", "UNC": "UNCERTAIN"}
CONF = {"H": "HIGH", "M": "MEDIUM", "L": "LOW"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


P = RA / "review_packets"
pr = pd.read_excel(P / "01_PAIR_REVIEW_BLIND.xlsx", sheet_name=None, dtype=str)
tq = pd.read_excel(P / "02_TEXT_QUALITY_REVIEW.xlsx", sheet_name=None, dtype=str)
er = pd.read_excel(P / "03_EVENT_RELEVANCE_REVIEW.xlsx", sheet_name=None, dtype=str)
er_add = pd.read_excel(AM / "03b_EVENT_RELEVANCE_REVIEW_ADDENDUM.xlsx", sheet_name="Review", dtype=str)
PAIR_ADD = PAIR_ADD or AM / "01b_AUTOMATIC_MERGE_REVIEW_ADDENDUM.xlsx"
pr_add = pd.read_excel(PAIR_ADD, sheet_name="Review", dtype=str) if PAIR_ADD.exists() else pr["Review"].iloc[0:0]
prv = pd.concat([pr["Review"], pr_add], ignore_index=True)
TQ_ADD = AM / "02b_TEXT_QUALITY_REVIEW_ADDENDUM_BLIND.xlsx"
TQ_MAP = R / "reports/Phase2/run_A_ai_sealed_DO_NOT_OPEN_UNTIL_BATCH_DECIDED/TQ4_BLIND_MAPPING_SEALED.json"
tq_add = pd.read_excel(TQ_ADD, sheet_name="Review", dtype=str) if TQ_ADD.exists() else tq["Review"].iloc[0:0]
if len(tq_add):
    _m = json.loads(TQ_MAP.read_text("utf-8"))["items"]
    tq_add = tq_add.assign(item_id=["TQ4-" + b.split("-")[1] for b in tq_add.item_id],
                           record_ids=[_m[b]["record_ids"] for b in tq_add.item_id])
tqv = pd.concat([tq["Review"], tq_add[[c for c in tq["Review"].columns if c in tq_add.columns]]], ignore_index=True)
assert tqv.item_id.is_unique, "duplicate text-quality item_id across packet and addendum"
assert prv.pair_id.is_unique, "duplicate pair_id across pair packet and addendum"
erv = pd.concat([er["Review"], er_add], ignore_index=True)
itemrec = {}
for _, r in prv.iterrows():
    itemrec[r.pair_id] = ("PAIR", r.article_A_record_ids.split(";"), r.article_B_record_ids.split(";"))
for _, r in tqv.iterrows():
    itemrec[r.item_id] = ("TEXT_QUALITY", r.record_ids.split(";"), [])
for _, r in erv.iterrows():
    itemrec[r.item_id] = ("EVENT_RELEVANCE", r.record_ids.split(";"), [])

# ---------------- validate the batch
old = pd.read_csv(REG, dtype=str, keep_default_na=False) if REG.exists() else pd.DataFrame()
MODES = {"BLIND_RESEARCHER_PROC01", "PROC01_PRIOR_AI_SUMMARY_EXPOSURE", "PROC01_PRIOR_AI_JUDGMENT_EXPOSURE",
         "RESEARCHER_AFTER_AI_RECOMMENDATION", "AI_ASSISTED_RESEARCHER_APPROVED", "PRIOR_AI_JUDGMENT_EXPOSURE_NO_AI_CHECK"}
NO_AI = {"PRIOR_AI_JUDGMENT_EXPOSURE_NO_AI_CHECK"}
if len(old) and "decision_mode" not in old.columns:   # one-time backfill, only from the evidence file
    bf_path = BACKFILL or AM / "DECISION_MODE_BACKFILL.csv"
    if not bf_path.exists():
        sys.exit(f"Register has no decision_mode column and {bf_path} is missing")
    bf = pd.read_csv(bf_path, dtype=str, keep_default_na=False)
    if not bf.item_id.is_unique or sorted(bf.item_id) != sorted(old.item_id) or not set(bf.decision_mode) <= MODES             or (bf.provenance_note == "").any():
        sys.exit("Backfill file must cover every existing item exactly once with a valid decision_mode and a note")
    old["decision_mode"] = old.item_id.map(dict(zip(bf.item_id, bf.decision_mode)))
    old["provenance_note"] = old.item_id.map(dict(zip(bf.item_id, bf.provenance_note)))
done = set(old.item_id) if len(old) else set()
rows = []
for it in items:
    iid = it["item_id"]
    if iid not in itemrec:
        sys.exit(f"{iid} is not a Run A review item")
    if iid in done:
        sys.exit(f"{iid} already decided")
    kind = itemrec[iid][0]
    codes = {"PAIR": PAIR, "TEXT_QUALITY": TQ, "EVENT_RELEVANCE": EV}[kind]
    mode = it.get("decision_mode", "BLIND_RESEARCHER_PROC01")
    if mode in NO_AI:
        ai = {"decision": "NONE", "confidence": "NONE", "reason": "No AI check (researcher choice)"}
        it = dict(it, ai_file="NONE", ai_sha256="NONE")
    else:
        if sha(R / it["ai_file"]) != it["ai_sha256"]:
            sys.exit(f"Sealed AI file changed: {it['ai_file']}")
        ai = json.loads((R / it["ai_file"]).read_text("utf-8"))["recommendations"][it.get("ai_key", iid)]
    if mode not in MODES:
        sys.exit(f"{iid}: unknown decision_mode {mode}")
    blind = mode == "BLIND_RESEARCHER_PROC01"
    no_ai = mode in NO_AI
    rows.append({"item_id": iid, "item_type": kind, "records_a": ";".join(itemrec[iid][1]), "records_b": ";".join(itemrec[iid][2]),
                 "blind_decision": codes[it["blind_decision"]] if blind or no_ai else "",
                 "blind_confidence": CONF.get(it["blind_confidence"], "") if blind or no_ai else "",
                 "blind_rationale": it["blind_rationale"] if blind or no_ai else "NOT APPLICABLE: " + mode, "ai_recommendation": ai["decision"], "ai_confidence": ai["confidence"],
                 "ai_reason": ai["reason"], "ai_sealed_file": it["ai_file"], "ai_sealed_sha256": it["ai_sha256"],
                 "final_decision": codes[it["final_decision"]], "final_confidence": CONF.get(it["final_confidence"], ""),
                 "final_rationale": it["final_rationale"],
                 "changed_after_ai_check": ("YES" if it["final_decision"] != it["blind_decision"] else "NO") if blind and not no_ai else "NOT_APPLICABLE",
                 "change_reason": it.get("change_reason", ""), "reviewer": it.get("reviewer", reviewer), "review_date": rdate,
                 "batch": batch, "decision_mode": mode, "provenance_note": it.get("provenance_note", "")})
reg = pd.concat([old, pd.DataFrame(rows)], ignore_index=True)

# ---------------- transitive consistency of pair decisions
par = {}


def find(x):
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


pairs = reg[reg.item_type == "PAIR"]
for r in pairs.itertuples():
    for rec in (r.records_a + ";" + r.records_b).split(";"):
        find(rec)
    if r.final_decision == "SAME_UNDERLYING_ARTICLE":
        par[find(r.records_a.split(";")[0])] = find(r.records_b.split(";")[0])
for r in pairs.itertuples():   # groups on one side are identical bodies: always joined
    for side in (r.records_a, r.records_b):
        ids = side.split(";")
        for x in ids[1:]:
            par[find(x)] = find(ids[0])
bad = [r.item_id for r in pairs.itertuples() if r.final_decision in {"SAME_EVENT_INDEPENDENT", "QUOTATION_OR_PARTIAL_REUSE", "DIFFERENT"}
       and find(r.records_a.split(";")[0]) == find(r.records_b.split(";")[0])]
if bad:
    sys.exit(f"Contradictory pair decisions (separate pairs inside one SAME component): {bad}")

# ---------------- unit status
ds = pd.read_csv(RA / "dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", dtype=str, keep_default_na=False)
dec = dict(zip(reg.item_id, reg.final_decision))
add_pending = {"746": ["E029"], "748": ["E029"]}
for _, r in pr_add.iterrows():   # every record of an automatic-merge review item is reviewed by that item
    for x in (r.article_A_record_ids + ";" + r.article_B_record_ids).split(";"):
        add_pending.setdefault(x, []).append(r.pair_id)
for _, r in tq_add.iterrows():   # every record of a TQ4 item is reviewed by that item
    for x in r.record_ids.split(";"):
        add_pending.setdefault(x, []).append(r.item_id)
st = ds[["record_id", "event_id", "included_in_v0", "exact_cluster_id", "algorithm_unit_id", "unit_assignment_status", "review_pending_items"]].copy()
st["review_pending_items"] = [";".join([x for x in p.split(";") if x] + add_pending.get(r, []))
                              for r, p in zip(st.record_id, st.review_pending_items)]
# unit rebuild: SAME decisions merge units; separate decisions keep algorithm units (pair units only ever proposed
# merges; a reviewed separation of an algorithm-merged unit is handled below)
merged_units = pairs[pairs.final_decision == "SAME_UNDERLYING_ARTICLE"]
unit_of = dict(zip(st.record_id, st.algorithm_unit_id))
for r in merged_units.itertuples():
    a, b = unit_of[r.records_a.split(";")[0]], unit_of[r.records_b.split(";")[0]]
    if a != b:
        for rec, u in list(unit_of.items()):
            if u == b:
                unit_of[rec] = a
# explicit split step: a reviewed separate decision inside one unit splits it into its SAME-connected parts
SEP = {"SAME_EVENT_INDEPENDENT", "QUOTATION_OR_PARTIAL_REUSE", "DIFFERENT"}
sep_pairs = [r for r in pairs.itertuples() if r.final_decision in SEP
             and unit_of[r.records_a.split(";")[0]] == unit_of[r.records_b.split(";")[0]]]
split_log = []
for u in sorted({unit_of[r.records_a.split(";")[0]] for r in sep_pairs}):
    urecs = [x for x, v in unit_of.items() if v == u]
    comps = {}
    for x in urecs:
        comps.setdefault(find(x), []).append(x)
    seps = {frozenset((find(r.records_a.split(";")[0]), find(r.records_b.split(";")[0]))) for r in sep_pairs}
    for a, b in itertools.combinations(comps, 2):
        if frozenset((a, b)) not in seps:
            sys.exit(f"Split of {u} refused: parts {sorted(comps[a], key=int)} and {sorted(comps[b], key=int)} have no separating decision")
    for k, (_, mem) in enumerate(sorted(comps.items(), key=lambda kv: min(int(m) for m in kv[1]))):
        for m in mem:
            unit_of[m] = f"{u}#S{k}"
    split_log.append((u, [sorted(m, key=int) for m in comps.values()]))
# researcher-merged units get a new ID derived from their records (algorithm IDs are kept for unchanged units)
members = {}
for rec, u in unit_of.items():
    members.setdefault(u, []).append(rec)
alg_members = st.groupby("algorithm_unit_id").record_id.apply(set).to_dict()
rename = {}
for u, recs in members.items():
    if set(recs) != alg_members.get(u, set()):
        rename[u] = "U_R_" + hashlib.sha256(";".join(sorted(recs, key=int)).encode()).hexdigest()[:12]
st["unit_id_after_review"] = st.record_id.map(lambda r: rename.get(unit_of[r], unit_of[r]))
st["unit_changed"] = (st.unit_id_after_review != st.algorithm_unit_id).map({True: "YES", False: "NO"})
st["undecided_items"] = [";".join(i for i in p.split(";") if i and i not in dec) for p in st.review_pending_items]
st["decided_items"] = [";".join(f"{i}={dec[i]}" for i in p.split(";") if i and i in dec) for p in st.review_pending_items]
# merge coverage: every exact cluster of a multi-cluster unit must be connected by reviewed SAME decisions
mcov = {}
for u, g in st.groupby("unit_id_after_review"):
    cl = sorted(set(g.exact_cluster_id))
    mcov[u] = len(cl) < 2 or len({find(g[g.exact_cluster_id == c].record_id.iloc[0]) for c in cl}) == 1
# a Run A MERGE_REVIEW_RECOMMENDED marker is resolved once reviewed SAME decisions connect every cluster of the unit
st["undecided_items"] = [";".join(i for i in un.split(";") if i and not (i == "MERGE_REVIEW_RECOMMENDED" and mcov[uid]))
                         for un, uid in zip(st.undecided_items, st.unit_id_after_review)]
st["unit_review_status"] = ["REVIEW_PENDING" if u else
                            ("RESEARCHER_REVIEWED" if mcov[uid] else "ALGORITHM_MERGE_NOT_FULLY_REVIEWED") if p else
                            ("NO_REVIEW_ITEMS" if mcov[uid] else "ALGORITHM_MERGE_NOT_FULLY_REVIEWED")
                            for p, u, uid in zip(st.review_pending_items, st.undecided_items, st.unit_id_after_review)]


def record_ok(row):
    """Included in v0, text not rejected by review, event relevance not rejected by review."""
    d = [x for x in row.decided_items.split(";") if x]
    tq_ok = all(x.endswith("=ACCEPTABLE_TEXT") for x in d if x.startswith("T"))
    ev_ok = all(x.endswith("=RELEVANT_TO_ASSIGNED_EVENT") for x in d if x.startswith("E"))
    return row.included_in_v0 == "True", tq_ok, ev_ok


content = pd.read_csv(RA / "strategy_f_reproducible_run_02/cluster_texts_original_and_content_PROVISIONAL.csv", dtype=str,
                      keep_default_na=False).set_index("exact_cluster_id").content_text_for_similarity_only
srcmeta = pd.read_csv(R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv", dtype=str,
                      low_memory=False).set_index("record_id")
srctext = pd.read_csv(R / "data/processed/pilot_text_dataset_review_ready.csv", dtype=str, low_memory=False) \
    .drop_duplicates("url").set_index("url").text
# DP-U1a (2026-11-21): appended material of a different content format/product (e.g. a broadcast transcript) does not
# count toward completeness. A line starting with one of these markers begins such material; texts are not edited.
APPENDED_FORMAT = re.compile(r"^(Transcript:?|Audio transcript|Video transcript|Podcast transcript)\s*$", re.I | re.M)


def written_article_words(rid):
    """Words of the boilerplate-removed body, minus the words of appended different-format material."""
    total = len(content.get(srs.at[rid, "exact_cluster_id"], "").split())
    orig = str(srctext.get(srcmeta.at[rid, "url"], ""))
    m = APPENDED_FORMAT.search(orig)
    return total - (len(orig[m.start():].split()) if m else 0)


def debrand(h):
    h = str(h).strip()
    h = h.split(" | ")[0]
    return re.sub(r"\s+[–-]\s+[^–-]+$", "", h).strip().lower() if " – " in h or " - " in h else h.lower()


# ---------------- frame: rebuild merged units, re-evaluate units whose records are all reviewed
frame_prev = sorted(AM.glob("sampling_frame_PROVISIONAL_AMENDED*.csv"), key=lambda p: p.stat().st_mtime)[-1]
fr = pd.read_csv(frame_prev, dtype=str, keep_default_na=False)
fr0 = fr.copy()   # frame before this batch: source rows for rebuilt (merged or split) units
changed_units = []
for old_u, new_u in rename.items():
    recs = sorted(st[st.unit_id_after_review == new_u].record_id, key=int)
    if new_u in set(fr.canonical_unit_id):
        continue   # already rebuilt by an earlier batch (decisions are cumulative)
    # units currently in the frame that hold any of these records (algorithm or earlier researcher-merged units)
    absorbed = sorted({u for u, rid in zip(fr0.canonical_unit_id, fr0.record_ids) if set(rid.split(";")) & set(recs)})
    absorbed_rows = fr0[fr0.canonical_unit_id.isin(absorbed)]
    is_split = len(absorbed) == 1 and set(recs) < set(absorbed_rows.iloc[0].record_ids.split(";"))
    base = absorbed_rows.iloc[0].copy()
    base["canonical_unit_id"] = new_u
    base["record_ids"] = ";".join(recs)
    base["unit_n_records"] = str(len(recs))
    base["unit_n_records_included_in_v0"] = str(int((st[st.record_id.isin(recs)].included_in_v0 == "True").sum()))
    base["n_distinct_headlines"] = str(len({debrand(srcmeta.at[r, "title"]) for r in recs}))
    base["exploratory_set"] = ""
    base["anchor_example_eligible"] = "False"
    base["sampling_eligibility"] = "REVIEW_PENDING_NOT_YET_ELIGIBLE"
    base["sampling_notes"] = (f"{batch}: researcher-{'split' if is_split else 'merged'} unit from {', '.join(absorbed)}; "
                              "unallocated until frame finalisation")
    fr = pd.concat([fr[~fr.canonical_unit_id.isin(absorbed)], pd.DataFrame([base])], ignore_index=True)
    changed_units.append((new_u, base.record_ids, f"{'SPLIT' if is_split else 'MERGED'} from {'+'.join(absorbed)}"))
srs = st.set_index("record_id")
for i, u in fr.iterrows():
    g = st[st.unit_id_after_review == u.canonical_unit_id]
    if len(g) == 0 or u.sampling_eligibility != "REVIEW_PENDING_NOT_YET_ELIGIBLE":
        continue
    if (g.unit_review_status == "REVIEW_PENDING").any():
        continue
    checks = {r: record_ok(srs.loc[r].rename(r)) for r in g.record_id}
    usable = [r for r, (inc, tq_ok, ev_ok) in checks.items() if inc and tq_ok and ev_ok]
    if usable:
        new = "ELIGIBLE"
        # DP-U1: longest body after boilerplate removal among usable copies; lowest record_id breaks ties
        rep = sorted(usable, key=lambda r: (-written_article_words(r), int(r)))[0]
        fr.at[i, "representative_record_id"] = rep
    elif not any(c[0] for c in checks.values()):
        new = "INELIGIBLE_ALL_RECORDS_EXCLUDED_IN_V0"
    elif not any(c[0] and c[1] for c in checks.values()):
        new = "INELIGIBLE_TEXT_QUALITY"
    else:
        new = "INELIGIBLE_EVENT_RELEVANCE"
    if (g.unit_review_status == "ALGORITHM_MERGE_NOT_FULLY_REVIEWED").any():
        new_note = " (algorithm merge not fully covered by reviewed SAME decisions)"
    else:
        new_note = ""
    fr.at[i, "sampling_eligibility"] = new
    tq_items = [x for x in ";".join(g.decided_items).split(";") if x.startswith("T")]
    if tq_items:
        fr.at[i, "text_quality_status"] = "REVIEWED: " + ", ".join(dict.fromkeys(tq_items))
    fr.at[i, "sampling_notes"] = (fr.at[i, "sampling_notes"] + " | " if fr.at[i, "sampling_notes"] else "") + \
        f"{batch}: researcher review complete -> {new}; representative {fr.at[i, 'representative_record_id']}{new_note}"
    changed_units.append((u.canonical_unit_id, u.record_ids, new))

# units already decided (not REVIEW_PENDING) that contain records decided in this batch: re-evaluate (v6)
batch_recs_v6 = {x for r in rows for x in (r["records_a"] + ";" + r["records_b"]).split(";") if x}
reeval = []
for i, u in fr.iterrows():
    g = st[st.unit_id_after_review == u.canonical_unit_id]
    if not len(g) or not set(g.record_id) & batch_recs_v6 or u.canonical_unit_id in {x for x, _, _ in changed_units}:
        continue
    if u.sampling_eligibility in ("REVIEW_PENDING_NOT_YET_ELIGIBLE", "INELIGIBLE_ALL_RECORDS_EXCLUDED_IN_V0"):
        continue
    if not any(x.split("=")[0] in {r["item_id"] for r in rows} and x.startswith("T") for x in ";".join(g.decided_items).split(";") if x):
        continue   # only text-quality items of this batch trigger re-evaluation
    checks = {r: record_ok(srs.loc[r].rename(r)) for r in g.record_id}
    usable = [r for r, (inc, tq_ok, ev_ok) in checks.items() if inc and tq_ok and ev_ok]
    old_el, old_rep, old_set = u.sampling_eligibility, u.representative_record_id, u.exploratory_set
    if usable:
        new_el = "ELIGIBLE"
        rep_new = old_rep if old_rep in usable else sorted(usable, key=lambda r: (-written_article_words(r), int(r)))[0]
    elif not any(c[0] and c[1] for c in checks.values()):
        new_el, rep_new = "INELIGIBLE_TEXT_QUALITY", old_rep
    else:
        new_el, rep_new = "INELIGIBLE_EVENT_RELEVANCE", old_rep
    fr.at[i, "sampling_eligibility"] = new_el
    fr.at[i, "representative_record_id"] = rep_new
    tq_items = [x for x in ";".join(g.decided_items).split(";") if x.startswith("T")]
    fr.at[i, "text_quality_status"] = "REVIEWED: " + ", ".join(dict.fromkeys(tq_items))
    note = f"{batch}: re-evaluated after text-quality review -> {new_el}; representative {rep_new}"
    if new_el != "ELIGIBLE" and old_set:
        fr.at[i, "exploratory_set"] = ""
        note += f"; provisional allocation {old_set} removed (ineligible)"
    fr.at[i, "sampling_notes"] = (u.sampling_notes + " | " if u.sampling_notes else "") + note
    reeval.append((u.canonical_unit_id, u.record_ids, f"{old_el}/{old_set or '-'} -> {new_el}/{fr.at[i, 'exploratory_set'] or '-'}"))

# confirmed algorithm merges (R3: representative unchanged until frame finalisation)
batch_recs_all = {x for r in rows for x in (r["records_a"] + ";" + r["records_b"]).split(";") if x}
confirmed = []
for i, u in fr.iterrows():
    g = st[st.unit_id_after_review == u.canonical_unit_id]
    if (len(g) and set(g.record_id) & batch_recs_all and g.exact_cluster_id.nunique() > 1
            and (g.unit_review_status == "RESEARCHER_REVIEWED").all() and f"{batch}:" not in u.sampling_notes):
        fr.at[i, "sampling_notes"] = (u.sampling_notes + " | " if u.sampling_notes else "") + \
            f"{batch}: algorithm merge confirmed by reviewed SAME decisions; representative unchanged (R3)"
        confirmed.append(u.canonical_unit_id)

# ---------------- filled packet copies
def fill(book, sheet_key, idcol, mapping):
    df = book["Review"].copy()
    for r in reg.itertuples():
        if r.item_id in set(df[idcol]):
            m = df[idcol] == r.item_id
            for col, val in mapping(r).items():
                df.loc[m, col] = val
    out = dict(book)
    out["Review"] = df
    return out


filled = {
    "p": fill({"Instructions": pr["Instructions"], "Review": prv}, "Review", "pair_id", lambda r: {"decision": r.final_decision, "rationale": r.final_rationale,
                                                  "confidence": r.final_confidence, "reviewer": r.reviewer,
                                                  "review_date": r.review_date, "completed": "YES"}),
    "t": fill({"Instructions": tq["Instructions"], "Review": tqv}, "Review", "item_id", lambda r: {"quality_decision": r.final_decision, "rationale": r.final_rationale,
                                                  "completed": "YES"}),
    "e": fill({"Instructions": er["Instructions"], "Review": erv}, "Review", "item_id",
              lambda r: {"relevance_decision": r.final_decision, "rationale": r.final_rationale, "completed": "YES"}),
}

# ---------------- dry run: report the result without writing anything
if DRY_RUN:
    print(f"DRY RUN — nothing written. Items in batch: {len(rows)}")
    print("agreement with sealed AI (final, items with an AI check):", sum(r["final_decision"] == r["ai_recommendation"] for r in rows if r["ai_recommendation"] != "NONE"), "/", sum(r["ai_recommendation"] != "NONE" for r in rows),
          "| changed after AI check:", [r["item_id"] for r in rows if r["changed_after_ai_check"] == "YES"])
    batch_recs = sorted({x for r in rows for x in (r["records_a"] + ";" + r["records_b"]).split(";") if x}, key=int)
    units = sorted(set(st[st.record_id.isin(batch_recs)].unit_id_after_review))
    for u in units:
        g = st[st.unit_id_after_review == u]
        f = fr[fr.canonical_unit_id == u]
        fx = f.iloc[0] if len(f) else None
        print(f"\nUNIT {u}: records {';'.join(sorted(g.record_id, key=int))}")
        print(f"  algorithm units before: {sorted(set(g.algorithm_unit_id))} | changed: {sorted(set(g.unit_changed))}")
        print(f"  review status: {g.unit_review_status.value_counts().to_dict()} | undecided items: {sorted(set(';'.join(g.undecided_items).split(';')) - {''})}")
        print(f"  decided: {sorted(set(';'.join(g.decided_items).split(';')) - {''})}")
        if fx is not None:
            print(f"  frame: eligibility={fx.sampling_eligibility} | representative={fx.representative_record_id} | "
                  f"text_quality={fx.text_quality_status} | headlines={fx.n_distinct_headlines}")
    print("\nsplits:", split_log)
    print("confirmed merges (representative unchanged):", len(confirmed), confirmed)
    print("re-evaluated decided units:", reeval)
    print("\nframe eligibility after:", fr.sampling_eligibility.value_counts().to_dict(), "| units:", len(fr))
    if os.environ.get("BE_DRYRUN_EXPORT"):   # dry-run testing only: export computed tables outside the project
        ex = Path(os.environ["BE_DRYRUN_EXPORT"])
        reg.to_csv(ex / "dryrun_register.csv", index=False)
        st.to_csv(ex / "dryrun_unit_status.csv", index=False)
        fr.to_csv(ex / "dryrun_frame.csv", index=False)
    sys.exit(0)

# ---------------- write
AM.mkdir(exist_ok=True)
if REG.exists():   # collision-safe backup, verified before the register or any output is written
    try:
        reg_bk = safe_backup_mod.safe_backup(REG, AM, f"RUN_A_REVIEW_DECISIONS_before_{batch}")
    except Exception as e:
        sys.exit(f"Backup failed; nothing written: {e}")
    print("register backup:", reg_bk.relative_to(R).as_posix())
tmp = REG.with_suffix(".tmp")
with open(tmp, "w", encoding="utf-8", newline="") as fh:
    reg.to_csv(fh, index=False)
tmp.replace(REG)
with open(OUTS["units"], "x", encoding="utf-8", newline="") as fh:
    st.to_csv(fh, index=False)
with open(OUTS["frame"], "x", encoding="utf-8", newline="") as fh:
    fr.to_csv(fh, index=False)
for k in ("p", "t", "e"):
    with pd.ExcelWriter(OUTS[k], engine="openpyxl") as xw:
        for name, df in filled[k].items():
            df.to_excel(xw, sheet_name=name, index=False)
am = pd.read_csv(AM / "RUN_A_AMENDMENTS.csv", dtype=str, keep_default_na=False)
nid = len(am) + 1
am = pd.concat([am, pd.DataFrame([{
    "amendment_id": f"AMD-{nid:03d}", "decision_id": f"Run A batch {batch}", "date": rdate,
    "target_file": frame_prev.relative_to(R).as_posix(), "target_file_sha256": sha(frame_prev),
    "unit_or_item": ";".join(u for u, _, _ in changed_units), "records": ";".join(r for _, r, _ in changed_units),
    "change": "; ".join([f"{u}: REVIEW_PENDING -> {n}" for u, _, n in changed_units]
                        + [f"{u}: algorithm merge confirmed (representative unchanged)" for u in confirmed]
                        + [f"{u}: {c}" for u, _, c in reeval]) or "no frame change",
    "reason": f"Researcher decisions on {', '.join(reg[reg.batch == batch].item_id)}",
    "applied_in": OUTS["frame"].relative_to(R).as_posix()}])], ignore_index=True)
with open(AM / "RUN_A_AMENDMENTS.csv", "w", encoding="utf-8", newline="") as fh:
    am.to_csv(fh, index=False)

print(f"decisions recorded: {len(rows)} (register now {len(reg)})")
print("changed after AI check:", [r['item_id'] for r in rows if r['changed_after_ai_check'] == 'YES'])
print("agreement with sealed AI (final, items with an AI check):", sum(r["final_decision"] == r["ai_recommendation"] for r in rows if r["ai_recommendation"] != "NONE"), "/", sum(r["ai_recommendation"] != "NONE" for r in rows))
print("unit membership changes:", int((st.unit_changed == "YES").sum()))
print("units newly decided in frame:", changed_units)
print("frame eligibility:", fr.sampling_eligibility.value_counts().to_dict())
print("records RESEARCHER_REVIEWED:", int((st.unit_review_status == "RESEARCHER_REVIEWED").sum()),
      "| REVIEW_PENDING:", int((st.unit_review_status == "REVIEW_PENDING").sum()))
print("written:", *[p.relative_to(R).as_posix() for p in OUTS.values()], sep="\n  ")
