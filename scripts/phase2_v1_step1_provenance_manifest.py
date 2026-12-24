"""Phase 2 v1 - Step 1: provenance manifest of the current (v0) Phase 2 state.

Read-only with respect to every existing project file. The script only
creates new files inside phase2_v1/00_provenance/ and refuses to overwrite
them if they already exist.

Usage (from any working directory):
    python scripts/phase2_v1_step1_provenance_manifest.py           # create
    python scripts/phase2_v1_step1_provenance_manifest.py --verify  # re-hash and compare

The manifest records, for every file in scope: relative path, category,
size in bytes, SHA-256, last-modified time (informational only) and whether
git tracks the file. Verification compares path, size and SHA-256 only,
because copying or checking out a file can change its modification time.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "phase2_v1" / "00_provenance"
MANIFEST = OUT_DIR / "phase2_v0_manifest.csv"
README = OUT_DIR / "README_PHASE2_V0_PROVENANCE.md"

PRIMARY_DATASET = "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"

# (category, glob pattern relative to ROOT). Order does not matter; output is sorted.
SCOPE = [
    ("phase2_final_release", "Phase2_Final/*"),
    ("phase2_reports", "reports/Phase2/**/*"),
    ("phase2_review_batches", "phase2_review_batch/*"),
    ("phase2_consolidated_package", "phase2_all_batches_consolidated_package/*"),
    ("phase2_root_files", "phase2_*"),
    ("phase2_root_files", "PHASE2_*"),
    ("phase2_root_files", "PHASE 2 PROCESS DONE.md"),
    ("phase2_working_data", "data/processed/phase2_*"),
    ("phase2_working_data", "data/processed/phase2_calibration/**/*"),
    ("phase2_working_data", "data/processed/phase2_human_annotation/**/*"),
    ("phase2_upstream_input", "data/processed/pilot_text_dataset_review_ready.csv"),
    ("phase2_scripts", "scripts/*phase2*.py"),
]

FIELDS = ["relative_path", "category", "size_bytes", "sha256",
          "modified_utc_informational", "git_tracked"]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_tracked_paths() -> set[str] | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return {p.decode("utf-8") for p in out.split(b"\0") if p}


def collect() -> list[dict]:
    files: dict[str, str] = {}
    for category, pattern in SCOPE:
        for path in ROOT.glob(pattern):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            # Exclude v1 outputs and v1 tooling scripts: they are not v0 material.
            if (rel.startswith("phase2_v1/") or rel.startswith("scripts/phase2_v1_")
                    or "__pycache__" in rel):
                continue
            files.setdefault(rel, category)  # first matching category wins

    tracked = git_tracked_paths()
    rows = []
    for rel in sorted(files):
        path = ROOT / rel
        stat = path.stat()
        rows.append({
            "relative_path": rel,
            "category": files[rel],
            "size_bytes": stat.st_size,
            "sha256": sha256_of(path),
            "modified_utc_informational": datetime.fromtimestamp(
                stat.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git_tracked": "unknown" if tracked is None else str(rel in tracked).lower(),
        })
    return rows


def write_new(path: Path, text: str) -> None:
    # mode "x" refuses to overwrite an existing file.
    with path.open("x", encoding="utf-8", newline="") as fh:
        fh.write(text)


def create() -> int:
    for target in (MANIFEST, README):
        if target.exists():
            print(f"REFUSING: {target.relative_to(ROOT)} already exists. "
                  "Use --verify to compare against it.")
            return 1

    rows = collect()
    if not any(r["relative_path"] == PRIMARY_DATASET for r in rows):
        print(f"ERROR: primary dataset not found: {PRIMARY_DATASET}")
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    from io import StringIO
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_new(MANIFEST, buf.getvalue())

    primary = next(r for r in rows if r["relative_path"] == PRIMARY_DATASET)
    by_cat: dict[str, list[int]] = {}
    for r in rows:
        c = by_cat.setdefault(r["category"], [0, 0, 0])
        c[0] += 1
        c[1] += int(r["size_bytes"])
        c[2] += r["git_tracked"] == "true"
    untracked = sum(r["git_tracked"] != "true" for r in rows)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest_hash = sha256_of(MANIFEST)

    cat_lines = "\n".join(
        f"| {cat} | {n} | {size:,} | {trk} |" for cat, (n, size, trk) in sorted(by_cat.items())
    )
    readme = f"""# Phase 2 v0 — Provenance Record

