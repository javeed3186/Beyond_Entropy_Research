"""Beyond Entropy V2 — freeze manifests, append-only and reproducibility checks (Phase 1A foundation, 2026-11-24).

Why a separate module: freezing is the integrity boundary between layers (architecture §G). It must not depend
on table semantics (v2_schema) or algorithms (v2_dedup), only on bytes. Standard library only.

Manifest (manifests/<layer>_<tag>.manifest.json):
  layer, tag, schema_version, created_utc, code_git_hash, parent_manifest_sha256s, files[{path, sha256, bytes,
  rows}], manifest_sha256 (sha256 of the canonical JSON of everything else; excludes created_utc so two builds of
  identical content give the same content hash).
Freezing writes the manifest with exclusive creation (an existing tag can never be overwritten) and appends one
row to FREEZES.csv.

CLI:
  python -I -B v2_manifest.py verify <manifest.json> <root>          exit 0 = intact
  python -I -B v2_manifest.py append-only <old_manifest.json> <root> exit 0 = every file only grew by appending
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

MANIFEST_VERSION = "V2-MANIFEST-v0.1-2026-11-24"
_CHUNK = 1 << 20


def file_sha256(path: str, limit: int | None = None) -> str:
    h = hashlib.sha256()
    remaining = limit
    with open(path, "rb") as f:
        while True:
            n = _CHUNK if remaining is None else min(_CHUNK, remaining)
            if n == 0:
                break
            b = f.read(n)
            if not b:
                break
            h.update(b)
            if remaining is not None:
                remaining -= len(b)
    return h.hexdigest()


def count_rows(path: str):
    if path.endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            return max(sum(1 for _ in csv.reader(f)) - 1, 0)
    if path.endswith(".jsonl"):
        with open(path, encoding="utf-8") as f:
            return sum(1 for line in f if line.strip())
    return None


def _rel(root: str, path: str) -> str:
    rel = os.path.relpath(os.path.abspath(path), os.path.abspath(root))
    if rel.startswith(".."):
        raise ValueError(f"{path} is outside the manifest root {root}")
    return rel.replace(os.sep, "/")


def _content_hash(m: dict) -> str:
    body = {k: v for k, v in m.items() if k not in ("manifest_sha256", "created_utc")}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def build_manifest(root: str, files, *, layer: str, tag: str, schema_version: str,
                   code_git_hash: str = "", parents=()) -> dict:
    entries = []
    for p in sorted(files, key=lambda x: _rel(root, x)):
        entries.append({"path": _rel(root, p), "sha256": file_sha256(p), "bytes": os.path.getsize(p),
                        "rows": count_rows(p)})
    if len({e["path"] for e in entries}) != len(entries):
        raise ValueError("duplicate file in manifest")
    m = {"manifest_version": MANIFEST_VERSION, "layer": layer, "tag": tag, "schema_version": schema_version,
         "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
         "code_git_hash": code_git_hash, "parent_manifest_sha256s": sorted(parents), "files": entries}
    m["manifest_sha256"] = _content_hash(m)
    return m


def freeze(manifest: dict, manifests_dir: str) -> str:
    """Write the manifest (exclusive create) and append to FREEZES.csv. Returns the manifest path."""
    os.makedirs(manifests_dir, exist_ok=True)
    path = os.path.join(manifests_dir, f"{manifest['layer']}_{manifest['tag']}.manifest.json")
    with open(path, "x", encoding="utf-8", newline="\n") as f:  # FileExistsError if the tag exists
        json.dump(manifest, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    reg = os.path.join(manifests_dir, "FREEZES.csv")
    new = not os.path.exists(reg)
    with open(reg, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["layer", "tag", "created_utc", "manifest_file", "manifest_sha256", "n_files"])
        w.writerow([manifest["layer"], manifest["tag"], manifest["created_utc"], os.path.basename(path),
                    manifest["manifest_sha256"], len(manifest["files"])])
    return path


def load_manifest(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def verify_manifest(manifest: dict, root: str) -> dict:
    """Recompute every hash. Reports self-hash tampering, missing files, and changed bytes/rows."""
    problems = []
    if _content_hash(manifest) != manifest.get("manifest_sha256"):
        problems.append("manifest_sha256 does not match manifest content (manifest edited after freeze)")
    for e in manifest["files"]:
        p = os.path.join(root, e["path"])
        if not os.path.exists(p):
            problems.append(f"missing: {e['path']}")
            continue
        if os.path.getsize(p) != e["bytes"] or file_sha256(p) != e["sha256"]:
            problems.append(f"changed: {e['path']}")
    return {"ok": not problems, "problems": problems, "n_files": len(manifest["files"])}


def check_append_only(old_manifest: dict, root: str) -> dict:
    """Each file in the old manifest must still exist, be at least as long, and start with the old bytes."""
    problems = []
    for e in old_manifest["files"]:
        p = os.path.join(root, e["path"])
        if not os.path.exists(p):
            problems.append(f"deleted: {e['path']}")
        elif os.path.getsize(p) < e["bytes"]:
            problems.append(f"truncated: {e['path']}")
        elif file_sha256(p, limit=e["bytes"]) != e["sha256"]:
            problems.append(f"rewritten (prefix changed): {e['path']}")
    return {"ok": not problems, "problems": problems}


def compare_manifests(a: dict, b: dict) -> dict:
    """Reproducibility check: same files with identical hashes? (created_utc is ignored by design.)"""
    fa = {e["path"]: e["sha256"] for e in a["files"]}
    fb = {e["path"]: e["sha256"] for e in b["files"]}
    return {"identical": fa == fb and a["manifest_sha256"] == b["manifest_sha256"],
            "only_in_a": sorted(set(fa) - set(fb)), "only_in_b": sorted(set(fb) - set(fa)),
            "different": sorted(p for p in set(fa) & set(fb) if fa[p] != fb[p])}


def main(argv):
    if len(argv) == 4 and argv[1] in ("verify", "append-only"):
        m = load_manifest(argv[2])
        rep = verify_manifest(m, argv[3]) if argv[1] == "verify" else check_append_only(m, argv[3])
        print(json.dumps(rep, indent=2))
        return 0 if rep["ok"] else 1
    print("usage: v2_manifest.py verify|append-only <manifest.json> <root>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
