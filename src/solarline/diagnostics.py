"""Operational diagnostics: integrity, schema and backlog summary."""

from __future__ import annotations

from solarline.engine import Catalog
from solarline.reports import Book
from solarline.schema import latest_version, schema_version
from solarline.store import Store


def integrity(store: Store) -> Book:
    """SQLite integrity and foreign-key checks, reported not assumed."""
    rows = store.query("PRAGMA integrity_check")
    messages = [str(row.get("integrity_check")) for row in rows]
    fk_rows = store.query("PRAGMA foreign_key_check")
    return {
        "integrity_ok": messages == ["ok"],
        "integrity_messages": messages,
        "foreign_key_violations": len(fk_rows),
    }


def schema_status(store: Store) -> Book:
    """Current schema version against the latest migration."""
    current = schema_version(store)
    latest = latest_version()
    return {
        "schema_version": current,
        "latest_schema_version": latest,
        "up_to_date": current == latest,
    }


def backlog(store: Store, as_of: str) -> Book:
    """Open operational backlog counts at the as-of date."""
    queries = {
        "open_faults": (
            "SELECT COUNT(*) AS n FROM fault_ticket "
            "WHERE state IN ('open', 'triaged', 'in_progress')"
        ),
        "overdue_faults": (
            "SELECT COUNT(*) AS n FROM fault_ticket "
            "WHERE state IN ('open', 'triaged', 'in_progress') AND due_on < ?"
        ),
        "due_maintenance": (
            "SELECT COUNT(*) AS n FROM maintenance_plan WHERE state = 'active' AND next_due_on <= ?"
        ),
        "open_tasks": ("SELECT COUNT(*) AS n FROM task WHERE state IN ('open', 'doing')"),
        "overdue_invoices": ("SELECT COUNT(*) AS n FROM invoice WHERE state = 'overdue'"),
        "open_alerts": ("SELECT COUNT(*) AS n FROM monitoring_alert WHERE state != 'cleared'"),
        "sent_quotes": "SELECT COUNT(*) AS n FROM quote WHERE state = 'sent'",
        "active_contracts": ("SELECT COUNT(*) AS n FROM service_contract WHERE state = 'active'"),
        "expiring_contracts": (
            "SELECT COUNT(*) AS n FROM service_contract WHERE state = 'active' AND ends_on <= ?"
        ),
        "open_sla_credits": (
            "SELECT COUNT(*) AS n FROM sla_credit WHERE state IN ('raised', 'approved')"
        ),
        "open_purchase_orders": (
            "SELECT COUNT(*) AS n FROM purchase_order "
            "WHERE state IN ('sent', 'acknowledged', 'part_received')"
        ),
        "open_incidents": (
            "SELECT COUNT(*) AS n FROM incident_report "
            "WHERE state IN ('reported', 'investigating', 'actions_open')"
        ),
        "ppe_overdue": (
            "SELECT COUNT(*) AS n FROM ppe_item WHERE state = 'issued' AND inspection_due_on < ?"
        ),
    }
    result: Book = {"as_of": as_of}
    for name, sql in queries.items():
        params = (as_of,) if "?" in sql else ()
        row = store.aggregate(sql, params)
        result[name] = int(row.get("n") or 0)
    return result


def record_counts(store: Store, catalog: Catalog) -> Book:
    """Total records per entity, for capacity and migration checks."""
    counts: dict[str, int] = {}
    for entity in catalog.entities():
        row = store.aggregate(f"SELECT COUNT(*) AS n FROM {entity.table}")
        counts[entity.name] = int(row.get("n") or 0)
    return {"counts": counts, "total": sum(counts.values())}


def diagnose(store: Store, catalog: Catalog, as_of: str) -> Book:
    """One diagnostic bundle for runbooks and support calls."""
    return {
        "integrity": integrity(store),
        "schema": schema_status(store),
        "backlog": backlog(store, as_of),
        "records": record_counts(store, catalog),
    }