Generated (UTC): {generated}
Generator: `scripts/phase2_v1_step1_provenance_manifest.py`
Manifest: `phase2_v1/00_provenance/phase2_v0_manifest.csv` (SHA-256 `{manifest_hash}`)

## Designation

The current Phase 2 materials are designated **Phase 2 v0 (AI-assisted)**.

- All S/F/D scores in the v0 dataset are AI-assisted decisions authorized by the
  researcher. The dataset itself records `human_annotation_claim = NOT_CLAIMED`
  for every record; `human_final_S/F/D` are empty.
- No independent human annotation or inter-annotator reliability exists in v0.
- v0 is preserved unchanged as the historical record. It is intended to be
  superseded by **Phase 2 v1** once independent human annotation and reliability
  assessment are completed. Until then, v0 is the only Phase 2 dataset, and
  it must be described as AI-assisted.

## Primary v0 dataset

| Field | Value |
|---|---|
| Path | `{PRIMARY_DATASET}` |
| Size (bytes) | {int(primary['size_bytes']):,} |
| SHA-256 | `{primary['sha256']}` |
| Git tracked | {primary['git_tracked']} |

## Files recorded

Total files: {len(rows)}. Not tracked by git at generation time: {untracked}.

| Category | Files | Bytes | Git-tracked |
|---|---:|---:|---:|
{cat_lines}

## Verification

Run `python scripts/phase2_v1_step1_provenance_manifest.py --verify`.
It re-hashes every file in scope and reports added, missing or changed files.
Modification times are informational and are not compared.

## Scope note

The manifest covers Phase 2 release files, Phase 2 reports and audit registers,
review batches, working annotation and calibration data, the upstream text
dataset used by Phase 2 (`data/processed/pilot_text_dataset_review_ready.csv`),
and Phase 2 scripts. It does not cover Phase 1 raw collection data, Phase 3
outputs or Phase 4 artifacts.
"""
    write_new(README, readme)

    print(f"Files recorded: {len(rows)} (not git-tracked: {untracked})")
    print(f"Primary dataset SHA-256: {primary['sha256']}")
    print(f"Created: {MANIFEST.relative_to(ROOT)}")
    print(f"Created: {README.relative_to(ROOT)}")
    return 0


def verify() -> int:
    if not MANIFEST.exists():
        print(f"ERROR: no manifest at {MANIFEST.relative_to(ROOT)}")
        return 1
    with MANIFEST.open(encoding="utf-8", newline="") as fh:
        recorded = {r["relative_path"]: r for r in csv.DictReader(fh)}
    current = {r["relative_path"]: r for r in collect()}

    missing = sorted(set(recorded) - set(current))
    added = sorted(set(current) - set(recorded))
    changed = sorted(
        p for p in set(recorded) & set(current)
        if recorded[p]["sha256"] != current[p]["sha256"]
        or str(recorded[p]["size_bytes"]) != str(current[p]["size_bytes"])
    )
    print(f"Recorded: {len(recorded)}  Current: {len(current)}")
    print(f"Missing: {len(missing)}  Added: {len(added)}  Changed: {len(changed)}")
    for label, items in (("MISSING", missing), ("ADDED", added), ("CHANGED", changed)):
        for p in items:
            print(f"  {label}: {p}")
    ok = not (missing or added or changed)
    print("VERIFICATION PASSED" if ok else "VERIFICATION FAILED")
    return 0 if ok else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verify", action="store_true",
                        help="re-hash files and compare with the existing manifest")
    args = parser.parse_args()
    return verify() if args.verify else create()


if __name__ == "__main__":
    sys.exit(main())
