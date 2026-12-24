"""Create the read-only reference directory the tests need, from the repository files (read only).

python -I -B prepare_ref_dir.py REPO_ROOT NEW_DIR

NEW_DIR must not exist and must lie outside any git repository. Each file is copied byte-for-byte, its SHA-256
checked against the value the tests were validated with, and made read-only. The superseded disagreement-log
template (needed by a refusal test) comes from tests/fixtures/."""
import hashlib
import os
import shutil
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {  # repository path -> (name in NEW_DIR, expected SHA-256)
    "phase2_v1/07_annotation_package_PREP/ANNOTATOR/04_ANNOTATION_WORKBOOK_TEMPLATE_draft-0.5_BLANK.xlsx":
        ("04_ANNOTATION_WORKBOOK_TEMPLATE_draft-0.5_BLANK.xlsx", "8bd517372a357a84aeede12122e12ca0fed1b96b63b2b2c54e0bc8a516d3b8aa"),
    "phase2_v1/07_annotation_package_PREP/CONFIDENTIAL/ITEM_KEY_TEMPLATE.csv":
        ("ITEM_KEY_TEMPLATE.csv", "5a8300a64f9e11f9fbc07114e2bb600e2a1d861afa6b886cc098a490cbfa4899"),
    "phase2_v1/04_codebook/templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv":
        ("ANNOTATION_DATA_TEMPLATE_draft-0.5.csv", "b1523136400f35be91115c309ae242a21e52f0ed2cd31b9608dc6a46b3f0df9b"),
    "phase2_v1/07_annotation_package_PREP/COORDINATOR/04_DISAGREEMENT_LOG_TEMPLATE.csv":
        ("coordinator_templates_rev_1347/04_DISAGREEMENT_LOG_TEMPLATE.csv", "56082044df8bf372a0e0a0786ee52212c8293fc8522e8e666bc74385c9dcdd0d"),
    "phase2_v1/07_annotation_package_PREP/COORDINATOR/05_ADJUDICATION_LOG_TEMPLATE.csv":
        ("coordinator_templates_rev_1347/05_ADJUDICATION_LOG_TEMPLATE.csv", "a4728b8f20709bb3ad5e18591f2d35b7edf946ab45cfef1f9fca08337a389801"),
    "scripts/phase2_safe_backup.py":
        ("phase2_safe_backup.py", "bdda6899913cfe5470eb2d06b5e77f1ed9be2d7e340f4dfd8b442fdc5df90af6"),
    "scripts/phase2_v1_runC_krippendorff_alpha.py":
        ("phase2_v1_runC_krippendorff_alpha.py", "e7816ba3ad736e7d0778eb08e33ab38ad774e3e1583050db6caf5445a953fb17"),
}
FIXTURES = {"fixtures/04_DISAGREEMENT_LOG_TEMPLATE_superseded.csv":
            ("04_DISAGREEMENT_LOG_TEMPLATE.csv", "b0381491cc22804da0e3361be91d517219ffda5c0cae0da981fb875614d8175c")}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    repo, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if out.exists():
        sys.exit(f"REFUSING: {out} exists")
    if any((q / ".git").exists() for q in [out.parent, *out.parent.parents]):
        sys.exit(f"REFUSING: {out} is inside a git repository")
    todo = [(repo / k, v) for k, v in FILES.items()] + [(HERE / k, v) for k, v in FIXTURES.items()]
    for src, (_, h) in todo:
        if sha(src) != h:
            sys.exit(f"REFUSING: {src} has SHA-256 {sha(src)}, expected {h}; the tests were validated against {h}")
    out.mkdir(parents=True)
    for src, (name, h) in todo:
        dst = out / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        if sha(dst) != h:
            sys.exit(f"copy of {src} does not verify")
        os.chmod(dst, stat.S_IREAD)
    print(f"reference directory ready: {out} ({len(todo)} files, all hashes verified, read-only)")


if __name__ == "__main__":
    main()
