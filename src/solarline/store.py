"""SQLite persistence: bound parameters, one transaction boundary.

Identifiers reach SQL only through closed allowlists derived from the
declarations; values are always bound. Multi-row writes run inside
``BEGIN IMMEDIATE`` so check-then-write sequences re-read under the
write lock, and nested calls join the outer transaction.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from solarline import errors

_IDENT_RE = re.compile(r"^[a-z][a-z0-9_]*$")

Row = dict[str, Any]


def check_identifier(name: str) -> str:
    if not _IDENT_RE.match(name):
        raise errors.InputError("bad_identifier", f"unsafe identifier: {name!r}")
    return name


class Store:
    """One database file, created owner-only (0600)."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if self.path.parent != Path(""):
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path), isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("PRAGMA busy_timeout=5000")
        # Tighten pre-existing files too: the database holds the ledger.
        # POSIX modes only; Windows ACLs are the operator's boundary.
        if os.name == "posix":
            os.chmod(self.path, 0o600)
            for suffix in ("-wal", "-shm"):
                sidecar = Path(str(self.path) + suffix)
                if sidecar.exists():
                    os.chmod(sidecar, 0o600)
        self._depth = 0

    def close(self) -> None:
        self.conn.close()

    def adopt(self, other: Store) -> None:
        """Take over another store's live connection for this path."""
        self.conn = other.conn
        self._depth = 0

    @contextmanager
    def transaction(self) -> Iterator[None]:
        """Write transaction; nested calls join the outer boundary."""
        if self._depth:
            self._depth += 1
            try:
                yield
            finally:
                self._depth -= 1
            return
        self.conn.execute("BEGIN IMMEDIATE")
        self._depth = 1
        try:
            yield
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        else:
            self.conn.execute("COMMIT")
        finally:
            self._depth = 0

    @contextmanager
    def savepoint(self, name: str) -> Iterator[None]:
        """Per-row isolation inside an import transaction."""
        check_identifier(name)
        self.conn.execute(f"SAVEPOINT {name}")
        try:
            yield
        except BaseException:
            self.conn.execute(f"ROLLBACK TO {name}")
            self.conn.execute(f"RELEASE {name}")
            raise
        else:
            self.conn.execute(f"RELEASE {name}")

    def query(self, sql: str, params: Sequence[Any] = ()) -> list[Row]:
        cursor = self.conn.execute(sql, tuple(params))
        return [dict(row) for row in cursor.fetchall()]

    def query_one(self, sql: str, params: Sequence[Any] = ()) -> Row | None:
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def execute(self, sql: str, params: Sequence[Any] = ()) -> int:
        cursor = self.conn.execute(sql, tuple(params))
        return cursor.rowcount

    def insert_row(self, table: str, values: Row) -> None:
        check_identifier(table)
        columns = [check_identifier(name) for name in values]
        marks = ", ".join("?" for _ in columns)
        sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})"
        self.execute(sql, [values[name] for name in columns])

    def update_row(self, table: str, record_id: str, values: Row) -> int:
        check_identifier(table)
        if not values:
            raise errors.InputError("bad_value", "nothing to update")
        columns = [check_identifier(name) for name in values]
        assigns = ", ".join(f"{name} = ?" for name in columns)
        sql = f"UPDATE {table} SET {assigns} WHERE id = ?"
        return self.execute(sql, [values[name] for name in columns] + [record_id])

    def fetch(self, table: str, record_id: str) -> Row | None:
        check_identifier(table)
        return self.query_one(f"SELECT * FROM {table} WHERE id = ?", (record_id,))

    def fetch_required(self, table: str, record_id: str) -> Row:
        """Fetch one row or raise the typed not-found error."""
        row = self.fetch(table, record_id)
        if row is None:
            raise errors.not_found(table, record_id)
        return row

    def fetch_many(self, table: str, record_ids: Sequence[str]) -> list[Row]:
        """IN-list via one JSON parameter, never string-built placeholders."""
        check_identifier(table)
        if not record_ids:
            return []
        payload = json.dumps(list(record_ids))
        sql = f"SELECT * FROM {table} WHERE id IN (SELECT value FROM json_each(?))"
        return self.query(sql, (payload,))

    def list_rows(
        self,
        table: str,
        state: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Row]:
        check_identifier(table)
        if state is None:
            return self.query(
                f"SELECT * FROM {table} ORDER BY id LIMIT ? OFFSET ?",
                (limit, offset),
            )
        return self.query(
            f"SELECT * FROM {table} WHERE state = ? ORDER BY id LIMIT ? OFFSET ?",
            (state, limit, offset),
        )

    def count_rows(self, table: str, state: str | None = None) -> int:
        check_identifier(table)
        if state is None:
            row = self.query_one(f"SELECT COUNT(*) AS n FROM {table}")
        else:
            row = self.query_one(f"SELECT COUNT(*) AS n FROM {table} WHERE state = ?", (state,))
        return int(row["n"]) if row else 0

    def aggregate(self, sql: str, params: Sequence[Any] = ()) -> Row:
        row = self.query_one(sql, params)
        return row if row is not None else {}

    def next_sequence(self, name: str) -> int:
        """Next monotonic value for a named sequence.

        Must run inside the caller's write transaction: the upsert and
        the row it identifies commit or roll back together, and the
        write lock serialises competing allocators.
        """
        check_identifier(name)
        if not self._depth:
            raise errors.InputError("bad_value", "sequence allocation needs a write transaction")
        row = self.query_one(
            "INSERT INTO id_sequence (name, next_value) VALUES (?, 2) "
            "ON CONFLICT(name) DO UPDATE SET next_value = next_value + 1 "
            "RETURNING next_value - 1 AS allocated",
            (name,),
        )
        return int(row["allocated"]) if row else 1

    def table_exists(self, table: str) -> bool:
        check_identifier(table)
        row = self.query_one(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table,),
        )
        return row is not None
