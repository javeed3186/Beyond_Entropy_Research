"""Phase 2 v1 - Run B: read-only audit of the Phase 2 v0 S/F/D annotations.

AUDIT ONLY. Labels are historical AI-assisted data and are reported exactly as stored;
nothing is harmonized, corrected or re-scored. No reliability statistic is computed.

Reads (never modifies): the Phase 2 final dataset, the AI annotation draft, the
annotation batch and human-annotation working files, the calibration files, and the
Run A Strategy F run 02 membership table (for edited-copy units).

Writes a NEW folder (default phase2_v1/02_finalization/run_B_01/) and refuses to run
if it already exists. Outputs contain no timestamps, so reruns are byte-identical.

Usage:
    python scripts/phase2_v1_runB_annotation_audit.py [--out DIR]
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "phase2_v1" / "02_finalization" / "run_B_01"
SOURCE = ROOT / "Phase2_Final" / "BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
AI_DRAFT = ROOT / "data" / "processed" / "phase2_ai_annotation_draft_759.csv"
ANN_BATCH = ROOT / "data" / "processed" / "phase2_annotation_batch.csv"
HUMAN_MASTER = ROOT / "data" / "processed" / "phase2_human_annotation" / "phase2_human_annotation_master_working.csv"
HUMAN_BATCHES = ROOT / "data" / "processed" / "phase2_human_annotation" / "batches"
CAL_SAMPLE = ROOT / "data" / "processed" / "phase2_calibration_sample.csv"
CAL_AI = ROOT / "data" / "processed" / "phase2_calibration_ai_draft.csv"
CAL_BATCH_REVIEW = ROOT / "data" / "processed" / "phase2_calibration" / "phase2_calibration_batch_review.csv"
CAL_WORKSHEET = ROOT / "data" / "processed" / "phase2_calibration" / "phase2_calibration_human_rating_worksheet.csv"
CAL_CONFIRMED = ROOT / "data" / "processed" / "phase2_calibration" / "phase2_calibration_human_review_confirmed.csv"
CAL_NOV1 = ROOT / "Phase2_Final" / "Beyond_Entropy_Phase2_Calibration_27_Annotations_Consolidated_2026-11-01.xlsx"
CAL_BLIND = ROOT / "Phase2_Final" / "Beyond_Entropy_Independent_Annotator_Blind_Packet_27_Records.xlsx"
REVIEW_BATCH_DIR = ROOT / "phase2_review_batch"
RUN02_MEMBERSHIP = (ROOT / "phase2_v1" / "02_finalization" / "run_A_01" / "strategy_f_reproducible_run_02"
                    / "canonical_unit_membership_PROVISIONAL.csv")
RUNA_FRAME = ROOT / "phase2_v1" / "02_finalization" / "run_A_01" / "sampling" / "sampling_frame_PROVISIONAL.csv"

STATUS = "AUDIT OF HISTORICAL AI-ASSISTED LABELS — LABELS NOT CHANGED — NO RELIABILITY CLAIMED"
DIMS = ("S", "F", "D")


def sha256_file(p: Path) -> str:
    d = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            d.update(chunk)
    return d.hexdigest()


def norm(v) -> str:
    return "" if pd.isna(v) else re.sub(r"\s+", " ", str(v).lower()).strip()


def tok(v) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(v).lower()))


def strip_branding(title) -> str:
    """Remove a trailing site/station suffix after ' | ' or ' – ' (en dash)."""
    t = str(title)
    t = re.split(r"\s+\|\s+", t)[0]
    t = re.split(r"\s+–\s+(?=[^–]*$)", t)[0]
    return tok(t)


def to_csv(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue()


def label_state(v) -> str:
    if pd.isna(v) or str(v).strip() == "":
        return "BLANK"
    try:
        f = float(v)
    except ValueError:
        return "MALFORMED"
    if f != int(f):
        return "MALFORMED_NON_INTEGER"
    if not 0 <= f <= 4:
        return "OUT_OF_RANGE"
    return "VALID"


def rationale_type(text) -> str:
    t = "" if pd.isna(text) else str(text)
    if not t:
        return "NO_RATIONALE"
    if re.search(r"carried forward", t, re.I):
        return "CARRIED_FORWARD_UNVALIDATED"
    if re.search(r"^No prior candidate score", t, re.I):
        return "HEURISTIC_SCAN_ASSIGNED_NEW_SCORE"
    if re.search(r"left blank", t, re.I):
        return "LEFT_BLANK"
    if re.search(r"Existing provisional candidate", t, re.I):
        return "EXISTING_PROVISIONAL_UNVALIDATED"
    if re.search(r"raised for review", t, re.I):
        return "HEURISTIC_SCAN_RAISED_PRIOR_SCORE"
    if re.search(r"retained", t, re.I):
        return "HEURISTIC_SCAN_RETAINED_PRIOR_SCORE"
    return "OTHER"


def rationale_stated_score(text, dim) -> float | None:
    t = "" if pd.isna(text) else str(text)
    for pat in (rf"\b{dim}\s*=\s*(\d)", r"candidate (\d) retained", r"provisional \w+=(\d)"):
        m = re.search(pat, t)
        if m:
            return float(m.group(1))
    return None


def dist(values) -> str:
    c = Counter(int(v) for v in values if not pd.isna(v))
    return ";".join(f"{k}:{c[k]}" for k in sorted(c))


def ids_by_value(frame, col) -> str:
    parts = []
    for val, g in frame.dropna(subset=[col]).groupby(col):
        parts.append(f"{int(val)}=" + ";".join(sorted(g.record_id, key=int)))
    return " | ".join(parts)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    out = Path(ap.parse_args().out).resolve()
    if out.exists():
        print(f"REFUSING: output directory already exists: {out}")
        return 1
    inputs = [SOURCE, AI_DRAFT, ANN_BATCH, HUMAN_MASTER, CAL_SAMPLE, CAL_AI, CAL_BATCH_REVIEW, CAL_WORKSHEET,
              CAL_CONFIRMED, CAL_NOV1, CAL_BLIND, RUN02_MEMBERSHIP, RUNA_FRAME]
    missing = [str(p) for p in inputs if not p.exists()]
    if missing:
        print("ERROR: missing inputs:", missing)
        return 1
    hb_files = sorted(Path(p) for p in glob.glob(str(HUMAN_BATCHES / "*.csv")))
    input_hashes = {p.relative_to(ROOT).as_posix(): sha256_file(p) for p in inputs + hb_files}

    src = pd.read_csv(SOURCE, low_memory=False, dtype={"record_id": str})
    src_hash_before = sha256_file(SOURCE)
    df = src.copy()
    df["included_in_v0"] = df.final_eligibility_decision.ne("excluded")
    df["exact_cluster_id"] = "C_" + df.full_article_text.map(norm).map(
        lambda s: hashlib.sha256(s.encode()).hexdigest()[:16])
    order = df.record_id.astype(int)

    ai = pd.read_csv(AI_DRAFT, low_memory=False)
    ai_by_url = ai.drop_duplicates("url").set_index("url")
    batch = pd.read_csv(ANN_BATCH, low_memory=False)
    master = pd.read_csv(HUMAN_MASTER, low_memory=False, dtype={"record_id": str})
    hb = pd.concat([pd.read_csv(p, low_memory=False, dtype={"record_id": str}) for p in hb_files])

    cal = pd.read_csv(CAL_SAMPLE)
    cal_ai = pd.read_csv(CAL_AI)
    cal_rev = pd.read_csv(CAL_BATCH_REVIEW)
    cal_ws = pd.read_csv(CAL_WORKSHEET)
    cal_conf = pd.read_csv(CAL_CONFIRMED)
    nov1 = pd.read_excel(CAL_NOV1, sheet_name=0)
    blind = pd.read_excel(CAL_BLIND, sheet_name=0)
    cal_urls = set(cal.url)

    # ------------------------------------------------------------ 1. completeness
    comp = []
    for r in df.sort_values("record_id", key=lambda s: s.astype(int)).itertuples():
        row = {"record_id": r.record_id, "event_id": r.event_id,
               "final_eligibility_decision": r.final_eligibility_decision,
               "final_scoring_disposition": r.final_scoring_disposition,
               "included_in_v0": r.included_in_v0}
        issues = []
        for d in DIMS:
            v = getattr(r, f"final_{d}")
            st = label_state(v)
            row[f"final_{d}_as_stored"] = "" if pd.isna(v) else int(v)
            row[f"final_{d}_state"] = st
            if st.startswith(("MALFORMED", "OUT")):
                issues.append(f"{d}_{st}")
            if st == "BLANK" and r.included_in_v0:
                issues.append(f"{d}_BLANK_ON_INCLUDED_RECORD")
            if st == "VALID" and not r.included_in_v0:
                issues.append(f"{d}_PRESENT_ON_EXCLUDED_RECORD")
            for prev in ("ai_provisional", "candidate", "proposed", "reconciled_candidate"):
                pv = getattr(r, f"{prev}_{d}")
                row[f"{prev}_{d}"] = "" if pd.isna(pv) else int(pv)
            row[f"final_{d}_equals_ai_provisional"] = (not pd.isna(v) and not pd.isna(getattr(r, f"ai_provisional_{d}"))
                                                       and float(v) == float(getattr(r, f"ai_provisional_{d}")))
            stated = rationale_stated_score(getattr(r, f"rationale_{d}"), d)
            row[f"rationale_{d}_stated_score"] = "" if stated is None else int(stated)
            mism = stated is not None and not pd.isna(v) and stated != float(v)
            row[f"rationale_{d}_contradicts_final"] = mism
            if mism:
                issues.append(f"{d}_FINAL_DIFFERS_FROM_RATIONALE_STATED_SCORE")
        n_valid = sum(row[f"final_{d}_state"] == "VALID" for d in DIMS)
        row["observed_triplet"] = "complete" if n_valid == 3 else ("none" if n_valid == 0 else "partial")
        row["recorded_final_score_triplet_status"] = r.final_score_triplet_status
        expected = {"complete": "complete", "none": "not_scored_excluded",
                    "partial": "incomplete_evidence_preserved_blank"}[row["observed_triplet"]]
        row["recorded_status_consistent"] = r.final_score_triplet_status == expected
        if not row["recorded_status_consistent"]:
            issues.append("RECORDED_TRIPLET_STATUS_INCONSISTENT")
        row["reason_score_column_present"] = "reason_score" in src.columns
        row["issues"] = ";".join(issues)
        row["status"] = STATUS
        comp.append(row)
    comp = pd.DataFrame(comp)

    # ------------------------------------------------------------ 2. provenance
    hb_by_id = hb.set_index("record_id")
    master_by_id = master.set_index("record_id")
    conf_urls = set(cal_conf.url)
    nov1_urls = set(nov1["Source URL"])
    nov1_recon = set(nov1.loc[nov1["Annotation provenance"].astype(str).str.contains("Reconstructed", case=False),
                              "Source URL"])
    batch_cb = batch.groupby("url").codebook_version.agg(lambda s: ";".join(sorted(set(s))))
    prov = []
    for r in df.sort_values("record_id", key=lambda s: s.astype(int)).itertuples():
        acc = r.decision_acceptance_status
        pclass = ("AI_PROPOSAL_BATCH_ACCEPTED" if acc.startswith("USER_ACCEPTED") else
                  "AI_DRAFT_CARRIED_FORWARD_NOT_APPROVED" if acc.startswith("PENDING_SUBSTANTIVE") else
                  "AI_PROPOSAL_PENDING_REVIEW_NOT_APPROVED" if acc.startswith("PENDING_USER") else "OTHER")
        cal_types = []
        if r.url in cal_urls:
            cal_types.append("AI_DRAFT_draft-0.2")
            if r.url in conf_urls:
                cal_types.append("AI_PROPOSAL_CONFIRMED_BY_RESEARCHER_2026-10-25")
            if r.url in nov1_urls:
                cal_types.append("RESEARCHER_SUBMITTED_NOT_BLIND_2026-11-01" + ("_RECONSTRUCTED" if r.url in nov1_recon else ""))
        hbr = hb_by_id.loc[r.record_id] if r.record_id in hb_by_id.index else None
        prov.append({
            "record_id": r.record_id, "event_id": r.event_id, "batch_file": r.batch_file,
            "batch_start": r.batch_start, "batch_end": r.batch_end,
            "record_in_batch_range": r.batch_start <= int(r.record_id) <= r.batch_end,
            "batch_file_exists": (REVIEW_BATCH_DIR / r.batch_file).exists(),
            "user_batch_instruction": r.user_batch_instruction,
            "codebook_version_final_dataset": r.working_codebook_version,
            "codebook_version_ai_draft": ai_by_url.at[r.url, "codebook_version"] if r.url in ai_by_url.index else "",
            "codebook_version_annotation_batch": batch_cb.get(r.url, ""),
            "codebook_version_human_master": master_by_id.at[r.record_id, "codebook_version"]
                if r.record_id in master_by_id.index else "",
            "ai_draft_provenance": ai_by_url.at[r.url, "annotation_provenance"] if r.url in ai_by_url.index else "",
            "decision_provenance": r.decision_provenance,
            "decision_acceptance_status": acc,
            "researcher_approval_status": r.researcher_approval_status,
            "review_method": r.review_method,
            "human_annotation_claim": r.human_annotation_claim,
            "human_final_present_final_dataset": any(not pd.isna(getattr(r, f"human_final_{d}")) for d in DIMS),
            "human_final_present_human_batches": (hbr is not None and
                                                  any(not pd.isna(hbr[f"human_final_{d}"]) for d in DIMS)),
            "semantic_review_status": r.semantic_review_status,
            "final_dataset_status": r.final_dataset_status,
            **{f"rationale_type_{d}": rationale_type(getattr(r, f"rationale_{d}")) for d in DIMS},
            "in_calibration_sample": r.url in cal_urls,
            "calibration_judgment_types": ";".join(cal_types),
            "provenance_class": pclass,
            "label_independence": "NOT_INDEPENDENT (AI-assisted; no independent annotator)",
            "status": STATUS})
    prov = pd.DataFrame(prov)

    # ------------------------------------------------------------ 3. duplicate label conflicts
    run02 = pd.read_csv(RUN02_MEMBERSHIP, dtype={"record_id": str}, keep_default_na=False)
    df = df.merge(run02[["record_id", "unit_id"]], on="record_id", how="left")
    acc_short = df.decision_acceptance_status.str.split(";").str[0]
    df["acceptance_short"] = acc_short
    conflict_rows = []

    def group_row(level, gid, g):
        inc = g[g.included_in_v0]
        row = {"level": level, "group_id": gid, "event_id": g.event_id.iloc[0],
               "n_records": len(g), "n_records_included": len(inc),
               "n_exact_bodies": g.exact_cluster_id.nunique(),
               "n_distinct_headlines_raw": g.title.map(tok).nunique(),
               "n_distinct_headlines_after_branding_strip": g.title.map(strip_branding).nunique(),
               "eligibility_mix": dist([]) or ";".join(f"{k}:{v}" for k, v in
                                                     sorted(Counter(g.final_eligibility_decision).items())),
               "mixed_eligibility": g.final_eligibility_decision.nunique() > 1}
        body_identical = row["n_exact_bodies"] == 1
        head_same = row["n_distinct_headlines_after_branding_strip"] == 1
        row["bodies_identical"] = body_identical
        row["headlines_substantively_identical"] = head_same
        any_conflict = False
        for d in DIMS:
            col = f"final_{d}"
            vals = inc[col].dropna()
            row[f"distinct_{d}"] = vals.nunique()
            row[f"{d}_distribution"] = dist(vals)
            conf = vals.nunique() > 1
            row[f"conflict_{d}"] = conf
            any_conflict |= conf
            row[f"{d}_record_ids_by_value"] = ids_by_value(inc, col) if conf else ""
            row[f"{d}_conflict_present_in_ai_provisional"] = (
                inc[f"ai_provisional_{d}"].dropna().nunique() > 1) if conf else ""
            if conf:
                seq = inc.dropna(subset=[col]).assign(_r=lambda x: x.record_id.astype(int)).sort_values("_r")
                runs = []
                for rid, v in zip(seq._r, seq[col]):
                    if runs and runs[-1][2] == v and rid == runs[-1][1] + 1:
                        runs[-1][1] = rid
                    else:
                        runs.append([rid, rid, v])
                row[f"{d}_label_runs_by_record_order"] = " ".join(
                    f"{a}-{b}:{int(v)}" if a != b else f"{a}:{int(v)}" for a, b, v in runs)
            else:
                row[f"{d}_label_runs_by_record_order"] = ""
            if conf:
                per_batch = inc.dropna(subset=[col]).groupby("batch_file")[col].nunique()
                per_acc = inc.dropna(subset=[col]).groupby("acceptance_short")[col].nunique()
                row[f"{d}_conflict_within_single_batch"] = bool((per_batch > 1).any())
                row[f"{d}_labels_constant_within_each_batch"] = bool((per_batch == 1).all()) and len(per_batch) > 1
                row[f"{d}_labels_constant_within_each_provenance_path"] = bool((per_acc == 1).all()) and len(per_acc) > 1
                if body_identical and head_same:
                    perm = ("NOT PERMITTED: identical body and substantively identical headline; codebook §4.1 forbids "
                            "using publisher, URL or event label")
                elif body_identical:
                    perm = ("POSSIBLY PERMITTED for S/D (headline differs and both constructs consider the headline)"
                            if d in ("S", "D") else
                            "LIMITED: F concerns the body; anchors 3–4 mention the headline, so a headline change alone "
                            "rarely justifies a different F")
                else:
                    perm = "POSSIBLY PERMITTED: bodies differ (edited copies proposed by Run A; not human-confirmed)"
                row[f"{d}_codebook_permits_difference"] = perm
            else:
                for k in ("conflict_within_single_batch", "labels_constant_within_each_batch",
                          "labels_constant_within_each_provenance_path", "codebook_permits_difference"):
                    row[f"{d}_{k}"] = ""
        row["any_label_conflict"] = any_conflict
        row["batches"] = ";".join(sorted(inc.batch_file.unique()))
        row["provenance_paths"] = ";".join(f"{k}:{v}" for k, v in sorted(Counter(inc.acceptance_short).items()))
        row["cause_assessment"] = (
            "CAUSE NOT DETERMINABLE: labels were produced by an undocumented AI-assisted process; see batch and "
            "provenance-path columns for observable patterns" if any_conflict else "")
        row["record_ids"] = ";".join(sorted(g.record_id, key=int))
        row["status"] = STATUS
        return row

    for cid, g in df.groupby("exact_cluster_id"):
        if len(g) > 1:
            conflict_rows.append(group_row("EXACT_BODY_CLUSTER", cid, g))
    for uid, g in df.groupby("unit_id"):
        if g.exact_cluster_id.nunique() > 1:
            conflict_rows.append(group_row("RUN_A_RUN02_EDITED_COPY_UNIT_PROVISIONAL", uid, g))
    conflicts = pd.DataFrame(conflict_rows).sort_values(["level", "n_records", "group_id"],
                                                        ascending=[True, False, True])

    # ------------------------------------------------------------ 4. calibration comparison (descriptive only)
    f_by_url = df.set_index("url")
    cal_rows = []
    nov1_by_url = nov1.set_index("Source URL")
    conf_by_url = cal_conf.set_index("url")
    ai_cal_by_url = cal_ai.set_index("url")
    for r in cal.itertuples():
        row = {"calibration_sample_id": r.calibration_sample_id, "event_id": r.event_id,
               "record_id": f_by_url.at[r.url, "record_id"] if r.url in f_by_url.index else ""}
        for d, aicol in zip(DIMS, ("sensationalism", "framing_intensity", "structural_distortion")):
            row[f"{d}_calibration_ai_draft"] = ai_cal_by_url.at[r.url, aicol] if r.url in ai_cal_by_url.index else None
            row[f"{d}_ai_confirmed_2026_10_25"] = conf_by_url.at[r.url, f"human_{d}"] if r.url in conf_by_url.index else None
            row[f"{d}_researcher_2026_11_01"] = nov1_by_url.at[r.url, d] if r.url in nov1_by_url.index else None
            row[f"{d}_final_dataset"] = f_by_url.at[r.url, f"final_{d}"] if r.url in f_by_url.index else None
        row["researcher_2026_11_01_provenance"] = (nov1_by_url.at[r.url, "Annotation provenance"]
                                                   if r.url in nov1_by_url.index else "")
        row["oct25_provenance"] = (conf_by_url.at[r.url, "human_annotation_provenance"]
                                   if r.url in conf_by_url.index else "")
        row["independence"] = "NOT INDEPENDENT — descriptive comparison only; no reliability statistic"
        cal_rows.append(row)
    calcmp = pd.DataFrame(cal_rows)

    def exact_count(a, b):
        x = calcmp[[a, b]].apply(pd.to_numeric, errors="coerce").dropna()
        return int((x[a] == x[b]).sum()), int(len(x))
    cal_desc = {}
    for d in DIMS:
        for a, b in ((f"{d}_calibration_ai_draft", f"{d}_ai_confirmed_2026_10_25"),
                     (f"{d}_ai_confirmed_2026_10_25", f"{d}_researcher_2026_11_01"),
                     (f"{d}_researcher_2026_11_01", f"{d}_final_dataset"),
                     (f"{d}_ai_confirmed_2026_10_25", f"{d}_final_dataset")):
            m, n = exact_count(a, b)
            cal_desc[f"{a} vs {b}"] = f"{m}/{n} identical"

    # ------------------------------------------------------------ 5. sampling-frame implications
    frame = pd.read_csv(RUNA_FRAME, keep_default_na=False)
    conf_records = set()
    for r in conflicts[(conflicts.level == "EXACT_BODY_CLUSTER") & conflicts.any_label_conflict].itertuples():
        conf_records.update(r.record_ids.split(";"))
    frame["has_exact_label_conflict"] = frame.record_ids.map(lambda s: bool(set(s.split(";")) & conf_records))
    cal_records = set(calcmp.record_id.astype(str))
    frame["contains_calibration_record"] = frame.record_ids.map(lambda s: bool(set(s.split(";")) & cal_records))
    s_hi = set(df.loc[df.final_S >= 3, "record_id"])
    d_hi = set(df.loc[df.final_D >= 2, "record_id"])
    frame["ai_S_ge_3"] = frame.record_ids.map(lambda s: bool(set(s.split(";")) & s_hi))
    frame["ai_D_ge_2"] = frame.record_ids.map(lambda s: bool(set(s.split(";")) & d_hi))
    elig = frame[frame.sampling_eligibility == "ELIGIBLE"]
    sampling = {
        "eligible_units": len(elig),
        "eligible_units_with_exact_body_label_conflict": int(elig.has_exact_label_conflict.sum()),
        "units_containing_calibration_records_by_exploratory_set":
            frame[frame.contains_calibration_record].exploratory_set.replace("", "UNALLOCATED").value_counts().to_dict(),
        "eligible_units_with_ai_S_ge_3": int(elig.ai_S_ge_3.sum()),
        "eligible_units_with_ai_D_ge_2": int(elig.ai_D_ge_2.sum()),
    }

    # ------------------------------------------------------------ 6. issues register
    inc = df[df.included_in_v0]
    exact = conflicts[conflicts.level == "EXACT_BODY_CLUSTER"]
    units = conflicts[conflicts.level != "EXACT_BODY_CLUSTER"]
    ident = exact[exact.headlines_substantively_identical]
    n_rat_mism = {d: int(comp[f"rationale_{d}_contradicts_final"].sum()) for d in DIMS}
    big = exact.iloc[0] if len(exact) else None
    rtypes = {d: prov[f"rationale_type_{d}"].value_counts().to_dict() for d in DIMS}
    mixed_elig = exact[exact.mixed_eligibility]
    n_cv = prov.groupby(["codebook_version_final_dataset", "codebook_version_ai_draft",
                         "codebook_version_annotation_batch"]).size()

    def ids_of(mask):
        return ";".join(sorted(df.loc[mask, "record_id"], key=int))

    issues = [
        ("A01", "Provenance", "CRITICAL",
         "No independent human annotation exists for any record. human_annotation_claim = NOT_CLAIMED for all; "
         "human_final_S/F/D empty in the final dataset and in all 26 human-annotation batch files.",
         f"{int((prov.human_annotation_claim == 'NOT_CLAIMED').sum())}/759 NOT_CLAIMED; human_final present: "
         f"dataset {int(prov.human_final_present_final_dataset.sum())}, batches {int(prov.human_final_present_human_batches.sum())}",
         759, "ALL", "Y", "Y", "Y", "Y", "Y",
         "Treat all S/F/D labels as AI-assisted historical data; obtain independent human annotation (Run C protocol)."),
        ("A02", "Provenance", "CRITICAL",
         "Final labels of records whose acceptance status is 'PENDING_SUBSTANTIVE_VALIDATION; NOT APPROVED' are "
         "presented as final (final_dataset_status = FINALIZED). Codebook draft-0.3 §13 requires that no draft "
         "proposal be mislabeled as final.",
         f"{int((prov.provenance_class == 'AI_DRAFT_CARRIED_FORWARD_NOT_APPROVED').sum())} records; rationale "
         "'Candidate score carried forward only'",
         int((prov.provenance_class == 'AI_DRAFT_CARRIED_FORWARD_NOT_APPROVED').sum()),
         ids_of(df.decision_acceptance_status.str.startswith("PENDING_SUBSTANTIVE")), "Y", "Y", "Y", "Y", "Y",
         "Do not describe these labels as approved; record as unvalidated AI drafts."),
        ("A03", "Provenance", "MAJOR",
         "Records with 'PENDING_USER_REVIEW; NOT APPROVED' also carry final labels.",
         f"{int((prov.provenance_class == 'AI_PROPOSAL_PENDING_REVIEW_NOT_APPROVED').sum())} records",
         int((prov.provenance_class == 'AI_PROPOSAL_PENDING_REVIEW_NOT_APPROVED').sum()),
         ids_of(df.decision_acceptance_status.str.startswith("PENDING_USER")), "Y", "Y", "Y", "Y", "Y",
         "As A02."),
        ("A04", "Annotation practice", "CRITICAL",
         "Accepted-proposal rationales describe keyword 'cue point' scans of the headline/opening text and lexical "
         "headline–body overlap. Codebook S guidance requires judging the whole supplied presentation; F anchors "
         "refer to most of the article; D requires checking the headline's central claim against the body.",
         "S " + json.dumps(rtypes["S"]) + "; F " + json.dumps(rtypes["F"]) + "; D " + json.dumps(rtypes["D"]),
         int((prov.rationale_type_S.str.startswith("HEURISTIC")).sum()),
         ids_of(prov.set_index("record_id").rationale_type_S.str.startswith("HEURISTIC").reindex(df.record_id).values),
         "Y", "Y", "Y", "Y", "Y",
         "Do not treat heuristic-scan labels as construct measurements; exclude them from anchor examples."),
        ("A05", "Annotation practice", "MAJOR",
         "Semantic review is recorded as NOT_COMPLETED_IN_THIS_PASS for every record, while every record is "
         "marked FINALIZED.", f"{int((prov.semantic_review_status == 'NOT_COMPLETED_IN_THIS_PASS').sum())}/759",
         759, "ALL", "N", "Y", "Y", "Y", "Y", "Report labels as not semantically reviewed."),
        ("A06", "Provenance", "MAJOR",
         "Approval was given at batch level ('ACCEPT_ALL_BATCHES'; tracker basis 'accept all batches'). Codebook "
         "draft-0.3 §12 requires record-level approval with reviewer and date; the dataset has no reviewer or "
         "approval-date fields.",
         f"user_batch_instruction values: {df.user_batch_instruction.value_counts().to_dict()}", 759, "ALL",
         "N", "Y", "Y", "Y", "Y", "Record approval as batch-level, not record-level."),
        ("A07", "Codebook version", "MAJOR",
         "Codebook versions conflict: the final dataset says draft-0.3 for all records, the AI draft and the human "
         "master working file say draft-0.2, and the annotation batch says draft-0.1, whose text does not exist in "
         "the repository. Carried-forward labels were produced under draft-0.2 but are labeled draft-0.3.",
         "; ".join(f"final={a}/ai_draft={b}/batch={c}: {n}" for (a, b, c), n in n_cv.items()), 759, "ALL",
         "N", "Y", "Y", "Y", "Y", "Document the version actually used for each label; version all future records."),
        ("A08", "Duplicate consistency", "MAJOR",
         "Exact-duplicate bodies carry different labels.",
         f"{int(exact.any_label_conflict.sum())} of {len(exact)} multi-record exact clusters conflict "
         f"(S {int(exact.conflict_S.sum())}, F {int(exact.conflict_F.sum())}, D {int(exact.conflict_D.sum())})",
         int(exact[exact.any_label_conflict].n_records.sum()),
         ";".join(sorted({x for s in exact[exact.any_label_conflict].record_ids for x in s.split(';')}, key=int)),
         "Y", "Y", "Y", "Y", "Y", "Do not harmonize; exclude conflicting clusters from anchor examples; annotate "
         "once per canonical unit in future."),
        ("A09", "Duplicate consistency", "MAJOR",
         "Conflicts occur where body AND headline (after removing station/site branding) are identical, i.e. the "
         "supplied input was the same. The codebook gives no basis for different scores in this case.",
         f"{int(ident.any_label_conflict.sum())} clusters (S {int(ident.conflict_S.sum())}, F "
         f"{int(ident.conflict_F.sum())}, D {int(ident.conflict_D.sum())})",
         int(ident[ident.any_label_conflict].n_records.sum()),
         ";".join(sorted({x for s in ident[ident.any_label_conflict].record_ids for x in s.split(';')}, key=int)),
         "Y", "Y", "Y", "Y", "Y", "Evidence of scoring inconsistency in the AI-assisted process; cause not determinable."),
        ("A10", "Duplicate consistency", "MAJOR",
         "Largest exact cluster (80 iHeart records, E001): identical body; headlines differ only by station branding.",
         ("" if big is None else
          f"S {big.S_distribution}; F {big.F_distribution}; D {big.D_distribution}; F constant within each batch: "
          f"{big.F_labels_constant_within_each_batch}; batches: {big.batches}"),
         0 if big is None else int(big.n_records), "" if big is None else big.record_ids,
         "Y", "Y", "Y", "Y", "Y", "See DUPLICATE_LABEL_CONFLICTS.csv; cause not determinable."),
        ("A10b", "Duplicate consistency", "MAJOR",
         "Origin of exact-duplicate conflicts: in conflicting clusters the final labels reproduce conflicts that "
         "already existed in the original AI draft (ai_provisional); the later acceptance pass retained the "
         "differing prior scores, in the 80-record cluster with identical cue counts in every rationale.",
         "conflicting dimension-clusters whose conflict is already present in ai_provisional: " + json.dumps(
             {d: f"{int((exact[f'conflict_{d}'] & exact[f'{d}_conflict_present_in_ai_provisional'].eq(True)).sum())}"
                 f"/{int(exact[f'conflict_{d}'].sum())}" for d in DIMS}),
         int(exact[exact.any_label_conflict].n_records.sum()), "", "Y", "Y", "Y", "Y", "Y",
         "Treat the acceptance pass as not having checked duplicate consistency."),
        ("A11", "Duplicate consistency", "MODERATE",
         "Label differences inside Run A's provisional edited-copy units (bodies differ).",
         f"{int(units.any_label_conflict.sum())} of {len(units)} units differ in at least one label",
         int(units[units.any_label_conflict].n_records.sum()), "", "Y", "Y", "N", "N", "N",
         "Expected in part (bodies differ); units are not yet human-confirmed."),
        ("A12", "Eligibility", "MODERATE",
         "Exact-duplicate bodies with different v0 eligibility decisions.",
         f"{len(mixed_elig)} clusters", int(mixed_elig.n_records.sum()),
         ";".join(sorted({x for s in mixed_elig.record_ids for x in s.split(';')}, key=int)),
         "Y", "N", "N", "N", "N", "Review in the event-relevance / eligibility decision."),
        ("A13", "Annotation practice", "INFO — CHECK PASSED" if not any(n_rat_mism.values()) else "MODERATE",
         "Consistency check: where a rationale states a score, it is compared with the final label." +
         (" No mismatches were found." if not any(n_rat_mism.values()) else " Mismatches were found."),
         "mismatches " + json.dumps(n_rat_mism) + "; rationales with a parsable stated score: " + json.dumps(
             {d: int((comp[f"rationale_{d}_stated_score"] != "").sum()) for d in DIMS}),
         int(comp[[f"rationale_{d}_contradicts_final" for d in DIMS]].any(axis=1).sum()),
         ";".join(comp.loc[comp[[f"rationale_{d}_contradicts_final" for d in DIMS]].any(axis=1), "record_id"]),
         "N", "N", "N", "N", "N", "None required." if not any(n_rat_mism.values()) else
         "Do not use rationales as evidence where they contradict labels."),
        ("A14", "Calibration", "CRITICAL",
         "The 27-record calibration sample has no independent judgements: AI draft (draft-0.2), AI proposals "
         "confirmed by the researcher (2026-10-25), and later researcher scores (2026-11-01) made after exposure to "
         "the AI proposals; one record reconstructed from a conversation summary; the blind packet is empty; the "
         "calibration batch-review and rating worksheets were never filled.",
         f"blind packet scored: {int(blind['S (0-4)'].notna().sum())}/27; worksheet human_S filled: "
         f"{int(cal_ws.human_S.notna().sum())}/27; batch review status: "
         f"{cal_rev.human_review_status.value_counts().to_dict()}",
         27, ";".join(sorted(calcmp.record_id.astype(str), key=lambda x: int(x) if x.isdigit() else 0)),
         "Y", "Y", "Y", "Y", "Y", "Independent inter-annotator reliability is not established; keep these records "
         "out of the reliability set or use only external blind annotators on them."),
        ("A14b", "Calibration", "MAJOR",
         "For the calibration records, the final dataset labels differ from the AI proposals the researcher "
         "confirmed on 2026-10-25, i.e. two different 'approved' label sets exist for the same articles, and the "
         "confirmed calibration labels were not carried into the final dataset.",
         "; ".join(f"{k}: {v}" for k, v in cal_desc.items() if "ai_confirmed_2026_10_25 vs" in k and "final" in k),
         int(len(calcmp)), "", "N", "Y", "Y", "Y", "Y",
         "Document which label set is authoritative; neither is an independent annotation."),
        ("A15", "Calibration", "MAJOR",
         "The researcher authorized and reviewed AI labels for all 759 records and is therefore not blind to any "
         "pilot record.", "researcher_approval_status on all records", 759, "ALL", "Y", "N", "Y", "Y", "Y",
         "The researcher should not act as a blind annotator on pilot records."),
        ("A16", "Codebook", "MAJOR",
         "S is defined relative to 'what the available evidence supports', which requires a warrant judgement close "
         "to a veracity judgement; this conflicts with a Stage 2 design that relates S to veracity.",
         "draft-0.3 §6 (also draft-0.2)", 0, "", "N", "Y", "Y", "Y", "Y", "Run C: text-internal S definition."),
        ("A17", "Codebook", "MODERATE",
         "Unresolved anchors recorded in the codebook itself: S headline vs body weighting and adjacent-score "
         "examples; F recurrence threshold and balanced competing explanations; D contradiction threshold, 2/3 "
         "boundary and stale live-blog headlines.", "draft-0.3 §6–8, §14", 0, "", "N", "Y", "Y", "Y", "Y",
         "Run C."),
        ("A18", "Label distribution", "MAJOR",
         "AI label distributions are highly skewed; rare categories are nearly absent.",
         f"included: S {dist(inc.final_S)}; F {dist(inc.final_F)}; D {dist(inc.final_D)}", 0, "",
         "Y", "Y", "Y", "Y", "Y", "Do not rely on AI labels to enrich rare categories without human verification."),
        ("A19", "Completeness", "MINOR",
         "Included record with a blank label (documented as evidence-limited).",
         "; ".join(f"{r.record_id}: {r.issues}" for r in comp[comp.issues.str.contains('BLANK_ON_INCLUDED')].itertuples()),
         int(comp.issues.str.contains("BLANK_ON_INCLUDED").sum()),
         ";".join(comp.loc[comp.issues.str.contains("BLANK_ON_INCLUDED"), "record_id"]), "N", "N", "N", "N", "N",
         "None; consistent with codebook blank rule."),
        ("A20", "Completeness", "MINOR",
         "reason_score and confidence are not present in the final dataset; both are blank in all working files; "
         "Reason Score has no definition in any codebook version.",
         f"annotation batch reason_score non-blank: {int(batch.reason_score.notna().sum())}", 0, "", "N", "N", "N",
         "N", "N", "Consistent with the decision to drop RS from scope."),
    ]
    reg = pd.DataFrame(issues, columns=[
        "issue_id", "category", "severity", "description", "evidence", "affected_records", "affected_record_ids",
        "affects_sampling", "affects_training", "affects_calibration", "affects_reliability", "affects_validation",
        "recommended_action"])
    reg["status"] = "OPEN — " + STATUS

    # ------------------------------------------------------------ validation
    checks = []
    def check(name, ok, detail=""):
        checks.append((name, bool(ok), str(detail)))
    check("completeness table: 759 unique records", len(comp) == 759 and comp.record_id.is_unique)
    check("provenance table: 759 unique records", len(prov) == 759 and prov.record_id.is_unique)
    check("IDs equal source IDs", sorted(comp.record_id) == sorted(src.record_id) == sorted(prov.record_id))
    stored = src.set_index("record_id")
    check("labels reported exactly as stored", all(
        (comp.set_index("record_id").at[i, f"final_{d}_as_stored"] == ("" if pd.isna(stored.at[i, f"final_{d}"])
                                                                       else int(stored.at[i, f"final_{d}"])))
        for i in stored.index for d in DIMS))
    check("source dataset unchanged during run", sha256_file(SOURCE) == src_hash_before)
    check("every exact-cluster record counted once", exact.record_ids.str.split(";").explode().is_unique)
    if not all(c[1] for c in checks):
        for n, ok, d in checks:
            print(f"{'PASS' if ok else 'FAIL'} {n} {d}")
        return 1

    # ------------------------------------------------------------ write
    out.mkdir(parents=True, exist_ok=False)
    def w(name, text):
        with (out / name).open("x", encoding="utf-8", newline="") as fh:
            fh.write(text)
    w("ANNOTATION_COMPLETENESS_AUDIT.csv", to_csv(comp))
    w("ANNOTATION_PROVENANCE_AUDIT.csv", to_csv(prov))
    w("DUPLICATE_LABEL_CONFLICTS.csv", to_csv(conflicts))
    w("ANNOTATION_ISSUES_REGISTER.csv", to_csv(reg))
    w("CALIBRATION_SCORE_SOURCES_DESCRIPTIVE.csv", to_csv(calcmp))
    summary = {
        "status": STATUS, "input_hashes": input_hashes,
        "records": len(comp), "included": int(comp.included_in_v0.sum()),
        "label_states": {d: comp[f"final_{d}_state"].value_counts().to_dict() for d in DIMS},
        "label_states_included": {d: comp[comp.included_in_v0][f"final_{d}_state"].value_counts().to_dict() for d in DIMS},
        "label_distribution_included": {d: dist(inc[f"final_{d}"]) for d in DIMS},
        "malformed_or_out_of_range": int(comp.issues.str.contains("MALFORMED|OUT_OF_RANGE").sum()),
        "recorded_triplet_status_inconsistent": int((~comp.recorded_status_consistent).sum()),
        "final_equals_ai_provisional_included": {d: int(comp[comp.included_in_v0][f"final_{d}_equals_ai_provisional"].sum())
                                                 for d in DIMS},
        "rationale_contradicts_final": n_rat_mism,
        "provenance_class": prov.provenance_class.value_counts().to_dict(),
        "rationale_types": rtypes,
        "codebook_version_combinations": {"/".join(k): int(v) for k, v in n_cv.items()},
        "batch_files": int(prov.batch_file.nunique()), "all_records_in_batch_range": bool(prov.record_in_batch_range.all()),
        "all_batch_files_exist": bool(prov.batch_file_exists.all()),
        "exact_clusters_multi_record": len(exact),
        "exact_clusters_with_conflict": {d: int(exact[f"conflict_{d}"].sum()) for d in DIMS},
        "exact_clusters_any_conflict": int(exact.any_label_conflict.sum()),
        "exact_conflicts_identical_input": int(ident.any_label_conflict.sum()),
        "exact_conflict_records": int(exact[exact.any_label_conflict].n_records.sum()),
        "run02_units_multi_body": len(units), "run02_units_with_conflict": int(units.any_label_conflict.sum()),
        "calibration_descriptive_exact_agreement": cal_desc,
        "calibration_blind_packet_scored": int(blind["S (0-4)"].notna().sum()),
        "sampling_implications": sampling,
        "reliability": "Independent inter-annotator reliability is not established. No reliability statistic computed.",
        "checks": [{"check": n, "pass": ok} for n, ok, _ in checks],
    }
    w("run_B_audit_summary.json", json.dumps(summary, indent=2, ensure_ascii=False, default=str) + "\n")
    for n, ok, d in checks:
        print(f"PASS {n}")
    print(json.dumps({k: summary[k] for k in ("label_states_included", "provenance_class", "exact_clusters_multi_record",
                                              "exact_clusters_with_conflict", "exact_conflicts_identical_input",
                                              "run02_units_with_conflict", "rationale_contradicts_final",
                                              "calibration_descriptive_exact_agreement", "sampling_implications")},
                     indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
