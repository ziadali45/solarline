"""Backup and restore: owner-only copies, seated once registry locks.

Restore replaces the live database, so it requires the staff-manage
seat of the destination registry whenever that registry exists. The
live connection is closed before the file is swapped, and the WAL
sidecars of the old database never survive into the restored one.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

from solarline import audit, errors, permissions, store


def _integrity_ok(path: Path) -> bool:
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            row = conn.execute("PRAGMA integrity_check").fetchone()
            return bool(row) and row[0] == "ok"
        finally:
            conn.close()
    except sqlite3.Error:
        return False


def create_backup(store: store.Store, destination: str, actor: str) -> dict[str, object]:
    actor = audit.require_actor(actor)
    permissions.authorize(store, actor, "staff.manage")
    dest = Path(destination)
    if dest.resolve() == store.path.resolve():
        raise errors.InputError("bad_value", "backup destination is the live database")
    dest.parent.mkdir(parents=True, exist_ok=True)
    store.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    shutil.copyfile(store.path, dest)
    os.chmod(dest, 0o600)
    if not _integrity_ok(dest):
        dest.unlink(missing_ok=True)
        raise errors.RefusalError("backup_failed", "backup failed its integrity check")
    with store.transaction():
        audit.record(store, actor, "backup", dest.name, "create", {"path": str(dest)})
    return {"path": str(dest), "bytes": dest.stat().st_size}


def restore_backup(store: store.Store, source: str, actor: str) -> dict[str, object]:
    actor = audit.require_actor(actor)
    src = Path(source)
    if not src.exists():
        raise errors.InputError("bad_value", f"backup not found: {source}")
    if src.resolve() == store.path.resolve():
        raise errors.InputError("bad_value", "restore source is the live database")
    if not _integrity_ok(src):
        raise errors.RefusalError("backup_failed", "source failed its integrity check")
    # Seat check against the destination registry before any swap.
    permissions.authorize(store, actor, "staff.manage")
    destination = store.path
    staging = destination.with_suffix(destination.suffix + ".restore-tmp")
    shutil.copyfile(src, staging)
    os.chmod(staging, 0o600)
    if not _integrity_ok(staging):
        staging.unlink(missing_ok=True)
        raise errors.RefusalError("backup_failed", "staged restore failed integrity")
    store.close()
    for suffix in ("-wal", "-shm"):
        Path(str(destination) + suffix).unlink(missing_ok=True)
    os.replace(staging, destination)
    reopened = type(store)(destination)
    with reopened.transaction():
        audit.record(reopened, actor, "backup", src.name, "restore", {"path": str(src)})
    # Hand the live connection back: the caller's Store stays usable.
    store.conn = reopened.conn
    store._depth = 0
    return {"path": str(destination), "restored_from": str(src)}
