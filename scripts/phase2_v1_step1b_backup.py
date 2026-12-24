"""Phase 2 v1 - Step 1b: verified off-repo backup of the Phase 2 v0 files.

Reads the Step 1 manifest (phase2_v1/00_provenance/phase2_v0_manifest.csv),
confirms every listed file still matches its recorded SHA-256, packs them
(plus the manifest and its README) into one timestamped ZIP, verifies every
ZIP member against the manifest, and copies the ZIP to each destination.

Nothing inside the repository is created, modified or deleted.
Existing backups are never overwritten.

Usage:
    python scripts/phase2_v1_step1b_backup.py --dest DIR [--dest DIR ...]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROV = ROOT / "phase2_v1" / "00_provenance"
MANIFEST = PROV / "phase2_v0_manifest.csv"
README = PROV / "README_PHASE2_V0_PROVENANCE.md"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_member(zf: zipfile.ZipFile, name: str) -> str:
    h = hashlib.sha256()
    with zf.open(name) as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> list[dict]:
    with MANIFEST.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", action="append", required=True,
                        help="backup destination directory (repeatable)")
    args = parser.parse_args()

    dests = [Path(d).resolve() for d in args.dest]
    for d in dests:
        if d == ROOT or ROOT in d.parents:
            print(f"ERROR: destination is inside the repository: {d}")
            return 1
    for f in (MANIFEST, README):
        if not f.exists():
            print(f"ERROR: missing Step 1 output {f.relative_to(ROOT)}; run Step 1 first.")
            return 1

    rows = load_manifest()

    # 1. Source files must still match the manifest.
    print(f"Checking {len(rows)} source files against the manifest...")
    bad = []
    for r in rows:
        p = ROOT / r["relative_path"]
        if not p.is_file() or sha256_file(p) != r["sha256"]:
            bad.append(r["relative_path"])
    if bad:
        print(f"ERROR: {len(bad)} files no longer match the manifest; backup aborted:")
        for b in bad:
            print("  ", b)
        return 1

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    zip_name = f"phase2_v0_backup_{stamp}.zip"
    manifest_hash = sha256_file(MANIFEST)

    # 2. Build the ZIP in the first destination.
    first = dests[0]
    first.mkdir(parents=True, exist_ok=True)
    zip_path = first / zip_name
    if zip_path.exists():
        print(f"ERROR: {zip_path} already exists.")
        return 1
    print(f"Writing {zip_path} ...")
    with zipfile.ZipFile(zip_path, "x", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as zf:
        for r in rows:
            zf.write(ROOT / r["relative_path"], arcname=r["relative_path"])
        for f in (MANIFEST, README):
            zf.write(f, arcname=f.relative_to(ROOT).as_posix())

    # 3. Verify every ZIP member against the manifest.
    expected = {r["relative_path"]: r["sha256"] for r in rows}
    expected[MANIFEST.relative_to(ROOT).as_posix()] = manifest_hash
    expected[README.relative_to(ROOT).as_posix()] = sha256_file(README)
    with zipfile.ZipFile(zip_path) as zf:
        if zf.testzip() is not None:
            print("ERROR: ZIP CRC check failed.")
            return 1
        names = set(zf.namelist())
        if names != set(expected):
            print("ERROR: ZIP member list differs from manifest.")
            return 1
        mismatched = [n for n in sorted(names) if sha256_member(zf, n) != expected[n]]
    if mismatched:
        print(f"ERROR: {len(mismatched)} ZIP members do not match their hashes.")
        return 1
    zip_hash = sha256_file(zip_path)
    print(f"ZIP verified: {len(names)} members match. ZIP SHA-256 {zip_hash}")

    receipt = (
        f"Phase 2 v0 backup receipt\n"
        f"Created (UTC): {stamp}\n"
        f"Source repository: {ROOT}\n"
        f"Archive: {zip_name}\n"
        f"Archive SHA-256: {zip_hash}\n"
        f"Archive size (bytes): {zip_path.stat().st_size}\n"
        f"Members: {len(names)} ({len(rows)} Phase 2 files + manifest + README)\n"
        f"Manifest SHA-256: {manifest_hash}\n"
        f"Verification: every member re-hashed and matched the manifest.\n"
    )

    def write_receipt(d: Path) -> None:
        with (d / f"{zip_name}.receipt.txt").open("x", encoding="utf-8") as fh:
            fh.write(receipt)
        with (d / f"{zip_name}.sha256").open("x", encoding="utf-8") as fh:
            fh.write(f"{zip_hash}  {zip_name}\n")

    write_receipt(first)

    # 4. Copy to remaining destinations and verify the copy.
    for d in dests[1:]:
        d.mkdir(parents=True, exist_ok=True)
        target = d / zip_name
        if target.exists():
            print(f"ERROR: {target} already exists.")
            return 1
        shutil.copy2(zip_path, target)
        if sha256_file(target) != zip_hash:
            print(f"ERROR: copy at {target} does not match the original ZIP.")
            return 1
        write_receipt(d)
        print(f"Copied and verified: {target}")

    print("BACKUP COMPLETE")
    for d in dests:
        print("  ", d / zip_name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
