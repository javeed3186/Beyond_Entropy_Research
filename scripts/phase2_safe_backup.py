"""Collision-safe backup creation for Phase 2 scripts (added 2026-11-22, backup collision protection work package).

safe_backup(src, dest_dir, prefix, suffix) copies src to a NEW file in dest_dir and returns its path.
- The name is unique by construction: <prefix>_<UTC YYYYmmddTHHMMSS.ffffff>Z_<8 random hex><suffix>.
- The file is created with exclusive creation (os.O_CREAT | os.O_EXCL): an existing file is never opened,
  truncated or overwritten. On a name collision a fresh name is drawn; after `attempts` collisions it fails.
- After writing, the backup is verified against the source byte-for-byte and by SHA-256, and the source is
  checked to be unchanged since it was read. Any failure raises BackupError; the caller must then stop before
  modifying the source. A backup that fails verification is left in place for inspection (never deleted here).
- Existing backups are never deleted, renamed or altered.
Scripts load this module by explicit file path, so `python -I` isolation is kept.
"""
import hashlib
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path


class BackupError(RuntimeError):
    """Backup could not be created or verified; the source must not be modified."""


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _default_name(prefix, suffix):
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%f")
    return f"{prefix}_{ts}Z_{secrets.token_hex(4)}{suffix}"


def safe_backup(src, dest_dir, prefix, suffix=".csv", attempts=5, _namer=None):
    src, dest_dir = Path(src), Path(dest_dir)
    data = src.read_bytes()
    digest = _sha256(data)
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise BackupError(f"backup directory unusable: {dest_dir}: {e}") from e
    if not dest_dir.is_dir():
        raise BackupError(f"backup directory is not a directory: {dest_dir}")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    for _ in range(attempts):
        dest = dest_dir / (_namer() if _namer else _default_name(prefix, suffix))
        try:
            fd = os.open(dest, flags, 0o644)
        except FileExistsError:
            continue          # never touch an existing file; draw a new name
        except OSError as e:
            raise BackupError(f"cannot create backup {dest}: {e}") from e
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
                fh.flush()
                os.fsync(fh.fileno())
            st = src.stat()
            os.utime(dest, (st.st_atime, st.st_mtime))   # keep the source's times, as shutil.copy2 did
        except OSError as e:
            raise BackupError(f"writing backup {dest} failed (left in place): {e}") from e
        written = dest.read_bytes()
        if written != data or _sha256(written) != digest:
            raise BackupError(f"backup {dest} does not match the source (left in place for inspection)")
        if _sha256(src.read_bytes()) != digest:
            raise BackupError(f"source {src} changed while it was being backed up")
        return dest
    raise BackupError(f"no unique backup name in {dest_dir} after {attempts} attempts")
