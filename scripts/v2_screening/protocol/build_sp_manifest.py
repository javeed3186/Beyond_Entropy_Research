"""Build (or verify) the SP-v1 screening-protocol manifest.

  python -I -B build_sp_manifest.py            -> write MANIFEST.json with status DRAFT_NOT_FROZEN (allowed to replace a
                                                  DRAFT manifest; refuses to touch a FROZEN one)
  python -I -B build_sp_manifest.py --verify   -> exit 0 if every listed hash matches, 1 otherwise
  python -I -B build_sp_manifest.py --freeze   -> researcher-only step after approval: status FROZEN (refuses if
                                                  already frozen). NOT run in Command 9.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BUNDLE = Path(__file__).resolve().parent / "SP-v1"
VERSION = "SP-v1"
COMPONENTS = [
    ("01_RELEVANCE_CRITERIA.md", "relevance criteria, decision hierarchy, article-status/pre-event/roundup/ambiguity rules"),
    ("02_EVENT_SCOPE_CARDS.md", "event scope cards (10)"),
    ("03_REASON_CODES.csv", "reason-code table"),
    ("04_SCREENING_GUIDE.md", "researcher-facing screening guide"),
    ("05_AMENDMENT_POLICY.md", "freeze, decision-change and amendment policy"),
    ("06_DECISION_LOG.md", "decision log"),
    ("07_WORKED_EXAMPLES.json", "synthetic worked examples (machine-checked)"),
]
CODEBOOK_REFERENCE = "phase2_v1/04_codebook/PHASE2_ANNOTATION_CODEBOOK_draft-0.5.md (reference only; unchanged)"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build(status: str) -> dict:
    return {
        "version": VERSION, "status": status,
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "components": [{"file": f, "content": c, "sha256": sha(BUNDLE / f)} for f, c in COMPONENTS],
        "codebook_reference": CODEBOOK_REFERENCE,
        "implementation_files": ["scripts/v2_screening/screening_workflow.py (REASON_CODES, PROTOCOL_VERSION)",
                                 "scripts/v2_data/v2_schema.py (REASON_CODES)"],
    }


def verify(bundle: Path = BUNDLE) -> list[str]:
    m = json.loads((bundle / "MANIFEST.json").read_text(encoding="utf-8"))
    errs = [f"{c['file']}: hash mismatch" for c in m["components"]
            if not (bundle / c["file"]).is_file() or sha(bundle / c["file"]) != c["sha256"]]
    listed = {c["file"] for c in m["components"]}
    errs += [f"{f}: not in manifest" for f, _ in COMPONENTS if f not in listed]
    return errs


def main(argv):
    path = BUNDLE / "MANIFEST.json"
    if "--verify" in argv:
        errs = verify()
        print(json.dumps({"valid": not errs, "errors": errs}, indent=2))
        return 0 if not errs else 1
    if path.exists() and json.loads(path.read_text(encoding="utf-8")).get("status") == "FROZEN":
        raise SystemExit("MANIFEST is FROZEN; create an amendment version instead")
    status = "FROZEN" if "--freeze" in argv else "DRAFT_NOT_FROZEN"
    path.write_text(json.dumps(build(status), indent=2) + "\n", encoding="utf-8")
    print(path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
