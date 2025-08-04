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

    Unknown figures stay unknown: an aggregate over no rows that
    yields NULL is reported as None, never zero.
    """
    day = validation.parse_date("as_of", as_of)
    book: Book = {"as_of": day}
    for key, table, expression, where in rows:
        row = store.aggregate(f"SELECT {expression} AS v FROM {table} WHERE {where}")
        book[key] = row["v"] if row["v"] is not None else None
    return book
