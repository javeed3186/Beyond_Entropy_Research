from pathlib import Path
import pandas as pd
import re
import hashlib

ROOT = Path.cwd()

MASTER = ROOT / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TEXT = ROOT / "data/processed/pilot_text_dataset_review_ready.csv"

def norm_url(x):
    x = str(x).strip().lower()
    x = re.sub(r"^https?://", "", x)
    x = re.sub(r"^www\.", "", x)
    return x.rstrip("/")

def norm_text(x):
    x = str(x or "").lower()
    x = re.sub(r"\s+", " ", x).strip()
    return x

def make_id(prefix, value):
    return prefix + hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]

master = pd.read_csv(MASTER, dtype=str).fillna("")
text = pd.read_csv(TEXT, dtype=str).fillna("")

accepted_status = (
    "USER_ACCEPTED_AI_ASSISTED_PROPOSAL; NOT INDEPENDENT HUMAN ANNOTATION"
)

accepted = master[
    (master["decision_acceptance_status"] == accepted_status)
    & master["final_S"].str.strip().ne("")
    & master["final_F"].str.strip().ne("")
    & master["final_D"].str.strip().ne("")
].copy()

accepted["_url_key"] = accepted["url"].map(norm_url)
text["_url_key"] = text["url"].map(norm_url)

if accepted["_url_key"].duplicated().any():
    raise ValueError("Duplicate URLs in accepted master records.")

if text["_url_key"].duplicated().any():
    raise ValueError("Duplicate URLs in text dataset.")

text_lookup = text.set_index("_url_key")["text"].to_dict()
accepted["text"] = accepted["_url_key"].map(text_lookup)

missing = accepted["text"].isna().sum()
if missing:
    raise ValueError(f"{missing} accepted records could not be matched to article text.")

accepted["text"] = accepted["text"].fillna("")
accepted["_body_norm"] = accepted["text"].map(norm_text)
accepted["_title_norm"] = accepted["title"].map(norm_text)

if accepted["_body_norm"].eq("").any():
    raise ValueError("Blank article bodies found in accepted records.")

accepted["_input_key"] = accepted.apply(
    lambda r: make_id("I_", r["_title_norm"] + "\n" + r["_body_norm"]),
    axis=1
)
accepted["_cluster_key"] = accepted["_body_norm"].map(
    lambda x: make_id("C_", x)
)

print("\n========== SOURCE RECONSTRUCTION ==========")
print("Accepted complete records:", len(accepted))
print("Events:", accepted["event_id"].nunique())
print("Unique headline-body inputs:", accepted["_input_key"].nunique())
print("Unique body clusters before exclusions:", accepted["_cluster_key"].nunique())

# Exclude headline-body input groups with conflicting F scores.
input_score_counts = accepted.groupby("_input_key")["final_F"].nunique()
conflicting_inputs = set(input_score_counts[input_score_counts > 1].index)

after_input = accepted[
    ~accepted["_input_key"].isin(conflicting_inputs)
].copy()

print("\n========== INPUT-LEVEL F CONFLICTS ==========")
print("Conflicting input groups:", len(conflicting_inputs))
print("Records excluded:", len(accepted) - len(after_input))
print("Records remaining:", len(after_input))
print("Remaining input groups:", after_input["_input_key"].nunique())

# Exclude body clusters that still contain conflicting F scores.
cluster_score_counts = after_input.groupby("_cluster_key")["final_F"].nunique()
conflicting_clusters = set(cluster_score_counts[cluster_score_counts > 1].index)

final_pool = after_input[
    ~after_input["_cluster_key"].isin(conflicting_clusters)
].copy()

print("\n========== BODY-CLUSTER F CONFLICTS ==========")
print("Conflicting body clusters:", len(conflicting_clusters))
print("Records excluded:", len(after_input) - len(final_pool))
print("Final records:", len(final_pool))
print("Final headline-body inputs:", final_pool["_input_key"].nunique())
print("Final independent body clusters:", final_pool["_cluster_key"].nunique())

print("\n========== FINAL F SCORE DISTRIBUTION ==========")
print(final_pool.groupby("_cluster_key")["final_F"].first().value_counts().sort_index().to_string())

print("\n========== EVENT COUNTS ==========")
print(final_pool.groupby("event_id")["_cluster_key"].nunique().sort_index().to_string())

print("\n========== VALIDATION ==========")
checks = {
    "328 accepted complete records": len(accepted) == 328,
    "6 conflicting headline-body input groups": len(conflicting_inputs) == 6,
    "190 records after input exclusions": len(after_input) == 190,
    "1 remaining conflicting body cluster": len(conflicting_clusters) == 1,
    "16 records in remaining conflicting cluster": len(after_input) - len(final_pool) == 16,
    "174 final records": len(final_pool) == 174,
    "121 final headline-body inputs": final_pool["_input_key"].nunique() == 121,
    "108 final independent body clusters": final_pool["_cluster_key"].nunique() == 108,
}

for description, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ":", description)

if not all(checks.values()):
    print("\nSTOP: Reconstruction differs from expected historical audit.")
    print("Do not use this reconstructed pool for text-quality decisions.")
else:
    print("\nRECONSTRUCTION MATCHES EXPECTED COUNTS.")
    print("Read-only: no files were created or modified.")
