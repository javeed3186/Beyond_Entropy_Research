"""Add new rows to reports/Phase2/PHASE2_DECISION_LEDGER.csv with the same audit trail as
phase2_ledger_update.py (timestamped backup + one change-log line per added row). Refuses existing IDs and
refuses to add rows with status APPROVED/MODIFIED/REJECTED (those need a researcher decision via update).

Usage: python scripts/phase2_ledger_add_rows.py rows.json "reason"
rows.json: [{"decision_id": "...", "column": "value", ...}, ...]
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
new, reason = json.loads(Path(sys.argv[1]).read_text("utf-8")), sys.argv[2]
now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
rows = list(csv.DictReader(open(LEDGER, encoding="utf-8", newline="")))
cols = list(rows[0].keys())
ids = {r["decision_id"] for r in rows}
for n in new:
    if n["decision_id"] in ids:
        sys.exit(f"{n['decision_id']} already exists")
    if set(n) - set(cols):
        sys.exit(f"Unknown columns {set(n) - set(cols)}")
    if n.get("status") in {"APPROVED", "MODIFIED", "REJECTED"}:
        sys.exit("New rows cannot be added as decided; record the decision with phase2_ledger_update.py")
try:   # collision-safe backup, verified before the ledger or change log is touched
    bk_path = safe_backup_mod.safe_backup(LEDGER, BK, "PHASE2_DECISION_LEDGER")
except Exception as e:
    sys.exit(f"Backup failed; ledger and change log not modified: {e}")
with open(LOG, "a", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    for n in new:
        w.writerow([now, n["decision_id"], "(row added)", "", n.get("status", ""), reason])
rows += [{c: n.get(c, "") for c in cols} for n in new]
tmp = LEDGER.with_suffix(".tmp")
with open(tmp, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
tmp.replace(LEDGER)
print(f"added {len(new)} rows; backup ledger_backups/{bk_path.name}")
