"""Data operations reporting book: import lineage and quarantine."""

from __future__ import annotations

from typing import Any

from solarline import validation
from solarline.store import Store

Book = dict[str, Any]


def dataops_book(store: Store, as_of: str) -> Book:
    """Import runs by outcome with quarantine awaiting review."""
    day = validation.parse_date("as_of", as_of)
    runs = store.query(
        "SELECT state, COUNT(*) AS runs, "
        "COALESCE(SUM(rows_received), 0) AS received, "
        "COALESCE(SUM(rows_imported), 0) AS imported, "
        "COALESCE(SUM(rows_quarantined), 0) AS quarantined "
        "FROM import_run GROUP BY state ORDER BY state"
    )
    by_code = store.query(
        "SELECT error_code, COUNT(*) AS n FROM quarantine_record "
        "WHERE state IN ('quarantined', 'reviewed') "
        "GROUP BY error_code ORDER BY n DESC, error_code"
    )
    awaiting = store.aggregate(
        "SELECT COUNT(*) AS n FROM quarantine_record WHERE state = 'quarantined'"
    )
    recent = store.query(
        "SELECT id, entity_name, source, started_on, state, "
        "rows_received, rows_imported, rows_quarantined "
        "FROM import_run WHERE started_on <= ? ORDER BY started_on DESC, id DESC LIMIT 20",
        (day,),
    )
    return {
        "as_of": day,
        "runs_by_state": runs,
        "quarantine_by_code": by_code,
        "quarantine_awaiting_review": int(awaiting.get("n") or 0),
        "recent_runs": recent,
    }
