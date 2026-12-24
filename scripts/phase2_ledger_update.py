"""Update rows of reports/Phase2/PHASE2_DECISION_LEDGER.csv with a full audit trail.

Each call: (1) copies the current ledger to reports/Phase2/ledger_backups/ with a timestamp, (2) applies the
field changes given in a JSON file, (3) appends one line per changed field to
reports/Phase2/PHASE2_DECISION_LEDGER_CHANGELOG.csv (old value, new value, reason, time).

Refuses to set status APPROVED / MODIFIED / REJECTED without a non-empty researcher_decision and
decision_date, and refuses unknown decision IDs or columns.

Usage: python scripts/phase2_ledger_update.py changes.json "reason for this update"
changes.json: {"DECISION_ID": {"column": "value", ...}, ...}
"""
import csv
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
import importlib.util
_spec = importlib.util.spec_from_file_location("phase2_safe_backup", Path(__file__).resolve().parent / "phase2_safe_backup.py")
safe_backup_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(safe_backup_mod)   # loaded by explicit path: python -I isolation is kept
R = Path(__file__).resolve().parents[1]
D = R / "reports" / "Phase2"
LEDGER, LOG, BK = D / "PHASE2_DECISION_LEDGER.csv", D / "PHASE2_DECISION_LEDGER_CHANGELOG.csv", D / "ledger_backups"
changes, reason = json.loads(Path(sys.argv[1]).read_text("utf-8")), sys.argv[2]
now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

rows = list(csv.DictReader(open(LEDGER, encoding="utf-8", newline="")))
cols = list(rows[0].keys())
idx = {r["decision_id"]: r for r in rows}
for did, ch in changes.items():
    if did not in idx:
        sys.exit(f"Unknown decision_id {did}")
    bad = set(ch) - set(cols)
    if bad:
        sys.exit(f"Unknown columns {bad}")
    new = {**idx[did], **ch}
    if new["status"] in {"APPROVED", "MODIFIED", "REJECTED"} and not (new["researcher_decision"] and new["decision_date"]):
        sys.exit(f"{did}: status {new['status']} requires researcher_decision and decision_date")

try:   # collision-safe backup, verified before the ledger or change log is touched
    bk_path = safe_backup_mod.safe_backup(LEDGER, BK, "PHASE2_DECISION_LEDGER")
except Exception as e:
    sys.exit(f"Backup failed; ledger and change log not modified: {e}")
log_new = not LOG.exists()
with open(LOG, "a", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    if log_new:
        w.writerow(["timestamp_utc", "decision_id", "column", "old_value", "new_value", "reason"])
    for did, ch in changes.items():
        for c, v in ch.items():
            if idx[did][c] != v:
                w.writerow([now, did, c, idx[did][c], v, reason])
                idx[did][c] = v
tmp = LEDGER.with_suffix(".tmp")
with open(tmp, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
tmp.replace(LEDGER)
print(f"updated {len(changes)} rows; backup ledger_backups/{bk_path.name}")
