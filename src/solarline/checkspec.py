"""Check declaration shape shared by every checks registry."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    """One reconciliation query returning offending rows."""

    name: str
    description: str
    sql: str
    needs_as_of: bool = False


def checks_from(
    *rows: tuple[str, str, str] | tuple[str, str, str, bool],
) -> tuple[Check, ...]:
    """Build checks from compact (name, description, sql[, as_of]) rows."""
    return tuple(
        Check(name, description, sql, needs_as_of=bool(row[3]) if len(row) > 3 else False)
        for row in rows
        for name, description, sql in [row[:3]]
    )
