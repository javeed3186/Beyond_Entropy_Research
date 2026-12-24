"""Phase 2 v1 - Run A: human-review package, review-pending dataset and sampling frame.

PROVISIONAL — NOT HUMAN APPROVED.

Reads (never modifies):
  * Strategy F run 02 outputs (--run02)
  * Strategy F run 01 outputs (for the length-ratio change table)
  * Step 2 round-2 pair review workbook and its key (for the label mapping)
  * the Phase 2 source dataset and event_list.csv

Writes NEW folders inside --out and refuses to run if any of them exists:
  review_packets/                          blind workbooks (+ side-by-side HTML) for the researcher
  review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE/  why each item was selected; laist evidence
  analysis/                                length-ratio change tables, round-2 label mapping
  dataset/                                 CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv
  sampling/                                sampling frame with an EXPLORATORY allocation

No researcher decision is created. Every decision field is left blank.

Usage:
    python scripts/phase2_v1_runA_review_package.py [--run02 DIR] [--out DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUN_A = ROOT / "phase2_v1" / "02_finalization" / "run_A_01"
DEFAULT_RUN02 = RUN_A / "strategy_f_reproducible_run_02"
RUN01 = ROOT / "phase2_v1" / "01_units" / "strategy_f_reproducible_run_01"
ROUND2 = ROOT / "phase2_v1" / "01_units" / "pair_review_sheet_1.xlsx"
ROUND2_KEY = ROOT / "phase2_v1" / "01_units" / "pair_review_key.csv"
SOURCE = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
EVENTS = ROOT / "event_list.csv"

STATUS = "PROVISIONAL — NOT HUMAN APPROVED"
DATASET_STATUS = "CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING — PROVISIONAL — NOT HUMAN APPROVED"
SEED = 20261121
EXCEL_LIMIT = 32767

PAIR_DECISIONS = ["SAME_UNDERLYING_ARTICLE", "SAME_EVENT_INDEPENDENT", "QUOTATION_OR_PARTIAL_REUSE",
                  "DIFFERENT", "UNRESOLVED"]
QUALITY_DECISIONS = ["ACCEPTABLE_TEXT", "SHORT_TEXT", "PAYWALL_OR_TEASER", "LIVEBLOG_OR_ROUNDUP",
                     "BOILERPLATE_CONTAMINATION", "CORRUPTED_TEXT", "UNRESOLVED"]
RELEVANCE_DECISIONS = ["RELEVANT_TO_ASSIGNED_EVENT", "NOT_RELEVANT_TO_ASSIGNED_EVENT", "UNCERTAIN"]
CONFIDENCE = ["LOW", "MEDIUM", "HIGH"]
COMPLETED = ["NO", "YES"]

# Round-2 notes indicating partial reuse, embedding, or a judgement not based on the bodies.
AMBIGUOUS_NOTE_RE = re.compile(
    r"borderline|copies|copied|incorporat|embed|verbatim paragraphs|includes verbatim|live blog|"
    r"prepends|new lede|then has the same|only the headline shows|only the headline of|"
    r"went by the headline", re.IGNORECASE)
# Note: "only the headline(s) differ/are different" describes an identical copy and is deliberately
# NOT matched; "only the headline shows/of ... shows" means the judgement was not based on the body.

# PLACEHOLDER sizes for the exploratory allocation. They are NOT a sample-size decision;
# the reliability sample size must come from the Run C sample-size plan.
EXPLORATORY_SET_SIZES = [("TRAINING", 20), ("CALIBRATION", 40), ("RELIABILITY", 150),
                         ("FINAL_VALIDATION", 100)]

OUT_DIRS = ["review_packets", "review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE", "analysis",
            "dataset", "sampling"]


def tok(s) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(s).lower()))


def sha256_file(p: Path) -> str:
    d = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            d.update(chunk)
    return d.hexdigest()


def rank_key(unit_id: str) -> str:
    return hashlib.sha256(f"{SEED}|{unit_id}".encode()).hexdigest()


def to_csv(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue()


def write_workbook(path: Path, sheet: pd.DataFrame, instructions: list[tuple[str, str]],
                   dropdowns: dict[str, list[str]], widths: dict[str, int]):
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    for col in sheet.columns:
        if sheet[col].astype(str).str.len().max() > EXCEL_LIMIT:
            raise ValueError(f"{path.name}: column {col} exceeds the Excel cell limit")
    with pd.ExcelWriter(path, engine="openpyxl", mode="w") as xw:
        pd.DataFrame(instructions, columns=["Topic", "Guidance"]).to_excel(
            xw, sheet_name="Instructions", index=False)
        sheet.to_excel(xw, sheet_name="Review", index=False)
        ws = xw.sheets["Review"]
        n = len(sheet) + 1
        for i, col in enumerate(sheet.columns, start=1):
            letter = get_column_letter(i)
            ws.column_dimensions[letter].width = widths.get(col, 18)
            if col in dropdowns:
                dv = DataValidation(type="list", allow_blank=True,
                                    formula1='"' + ",".join(dropdowns[col]) + '"')
                ws.add_data_validation(dv)
                dv.add(f"{letter}2:{letter}{n}")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for cell in ws[1]:
            cell.font = Font(bold=True)
        ws.freeze_panes = "B2"
        wi = xw.sheets["Instructions"]
        wi.column_dimensions["A"].width = 28
        wi.column_dimensions["B"].width = 120
        for row in wi.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        xw.book.properties.creator = "phase2_v1_runA_review_package.py"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run02", default=str(DEFAULT_RUN02))
    ap.add_argument("--out", default=str(RUN_A))
    a = ap.parse_args()
    run02, out = Path(a.run02).resolve(), Path(a.out).resolve()
    existing = [d for d in OUT_DIRS if (out / d).exists()]
    if existing:
        print(f"REFUSING: output folders already exist in {out}: {existing}")
        return 1
    for p in (run02 / "canonical_unit_membership_PROVISIONAL.csv", RUN01 / "pairwise_evidence_PROVISIONAL.csv",
              ROUND2, ROUND2_KEY, SOURCE, EVENTS):
        if not p.exists():
            print(f"ERROR: missing input {p}")
            return 1

    # ---------------------------------------------------------------- load
    src = pd.read_csv(SOURCE, low_memory=False, dtype={"record_id": str})
    events = pd.read_csv(EVENTS, encoding="utf-8-sig").set_index("event_id")
    mem = pd.read_csv(run02 / "canonical_unit_membership_PROVISIONAL.csv", dtype={"record_id": str},
                      keep_default_na=False)
    units = pd.read_csv(run02 / "proposed_units_PROVISIONAL.csv", keep_default_na=False)
    pairs2 = pd.read_csv(run02 / "pairwise_evidence_PROVISIONAL.csv", keep_default_na=False)
    pairs1 = pd.read_csv(RUN01 / "pairwise_evidence_PROVISIONAL.csv", keep_default_na=False)
    mem1 = pd.read_csv(RUN01 / "canonical_unit_membership_PROVISIONAL.csv", dtype={"record_id": str},
                       keep_default_na=False)
    flags = pd.read_csv(run02 / "text_quality_flags_PROVISIONAL.csv", dtype={"rep_record_id": str},
                        keep_default_na=False)
    texts = pd.read_csv(run02 / "cluster_texts_original_and_content_PROVISIONAL.csv",
                        dtype={"rep_record_id": str}, keep_default_na=False)
    r2 = pd.read_excel(ROUND2, sheet_name="Pairs")[["review_item_id", "judgement", "notes"]]
    r2key = pd.read_csv(ROUND2_KEY)
    input_hashes = {p.relative_to(ROOT).as_posix(): sha256_file(p) for p in (
        SOURCE, EVENTS, ROUND2, ROUND2_KEY, RUN01 / "pairwise_evidence_PROVISIONAL.csv",
        RUN01 / "canonical_unit_membership_PROVISIONAL.csv")}
    for f in sorted(run02.iterdir()):
        input_hashes[f"<run02>/{f.name}"] = sha256_file(f)

    for p in (pairs1, pairs2):
        for c in ("same_event", "same_unit", "boilerplate_affected"):
            if c in p:
                p[c] = p[c].astype(str).eq("True")
    for c in ("included_in_v0", "manual_review"):
        mem[c] = mem[c].astype(str).eq("True")
    flags["flagged"] = flags["flagged"].astype(str).eq("True")
    for c in ("merge_review_recommended", "has_flagged_cluster"):
        units[c] = units[c].astype(str).eq("True")

    original = dict(zip(texts.exact_cluster_id, texts.original_text_unmodified))
    content = dict(zip(texts.exact_cluster_id, texts.content_text_for_similarity_only))
    cluster_records = mem.groupby("exact_cluster_id")["record_id"].apply(
        lambda s: sorted(s, key=int)).to_dict()
    cluster_event = mem.groupby("exact_cluster_id")["event_id"].first().to_dict()
    cluster_title = (mem.sort_values("record_id", key=lambda s: s.astype(int))
                        .groupby("exact_cluster_id")["title"].first().to_dict())
    flag_reason = dict(zip(flags.exact_cluster_id, flags.flag_reasons))
    unit_of = dict(zip(mem.exact_cluster_id, mem.unit_id))
    unit_info = units.set_index("unit_id")

    def ids(c):
        r = cluster_records[c]
        return ";".join(r)

    # ---------------------------------------------------------------- A. length-ratio change table
    key = ["cluster_a", "cluster_b"]
    j = pairs1[key + ["decision", "decision_reasons"]].merge(
        pairs2[key + ["rep_record_a", "rep_record_b", "event_a", "content_containment", "length_ratio",
                      "length_ratio_diagnostic", "decision", "decision_reasons", "same_unit"]],
        on=key, how="outer", suffixes=("_run01", "_run02"))
    changed = j[j.decision_run01 != j.decision_run02].copy()
    changed["record_ids_a"] = changed.cluster_a.map(ids)
    changed["record_ids_b"] = changed.cluster_b.map(ids)
    changed["flags_a"] = changed.cluster_a.map(flag_reason)
    changed["flags_b"] = changed.cluster_b.map(flag_reason)
    changed["change_reason"] = ("Run 01 withheld the merge only because of length asymmetry; run 02 "
                                "treats length ratio as a diagnostic (researcher decision 2026-11-21).")
    changed["merged_in_run02"] = changed.same_unit
    changed["human_review_required"] = True
    changed["human_review_reason"] = "Length asymmetry: possible excerpt, truncation or partial quotation."
    changed["status"] = STATUS
    changed = changed[["cluster_a", "cluster_b", "record_ids_a", "record_ids_b", "event_a",
                       "decision_run01", "decision_run02", "content_containment", "length_ratio",
                       "flags_a", "flags_b", "change_reason", "merged_in_run02",
                       "human_review_required", "human_review_reason", "status"]]

    u1 = mem1.groupby("unit_id")["exact_cluster_id"].apply(lambda s: frozenset(s)).to_dict()
    u2 = mem.groupby("unit_id")["exact_cluster_id"].apply(lambda s: frozenset(s)).to_dict()
    rec_u1 = dict(zip(mem1.record_id, mem1.unit_id))
    unit_changes = []
    for uid, members in sorted(u2.items()):
        prev = {u1[rec_u1[r]] for c in members for r in cluster_records[c]}
        if prev != {members}:
            unit_changes.append({
                "run02_unit_id": uid, "event_id": cluster_event[next(iter(members))],
                "run02_member_record_ids": ";".join(sorted((r for c in members for r in cluster_records[c]), key=int)),
                "run01_units": " | ".join(sorted(";".join(sorted((r for c in s for r in cluster_records[c]), key=int))
                                                 for s in prev)),
                "run02_n_records": sum(len(cluster_records[c]) for c in members),
                "merge_review_recommended": bool(unit_info.at[uid, "merge_review_recommended"]),
                "status": STATUS})
    unit_changes = pd.DataFrame(unit_changes)

    # ---------------------------------------------------------------- B. round-2 label mapping
    r2m = r2key.merge(r2, on="review_item_id")
    rows = []
    for r in r2m.itertuples():
        note = str(r.notes) if not pd.isna(r.notes) else ""
        amb = bool(AMBIGUOUS_NOTE_RE.search(note))
        if r.judgement == "SAME_TEXT_EDITED":
            new, status = ("UNRESOLVED_UNDER_NEW_CATEGORIES", "AMBIGUOUS_REVIEW_AGAIN") if amb else \
                          ("SAME_UNDERLYING_ARTICLE", "CLEAN")
        elif r.judgement in ("SAME_EVENT_INDEPENDENT", "DIFFERENT"):
            new = r.judgement
            status = "AMBIGUOUS_REVIEW_AGAIN" if amb else "CLEAN"
        else:
            new, status = "UNRESOLVED_UNDER_NEW_CATEGORIES", "AMBIGUOUS_REVIEW_AGAIN"
        m = AMBIGUOUS_NOTE_RE.search(note)
        rows.append({"round2_item_id": r.review_item_id, "cluster_1": r.side_1, "cluster_2": r.side_2,
                     "record_ids_1": ids(r.side_1), "record_ids_2": ids(r.side_2),
                     "round2_label_preserved": r.judgement, "proposed_new_label": new,
                     "mapping_status": status,
                     "mapping_reason": (f"Round-2 note contains '{m.group(0)}': possible partial reuse, "
                                        "embedding, or a judgement not based on the bodies") if amb else
                                       "Direct correspondence between old and new category",
                     "round2_note_preserved": note, "status": STATUS})
    mapping = pd.DataFrame(rows).sort_values("round2_item_id")

    # ---------------------------------------------------------------- C. pair review set
    sel = defaultdict(set)
    def add(a_, b_, reason):
        k = (a_, b_) if a_ < b_ else (b_, a_)
        sel[k].add(reason)
    for r in pairs2.itertuples():
        if r.decision == "MANUAL_REVIEW":
            add(r.cluster_a, r.cluster_b, "HELD_BACK_TEXT_QUALITY_FLAG")
        if r.decision == "BORDERLINE_MANUAL_REVIEW":
            add(r.cluster_a, r.cluster_b, "BORDERLINE_CONTAINMENT")
        if r.decision == "QUALIFYING_SPLIT_BY_COMPLETE_LINK":
            add(r.cluster_a, r.cluster_b, "COMPLETE_LINK_CONFLICT")
        if r.same_event and r.decision in ("QUALIFYING", "QUALIFYING_SPLIT_BY_COMPLETE_LINK") \
                and r.length_ratio_diagnostic == "LENGTH_ASYMMETRY":
            add(r.cluster_a, r.cluster_b, "LENGTH_ASYMMETRY_POSSIBLE_QUOTATION")
        if r.same_event and r.boilerplate_affected:
            add(r.cluster_a, r.cluster_b, "BOILERPLATE_AFFECTED_SIMILARITY")
    for r in changed.itertuples():
        add(r.cluster_a, r.cluster_b, "CHANGED_BY_LENGTH_RATIO_DECISION")
    for r in mapping[mapping.mapping_status == "AMBIGUOUS_REVIEW_AGAIN"].itertuples():
        add(r.cluster_1, r.cluster_2, f"ROUND2_AMBIGUOUS_UNDER_NEW_CATEGORIES:{r.round2_item_id}")
    pair_keys = sorted(sel)
    rng = random.Random(SEED)
    rng.shuffle(pair_keys)
    pevid = pairs2.set_index(["cluster_a", "cluster_b"])
    pair_rows, pair_key_rows = [], []
    for i, (ca, cb) in enumerate(pair_keys, start=1):
        a_, b_ = (ca, cb) if rng.random() < 0.5 else (cb, ca)
        pid = f"P{i:03d}"
        pair_rows.append({
            "pair_id": pid,
            "article_A_record_ids": ids(a_), "article_A_headline": cluster_title[a_],
            "article_A_text": original[a_],
            "article_B_record_ids": ids(b_), "article_B_headline": cluster_title[b_],
            "article_B_text": original[b_],
            "decision": "", "rationale": "", "confidence": "", "reviewer": "", "review_date": "",
            "completed": "NO"})
        ev = pevid.loc[(ca, cb)] if (ca, cb) in pevid.index else None
        pair_key_rows.append({
            "pair_id": pid, "cluster_A": a_, "cluster_B": b_, "event_id": cluster_event[a_],
            "selection_reasons": ";".join(sorted(sel[(ca, cb)])),
            "run02_decision": None if ev is None else ev["decision"],
            "run02_same_unit": None if ev is None else bool(ev["same_unit"]),
            "content_containment": None if ev is None else ev["content_containment"],
            "raw_containment": None if ev is None else ev["raw_containment"],
            "length_ratio": None if ev is None else ev["length_ratio"],
            "flags_A": flag_reason.get(a_, ""), "flags_B": flag_reason.get(b_, ""),
            "status": STATUS})
    pair_sheet, pair_key = pd.DataFrame(pair_rows), pd.DataFrame(pair_key_rows)

    # ---------------------------------------------------------------- D. text-quality review set
    fl = flags[flags.flagged].copy()
    fl["_rank"] = fl.exact_cluster_id.map(rank_key)
    fl = fl.sort_values("_rank")
    tq_rows, tq_key = [], []
    for i, r in enumerate(fl.itertuples(), start=1):
        tid = f"T{i:03d}"
        tq_rows.append({"item_id": tid, "record_ids": ids(r.exact_cluster_id), "event_id": r.event_id,
                        "headline": cluster_title[r.exact_cluster_id], "full_text": original[r.exact_cluster_id],
                        "quality_decision": "", "rationale": "", "completed": "NO"})
        tq_key.append({"item_id": tid, "exact_cluster_id": r.exact_cluster_id,
                       "automatic_flag_reasons": r.flag_reasons, "tokens_content": r.tokens_content,
                       "boilerplate_token_share": r.boilerplate_token_share, "status": STATUS})
    tq_sheet, tq_key = pd.DataFrame(tq_rows), pd.DataFrame(tq_key)

    # ---------------------------------------------------------------- E. event-relevance review set
    kw = {e: [tok(k) for k in str(events.at[e, "keywords"]).split(",") if tok(k) not in ("", "2025", "2026")]
          for e in events.index}
    srcai = dict(zip(src.record_id, src.event_relevance_assessment_ai))
    inc_clusters = mem[mem.included_in_v0].groupby("exact_cluster_id")["record_id"].apply(list).to_dict()
    er_sel = defaultdict(set)
    for c, recs in inc_clusters.items():
        e = cluster_event[c]
        hay = " " + tok(cluster_title[c]) + " " + tok(content[c]) + " "
        if not any((" " + k + " ") in hay for k in kw[e]):
            er_sel[c].add("NO_EVENT_KEYWORD_MATCH_AFTER_BOILERPLATE_REMOVAL")
        for rr in recs:
            if srcai.get(rr) != "supported_by_title_body_cues":
                er_sel[c].add(f"V0_AI_RELEVANCE_ASSESSMENT:{srcai.get(rr)}")
    er_clusters = sorted(er_sel, key=rank_key)
    er_rows, er_key = [], []
    for i, c in enumerate(er_clusters, start=1):
        e = cluster_event[c]
        eid = f"E{i:03d}"
        er_rows.append({"item_id": eid, "record_ids": ids(c), "assigned_event_id": e,
                        "assigned_event_name": events.at[e, "event_name"],
                        "assigned_event_anchor_date": events.at[e, "anchor_date"],
                        "headline": cluster_title[c], "full_text": original[c],
                        "relevance_decision": "", "rationale": "", "completed": "NO"})
        er_key.append({"item_id": eid, "exact_cluster_id": c, "selection_reasons": ";".join(sorted(er_sel[c])),
                       "event_keywords_used": ";".join(kw[e]), "status": STATUS})
    er_sheet, er_key = pd.DataFrame(er_rows), pd.DataFrame(er_key)

    # ---------------------------------------------------------------- F. laist evidence (key folder)
    laist_ids = ["459", "460", "461"]
    lc = {r: mem.loc[mem.record_id == r, "exact_cluster_id"].iloc[0] for r in laist_ids}
    def common_suffix_len(x, y):
        n = 0
        while n < min(len(x), len(y)) and x[-1 - n] == y[-1 - n]:
            n += 1
        return n
    raw = {r: original[lc[r]] for r in laist_ids}
    suf = min(common_suffix_len(raw["459"], raw["460"]), common_suffix_len(raw["459"], raw["461"]),
              common_suffix_len(raw["460"], raw["461"]))
    lpairs = pairs2[pairs2.cluster_a.isin(lc.values()) & pairs2.cluster_b.isin(lc.values())]
    lpair_ids = pair_key[pair_key.cluster_A.isin(lc.values()) & pair_key.cluster_B.isin(lc.values())].pair_id.tolist()
    ltq = tq_key[tq_key.exact_cluster_id.isin(lc.values())].item_id.tolist()
    ler = er_key[er_key.exact_cluster_id.isin(lc.values())].item_id.tolist()
    kwE006 = kw["E006"]
    laist_md = ["# laist.com records 459–461 — evidence (open only after the blind review)", "",
                f"**{STATUS}**", "",
                "## Where these records appear in the blind packets", "",
                f"- Pair review items: {', '.join(lpair_ids) or 'none'}",
                f"- Text-quality items: {', '.join(ltq) or 'none'}",
                f"- Event-relevance items: {', '.join(ler) or 'none'}", "",
                "## Verified facts", "",
                "| Record | Title | Total characters | Article-specific leading characters | Shared trailing block (characters) | E006 keyword found |",
                "|---|---|---:|---:|---:|---|"]
    for r in laist_ids:
        lead = len(raw[r]) - suf
        hay = " " + tok(cluster_title[lc[r]]) + " " + tok(content[lc[r]]) + " "
        laist_md.append(f"| {r} | {cluster_title[lc[r]]} | {len(raw[r]):,} | {lead:,} | {suf:,} | "
                        f"{'yes' if any((' '+k+' ') in hay for k in kwE006) else 'no'} |")
    laist_md += ["", f"The three bodies end with an identical block of **{suf:,} characters**. "
                 "Only the leading part of each body differs.", "",
                 "Pairwise similarity among the three (Strategy F run 02):", "",
                 "| Pair | Raw containment | Content containment (boilerplate removed) | Run 02 decision |",
                 "|---|---:|---:|---|"]
    for r in lpairs.itertuples():
        laist_md.append(f"| {r.rep_record_a}–{r.rep_record_b} | {r.raw_containment:.3f} | "
                        f"{r.content_containment:.3f} | {r.decision} |")
    laist_md += ["", "## Article-specific opening of each record (first 600 characters)", ""]
    for r in laist_ids:
        laist_md += [f"### Record {r} — {cluster_title[lc[r]]}", "", "```",
                     raw[r][:600].strip(), "```", ""]
    laist_md += ["## Start of the shared trailing block (first 600 characters)", "", "```",
                 raw["459"][len(raw["459"]) - suf:][:600].strip(), "```", "",
                 "## Interpretation boundary", "",
                 "These facts show that the high raw similarity comes from shared page content. They do not "
                 "decide whether each record is a distinct article, whether it is relevant to E006, or whether "
                 "the extraction is usable. Those are researcher decisions in the blind packets.", ""]

    # ---------------------------------------------------------------- G. review-pending dataset
    pending = defaultdict(set)
    for r in pair_key.itertuples():
        pending[r.cluster_A].add(r.pair_id)
        pending[r.cluster_B].add(r.pair_id)
    for r in tq_key.itertuples():
        pending[r.exact_cluster_id].add(r.item_id)
    for r in er_key.itertuples():
        pending[r.exact_cluster_id].add(r.item_id)
    unit_pending = defaultdict(set)
    for c, items in pending.items():
        unit_pending[unit_of[c]].update(items)
    for uid in units[units.merge_review_recommended].unit_id:
        unit_pending[uid].add("MERGE_REVIEW_RECOMMENDED")

    ds = mem.merge(src[["record_id", "full_article_text"]], on="record_id", how="left")
    ds["algorithm_unit_id"] = ds.unit_id
    ds["algorithm_unit_type"] = ds.unit_type
    ds["algorithm_unit_n_records"] = ds.unit_n_records
    ds["algorithm_proposal_source"] = "STRATEGY_F_RUN_02 (computational; not human approved)"
    ds["review_pending_items"] = ds.unit_id.map(lambda u: ";".join(sorted(unit_pending.get(u, set()))))
    ds["unit_assignment_status"] = ds.review_pending_items.map(
        lambda s: "REVIEW_PENDING" if s else "PROVISIONAL_ALGORITHM_PROPOSAL")
    ds["researcher_unit_decision"] = ""
    ds["researcher_decision_source"] = "NONE"
    ds["researcher_decision_date"] = ""
    ds["v0_eligibility_provenance"] = "AI-assisted v0 decision (Phase 2 v0); not re-reviewed in Run A"
    ds["status"] = DATASET_STATUS
    dataset = ds[["record_id", "event_id", "domain", "url", "title", "final_eligibility_decision",
                  "included_in_v0", "v0_eligibility_provenance", "exact_cluster_id", "exact_cluster_size",
                  "algorithm_unit_id", "algorithm_unit_type", "algorithm_unit_n_records",
                  "algorithm_proposal_source", "cluster_flag_reasons", "unit_assignment_status",
                  "review_pending_items", "researcher_unit_decision", "researcher_decision_source",
                  "researcher_decision_date", "full_article_text", "status"]] \
        .rename(columns={"full_article_text": "source_text_unmodified",
                         "final_eligibility_decision": "v0_final_eligibility_decision"})

    # ---------------------------------------------------------------- H. sampling frame
    fr = []
    for uid, g in mem.groupby("unit_id"):
        inc = g[g.included_in_v0]
        rep = min(inc.record_id, key=int) if len(inc) else min(g.record_id, key=int)
        flagged_u = bool(unit_info.at[uid, "has_flagged_cluster"])
        if len(inc) == 0:
            elig = "INELIGIBLE_ALL_RECORDS_EXCLUDED_IN_V0"
        elif unit_pending.get(uid):
            elig = "REVIEW_PENDING_NOT_YET_ELIGIBLE"
        else:
            elig = "ELIGIBLE"
        fr.append({"canonical_unit_id": uid, "record_ids": ";".join(sorted(g.record_id, key=int)),
                   "representative_record_id": rep, "event_id": g.event_id.iloc[0],
                   "unit_n_records": len(g), "unit_n_records_included_in_v0": len(inc),
                   "n_distinct_headlines": g.title.map(tok).nunique(),
                   "text_quality_status": "FLAGGED" if flagged_u else "NOT_FLAGGED",
                   "inclusion_status": "INCLUDED" if len(inc) == len(g) else
                                       ("PARTLY_INCLUDED" if len(inc) else "EXCLUDED"),
                   "sampling_eligibility": elig, "sampling_stratum": g.event_id.iloc[0],
                   "rank_key": rank_key(uid),
                   "sampling_notes": "; ".join(sorted(unit_pending.get(uid, set())))})
    frame = pd.DataFrame(fr).sort_values(["sampling_stratum", "rank_key"]).reset_index(drop=True)
    eligible = frame[frame.sampling_eligibility == "ELIGIBLE"]
    remaining = {e: list(gr.canonical_unit_id) for e, gr in eligible.groupby("sampling_stratum")}
    assign = {}
    for set_name, size in EXPLORATORY_SET_SIZES:
        pool = sum(len(v) for v in remaining.values())
        size = min(size, pool)
        quotas = {e: size * len(v) / pool for e, v in remaining.items()} if pool else {}
        base = {e: int(q) for e, q in quotas.items()}
        left = size - sum(base.values())
        for e in sorted(quotas, key=lambda e: (-(quotas[e] - base[e]), e))[:left]:
            base[e] += 1
        for e, k in base.items():
            for uid in remaining[e][:k]:
                assign[uid] = set_name
            remaining[e] = remaining[e][k:]
    frame["exploratory_set"] = frame.canonical_unit_id.map(assign).fillna("")
    frame["anchor_example_eligible"] = frame.exploratory_set.isin(["TRAINING", "CALIBRATION"])
    frame["allocation_status"] = "EXPLORATORY — PLACEHOLDER SIZES — NOT THE FINAL RESEARCH SAMPLE"
    frame["status"] = STATUS

    # ---------------------------------------------------------------- validation
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), str(detail)))
    check("dataset has 759 records, unique IDs", len(dataset) == 759 and dataset.record_id.is_unique)
    check("dataset IDs equal source IDs", sorted(dataset.record_id) == sorted(src.record_id))
    srct = dict(zip(src.record_id, src.full_article_text.fillna("")))
    check("dataset source text identical to source",
          all(srct[r] == ("" if pd.isna(t) else t) for r, t in zip(dataset.record_id, dataset.source_text_unmodified)))
    se = dict(zip(src.record_id, src.event_id)); sx = dict(zip(src.record_id, src.final_eligibility_decision))
    check("event assignments preserved", all(se[r] == e for r, e in zip(dataset.record_id, dataset.event_id)))
    check("v0 eligibility preserved", all(sx[r] == e for r, e in
                                          zip(dataset.record_id, dataset.v0_final_eligibility_decision)))
    check("no researcher decisions in dataset",
          dataset.researcher_unit_decision.eq("").all() and dataset.researcher_decision_source.eq("NONE").all())
    for name, sh, cols in (("pair", pair_sheet, ["decision", "rationale", "confidence", "reviewer", "review_date"]),
                           ("text-quality", tq_sheet, ["quality_decision", "rationale"]),
                           ("event-relevance", er_sheet, ["relevance_decision", "rationale"])):
        check(f"{name} packet decision fields blank", all(sh[c].eq("").all() for c in cols))
        check(f"{name} packet completed = NO", sh.completed.eq("NO").all())
    leak_re = re.compile(r"containment|jaccard|threshold|qualifying|manual_review|borderline|length_ratio|"
                         r"asymmetry|flag|algorithm|run02|strategy|unit_id|cluster", re.IGNORECASE)
    for name, sh in (("pair", pair_sheet), ("text-quality", tq_sheet), ("event-relevance", er_sheet)):
        check(f"{name} packet column names reveal no algorithm information",
              not [c for c in sh.columns if leak_re.search(c)], [c for c in sh.columns if leak_re.search(c)])
    check("every pair packet item is same-event", all(cluster_event[a_] == cluster_event[b_]
                                                       for a_, b_ in zip(pair_key.cluster_A, pair_key.cluster_B)))
    sets = {s: set(frame.loc[frame.exploratory_set == s, "canonical_unit_id"]) for s, _ in EXPLORATORY_SET_SIZES}
    check("training ∩ reliability empty", not (sets["TRAINING"] & sets["RELIABILITY"]))
    check("calibration ∩ reliability empty", not (sets["CALIBRATION"] & sets["RELIABILITY"]))
    check("reliability ∩ final validation empty", not (sets["RELIABILITY"] & sets["FINAL_VALIDATION"]))
    check("training ∩ calibration ∩ final validation pairwise empty",
          not (sets["TRAINING"] & sets["CALIBRATION"]) and not (sets["TRAINING"] & sets["FINAL_VALIDATION"])
          and not (sets["CALIBRATION"] & sets["FINAL_VALIDATION"]))
    check("anchor-eligible units never in reliability or final validation",
          not frame[frame.anchor_example_eligible & frame.exploratory_set.isin(["RELIABILITY", "FINAL_VALIDATION"])].shape[0])
    check("only ELIGIBLE units allocated", frame[frame.exploratory_set != ""].sampling_eligibility.eq("ELIGIBLE").all())
    check("sampling frame covers every unit exactly once", frame.canonical_unit_id.is_unique and
          set(frame.canonical_unit_id) == set(mem.unit_id))
    check("sampling frame covers all 759 records",
          sorted(r for s in frame.record_ids for r in s.split(";")) == sorted(src.record_id))
    if not all(c[1] for c in checks):
        print("VALIDATION FAILED — nothing written.")
        for n, ok, d in checks:
            print(f"  {'PASS' if ok else 'FAIL'} {n} {d}")
        return 1

    # ---------------------------------------------------------------- write
    for d in OUT_DIRS:
        (out / d).mkdir(parents=True, exist_ok=False)
    def w(rel, text):
        with (out / rel).open("x", encoding="utf-8", newline="") as fh:
            fh.write(text)

    pair_instr = [
        ("Purpose", "Decide, for each pair of articles, how the two texts relate. Your decisions define the canonical article units."),
        ("SAME_UNDERLYING_ARTICLE", "Both are versions of the same written article: identical, trimmed, re-headlined, lightly edited or updated (for example a wire story and its later update)."),
        ("SAME_EVENT_INDEPENDENT", "Same event, but each text was written separately. Sharing quotes, figures or official statements does not make them the same article."),
        ("QUOTATION_OR_PARTIAL_REUSE", "One article quotes or incorporates a passage of the other but is otherwise its own article (for example an explainer that pastes one wire paragraph, or a live blog that embeds a dispatch)."),
        ("DIFFERENT", "Different stories."),
        ("UNRESOLVED", "The supplied text does not allow a defensible decision. Explain why in the rationale."),
        ("How to read", "Open 01_PAIR_REVIEW_SIDE_BY_SIDE.html in a browser to read both texts next to each other. Record decisions in this workbook only."),
        ("Ignore page clutter", "Subscription boxes, newsletter prompts, related-story links and site menus are not article content."),
        ("Fields", "decision (drop-down), rationale (one or two sentences), confidence (LOW/MEDIUM/HIGH), reviewer (your name or initials), review_date (YYYY-MM-DD), completed (set to YES when the row is finished)."),
        ("Rules", "Read the full texts. Do not use AI tools or summaries. Do not open the review_keys folder, the dataset or the analysis folder until every row is completed."),
    ]
    write_workbook(out / "review_packets" / "01_PAIR_REVIEW_BLIND.xlsx", pair_sheet, pair_instr,
                   {"decision": PAIR_DECISIONS, "confidence": CONFIDENCE, "completed": COMPLETED},
                   {"pair_id": 9, "article_A_record_ids": 16, "article_A_headline": 30, "article_A_text": 70,
                    "article_B_record_ids": 16, "article_B_headline": 30, "article_B_text": 70,
                    "decision": 28, "rationale": 40})
    tq_instr = [
        ("Purpose", "Decide whether each text is usable article text, and if not, what the problem is."),
        ("ACCEPTABLE_TEXT", "A coherent article body that can be annotated."),
        ("SHORT_TEXT", "Too short to judge presentation features defensibly."),
        ("PAYWALL_OR_TEASER", "Mostly a paywall prompt or a teaser of a longer article."),
        ("LIVEBLOG_OR_ROUNDUP", "A rolling live page or a roundup of several stories, not a single article."),
        ("BOILERPLATE_CONTAMINATION", "The body is dominated by unrelated page content."),
        ("CORRUPTED_TEXT", "Garbled, mis-encoded or unreadable text."),
        ("UNRESOLVED", "Cannot decide; explain why."),
        ("Blindness limitation", "This review is only partly blind: every record here was selected because something may be wrong with its text, and the problem may be visible."),
        ("Rules", "Read the full text. No AI tools. Do not open the review_keys folder until finished."),
    ]
    write_workbook(out / "review_packets" / "02_TEXT_QUALITY_REVIEW.xlsx", tq_sheet, tq_instr,
                   {"quality_decision": QUALITY_DECISIONS, "completed": COMPLETED},
                   {"item_id": 9, "record_ids": 16, "headline": 34, "full_text": 100, "quality_decision": 28,
                    "rationale": 40})
    er_instr = [
        ("Purpose", "Decide whether each article is substantively about the event it is assigned to."),
        ("RELEVANT_TO_ASSIGNED_EVENT", "The assigned event is a substantive subject of the article, not a passing mention."),
        ("NOT_RELEVANT_TO_ASSIGNED_EVENT", "The article is about something else, or mentions the event only in passing."),
        ("UNCERTAIN", "Cannot decide from the text; explain why."),
        ("Blindness limitation", "Partly blind: the records were selected because their relevance may be doubtful."),
        ("Rules", "Judge from the text against the event name and date shown. No AI tools. Do not open the review_keys folder until finished."),
    ]
    write_workbook(out / "review_packets" / "03_EVENT_RELEVANCE_REVIEW.xlsx", er_sheet, er_instr,
                   {"relevance_decision": RELEVANCE_DECISIONS, "completed": COMPLETED},
                   {"item_id": 9, "record_ids": 16, "assigned_event_name": 30, "headline": 34,
                    "full_text": 100, "relevance_decision": 30, "rationale": 40})

    def esc(t):
        return html.escape("" if t is None else str(t))
    parts = ["<!doctype html><html><head><meta charset='utf-8'><title>Pair review — side by side</title>",
             "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:16px;color:#111;background:#fff}"
             ".pair{border-top:3px solid #444;margin-top:28px;padding-top:8px}"
             ".cols{display:flex;gap:16px}.col{flex:1;min-width:0}"
             ".txt{white-space:pre-wrap;border:1px solid #bbb;padding:8px;max-height:70vh;overflow:auto;font-size:14px}"
             "h2{margin:4px 0}h3{margin:6px 0;font-size:15px}.ids{color:#555;font-size:12px}"
             "nav a{margin-right:6px}</style></head><body>",
             "<h1>Pair review — side-by-side reading copy</h1>",
             "<p>Read-only copy of <b>01_PAIR_REVIEW_BLIND.xlsx</b>. Record your decisions in the workbook, "
             "not here. Ignore subscription boxes, menus and related-story links.</p><nav>"]
    parts += [f"<a href='#{r['pair_id']}'>{r['pair_id']}</a>" for r in pair_rows]
    parts.append("</nav>")
    for r in pair_rows:
        parts.append(f"<div class='pair' id='{r['pair_id']}'><h2>{r['pair_id']}</h2><div class='cols'>")
        for s in ("A", "B"):
            parts.append(f"<div class='col'><h3>Article {s}: {esc(r[f'article_{s}_headline'])}</h3>"
                         f"<div class='ids'>Record IDs: {esc(r[f'article_{s}_record_ids'])}</div>"
                         f"<div class='txt'>{esc(r[f'article_{s}_text'])}</div></div>")
        parts.append("</div></div>")
    parts.append("</body></html>\n")
    w("review_packets/01_PAIR_REVIEW_SIDE_BY_SIDE.html", "".join(parts))

    kd = "review_keys_DO_NOT_OPEN_UNTIL_REVIEW_DONE"
    w(f"{kd}/pair_review_key.csv", to_csv(pair_key))
    w(f"{kd}/text_quality_review_key.csv", to_csv(tq_key))
    w(f"{kd}/event_relevance_review_key.csv", to_csv(er_key))
    w(f"{kd}/LAIST_459_461_EVIDENCE.md", "\n".join(laist_md))
    w("analysis/length_ratio_changed_pair_decisions.csv", to_csv(changed))
    w("analysis/length_ratio_changed_units.csv", to_csv(unit_changes))
    w("analysis/round2_label_mapping.csv", to_csv(mapping))
    w("dataset/CANONICAL_UNITS_RESEARCHER_REVIEW_PENDING.csv", to_csv(dataset))
    w("sampling/sampling_frame_PROVISIONAL.csv", to_csv(frame))

    summary = {
        "status": STATUS, "seed": SEED, "input_hashes": input_hashes,
        "pair_review_items": len(pair_sheet),
        "pair_selection_reason_counts": pd.Series([x for s in pair_key.selection_reasons for x in s.split(";")])
            .str.replace(r":R\d+$", "", regex=True).value_counts().sort_index().to_dict(),
        "text_quality_items": len(tq_sheet),
        "text_quality_flag_counts": pd.Series([x for s in tq_key.automatic_flag_reasons for x in s.split(";")])
            .value_counts().sort_index().to_dict(),
        "event_relevance_items": len(er_sheet),
        "event_relevance_reason_counts": pd.Series([x.split(":")[0] for s in er_key.selection_reasons for x in s.split(";")])
            .value_counts().sort_index().to_dict(),
        "length_ratio_changed_pairs": len(changed), "length_ratio_changed_units": len(unit_changes),
        "round2_mapping": mapping.mapping_status.value_counts().to_dict(),
        "round2_ambiguous_items": mapping[mapping.mapping_status != "CLEAN"].round2_item_id.tolist(),
        "dataset_records": len(dataset),
        "dataset_unit_assignment_status_records": dataset.unit_assignment_status.value_counts().to_dict(),
        "dataset_units_review_pending": int(len({u for u in dataset.algorithm_unit_id[dataset.unit_assignment_status == 'REVIEW_PENDING']})),
        "sampling_units": len(frame),
        "sampling_eligibility_units": frame.sampling_eligibility.value_counts().to_dict(),
        "eligible_units_by_event": eligible.sampling_stratum.value_counts().sort_index().to_dict(),
        "exploratory_set_sizes": {s: int((frame.exploratory_set == s).sum()) for s, _ in EXPLORATORY_SET_SIZES},
        "exploratory_set_sizes_are_placeholders": True,
        "checks": [{"check": n, "pass": ok, "detail": d} for n, ok, d in checks],
    }
    w("analysis/runA_package_summary.json", json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(STATUS)
    for n, ok, d in checks:
        print(f"  PASS {n}")
    print(json.dumps({k: summary[k] for k in ("pair_review_items", "text_quality_items", "event_relevance_items",
                                              "length_ratio_changed_pairs", "round2_mapping",
                                              "dataset_unit_assignment_status_records", "sampling_eligibility_units",
                                              "exploratory_set_sizes")}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
