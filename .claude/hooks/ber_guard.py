"""Beyond Entropy PreToolUse guard (project hook, 2026-11-26). Standard library only.

Blocks (exit code 2, reason on stderr), before the tool runs:
  1. Edit/Write/MultiEdit/NotebookEdit on protected V1 material (frozen dataset, V1 annotation/codebook folders,
     Phase 3 analysis, V1 model runs).
  2. Shell commands (Bash/PowerShell) that would delete, move, overwrite or edit protected V1 material.
  3. Any Read/Grep, or shell command, touching the two "never open" key files, except a pure hash command
     (sha256sum / Get-FileHash) used to verify that the file is unchanged.
Everything else is allowed (exit 0). If the hook input cannot be parsed it allows the call (fails open) so that a
hook bug never blocks unrelated work; the guardrail skill still applies.
"""
import json
import re
import sys

PROTECTED = [  # V1 material (paths relative to the repo root, forward slashes, lower-cased for matching)
    "phase2_final/",
    "phase2_v1/",
    "stage1_pilot_reliability/",
    "phase3_analysis/",
    "models/phase4/",
    "models/phase4_abs_v1/",
    "models/phase5_rs_v1/",
    "models/phase6_v1/",
]
KEYS = ["private_key_do_not_share", "pair_review_key_do_not_open"]
WRITE_VERBS = re.compile(
    r"(\brm\b|\bmv\b|\bcp\b|\brmdir\b|\bunlink\b|\btruncate\b|\bsed\s+-i|\btee\b|>|"
    r"remove-item|move-item|copy-item|set-content|add-content|out-file|clear-content|rename-item|new-item|\bdel\b|\berase\b)",
    re.I)
HASH_ONLY = re.compile(r"^\s*((cd\s+[^;&|]+)\s*(&&|;)\s*)?(sha256sum|get-filehash)\b[^;&|<>]*$", re.I)


def norm(s: str) -> str:
    return (s or "").replace("\\", "/").lower()


def block(msg: str) -> None:
    sys.stderr.write("BER guard: " + msg + " (see skill ber-project-guardrails). Ask the researcher if this is "
                     "really intended.\n")
    sys.exit(2)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        p = norm(ti.get("file_path") or ti.get("notebook_path"))
        if any(k in p for k in KEYS):
            block("writing a never-open key file is not allowed")
        if any(seg in p for seg in PROTECTED):
            block(f"'{ti.get('file_path')}' is protected V1 material and must not be modified")
    elif tool in ("Read", "Grep", "Glob"):
        p = norm(ti.get("file_path") or ti.get("path") or "") + " " + norm(ti.get("glob") or ti.get("pattern") or "")
        if tool != "Glob" and any(k in p for k in KEYS):
            block("this key file must never be opened (hash checks only)")
    elif tool in ("Bash", "PowerShell"):
        cmd = ti.get("command", "") or ""
        c = norm(cmd)
        if any(k in c for k in KEYS) and not HASH_ONLY.match(cmd):
            block("the command touches a never-open key file; only a pure sha256sum/Get-FileHash is allowed")
        # harmless stream redirections (2>/dev/null, 2>&1, 2>$null) are not writes
        stripped = re.sub(r"\d?>\s*(/dev/null|&\d|\$null)", "", cmd, flags=re.I)
        if any(seg in c for seg in PROTECTED) and WRITE_VERBS.search(stripped):
            block("the command may delete, move or overwrite protected V1 material")
    sys.exit(0)


if __name__ == "__main__":
    main()
