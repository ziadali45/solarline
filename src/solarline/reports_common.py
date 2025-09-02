"""Shared reporting-book shape: aggregate rows stated as data."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def aggregate_book(
    store: store.Store,
    as_of: str,
    rows: tuple[tuple[str, str, str, str], ...],
) -> Book:
    """Run one aggregate per (key, table, expression, where) row.

    Rows are literal declarations in reporting modules, never
    caller input. Unknown figures stay unknown: an aggregate
    over no rows that yields NULL is reported as None.
    """
    day = validation.parse_date("as_of", as_of)
    parts = [
        f"SELECT '{key}' AS k, {expression} AS v FROM {table} WHERE {where}"
        for key, table, expression, where in rows
    ]
    found = {row["k"]: row["v"] for row in store.query(" UNION ALL ".join(parts))}
    book: Book = {"as_of": day}
    for key, _table, _expression, _where in rows:
        book[key] = found.get(key)
    return book
