"""Literal migration DDL, round-four era: sequences onward.

New tables carry real foreign-key references where they point at an
entity.  The sequence table is infrastructure, not an entity: it
hands out monotonic numbers inside the caller's write transaction so
generated identifiers never derive from a row count that a deletion
could rewind.
"""

from __future__ import annotations

from solarline.migrations_core import Migration

MIGRATIONS_ROUND4: list[Migration] = [
    (
        24,
        (
            """
    CREATE TABLE id_sequence (
        name TEXT PRIMARY KEY,
        next_value INTEGER NOT NULL
    )
    """,
            "INSERT INTO id_sequence (name, next_value) "
            "SELECT 'import_run', COUNT(*) + 1 FROM import_run",
        ),
    ),
]
