"""Migration runner: contiguous versions applied atomically."""

from __future__ import annotations

from solarline.errors import InputError
from solarline.migrations import MIGRATIONS, Migration
from solarline.store import Store

__all__ = ["MIGRATIONS", "Migration", "latest_version", "migrate", "schema_version"]


def schema_version(store: Store) -> int:
    row = store.query_one("PRAGMA user_version")
    return int(row["user_version"]) if row else 0


def check_contiguous(migrations: list[Migration]) -> None:
    versions = [version for version, _ in migrations]
    if versions != list(range(1, len(versions) + 1)):
        raise InputError("bad_schema", f"migration versions not contiguous: {versions}")


def migrate(store: Store) -> int:
    """Apply pending migrations in one transaction; return new version."""
    check_contiguous(MIGRATIONS)
    current = schema_version(store)
    pending = [(v, ddl) for v, ddl in MIGRATIONS if v > current]
    if not pending:
        return current
    with store.transaction():
        for version, statements in pending:
            for statement in statements:
                store.execute(statement)
            store.execute(f"PRAGMA user_version = {int(version)}")
    return schema_version(store)


def latest_version() -> int:
    return MIGRATIONS[-1][0] if MIGRATIONS else 0
