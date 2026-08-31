"""Diary and literal search across operational records."""

from __future__ import annotations

from typing import Any

from solarline import engine, errors, reports_diary, store, validation
from solarline.reports_common import Book


def diary(store: store.Store, as_of: str) -> Book:
    """Everything due on or before the date, across operational areas."""
    day = validation.parse_date("as_of", as_of)
    sources = reports_diary.DIARY_SOURCES
    items: list[dict[str, Any]] = []
    for entity, sql in sources:
        for row in store.query(sql, (day,)):
            items.append({"entity": entity, **row})
    items.sort(key=lambda r: (str(r["due_on"]), str(r["entity"]), str(r["id"])))
    return {"as_of": day, "items": items}


def search(store: store.Store, catalog: engine.Catalog, text: str, limit: int = 20) -> Book:
    """Literal substring search over summary fields, one query per entity."""
    if not text.strip():
        raise errors.InputError("bad_value", "search text must not be blank")
    pattern = f"%{validation.escape_like(text.strip())}%"
    hits: list[dict[str, Any]] = []
    for entity in catalog.entities():
        if len(hits) >= limit:
            break
        fields = entity.summary_fields or ("id",)
        clauses = " OR ".join(f"{name} LIKE ? ESCAPE '\\'" for name in fields)
        rows = store.query(
            f"SELECT id, state FROM {entity.table} WHERE {clauses} ORDER BY id LIMIT ?",
            (*[pattern for _ in fields], limit - len(hits)),
        )
        for row in rows:
            hits.append({"entity": entity.name, **row})
    return {"query": text, "hits": hits}
