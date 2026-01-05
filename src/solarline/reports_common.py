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


def spec_book(store: store.Store, as_of: str, *specs: str) -> Book:
    """Aggregate book from compact row specs stated as data.

    Each spec is ``key table sum:field states`` or
    ``key table count states`` where states is one lifecycle state
    or several joined by commas. Specs are literal declarations in
    reporting modules, never caller input; the composed query is
    the same UNION ALL ``aggregate_book`` runs.
    """
    rows = []
    for spec in specs:
        key, table, measure, states = spec.split(" ")
        state_list = states.split(",")
        if len(state_list) == 1:
            where = f"state = '{state_list[0]}'"
        else:
            where = "state IN (" + ",".join(f"'{state}'" for state in state_list) + ")"
        if measure == "count":
            expression = "COUNT(*)"
        elif measure.startswith("sum:"):
            expression = f"COALESCE(SUM({measure[4:]}), 0)"
        else:
            raise ValueError(f"unknown book measure {measure!r} in {spec!r}")
        rows.append((key, table, expression, where))
    return aggregate_book(store, as_of, tuple(rows))
