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


def field_checks(*specs: str) -> tuple[Check, ...]:
    """Build field-comparison checks from compact literal specs.

    Each spec is ``name|description|table|expected|actual|states|op``
    and flags rows in one of the comma-joined lifecycle states where
    ``actual op expected`` holds. Specs are literal declarations in
    checks registries, never caller input.
    """
    checks = []
    for spec in specs:
        name, description, table, expected, actual, states, op = spec.split("|")
        if op not in ("<", "<=", ">", ">=", "=", "!="):
            raise ValueError(f"unknown check operator {op!r} in {spec!r}")
        state_list = states.split(",")
        if len(state_list) == 1:
            where = f"state = '{state_list[0]}'"
        else:
            where = "state IN (" + ",".join(f"'{state}'" for state in state_list) + ")"
        sql = (
            f"SELECT id AS record_id, {expected} AS expected, {actual} AS actual "
            f"FROM {table} WHERE {where} AND {actual} {op} {expected}"
        )
        checks.append(Check(name, description, sql))
    return tuple(checks)
