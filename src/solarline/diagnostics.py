"""Operational diagnostics: integrity, schema and backlog summary."""

from __future__ import annotations

from solarline import store
from solarline.engine import Catalog
from solarline.reports import Book
from solarline.schema import latest_version, schema_version


def integrity(store: store.Store) -> Book:
    """SQLite integrity and foreign-key checks, reported not assumed."""
    rows = store.query("PRAGMA integrity_check")
    messages = [str(row.get("integrity_check")) for row in rows]
    fk_rows = store.query("PRAGMA foreign_key_check")
    return {
        "integrity_ok": messages == ["ok"],
        "integrity_messages": messages,
        "foreign_key_violations": len(fk_rows),
    }


def schema_status(store: store.Store) -> Book:
    """Current schema version against the latest migration."""
    current = schema_version(store)
    latest = latest_version()
    return {
        "schema_version": current,
        "latest_schema_version": latest,
        "up_to_date": current == latest,
    }


def backlog(store: store.Store, as_of: str) -> Book:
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
        "new_leads": "SELECT COUNT(*) AS n FROM lead WHERE state = 'new'",
        "overdue_activities": (
            "SELECT COUNT(*) AS n FROM sales_activity WHERE state = 'planned' AND due_on < ?"
        ),
        "open_opportunities": (
            "SELECT COUNT(*) AS n FROM opportunity "
            "WHERE state IN ('open', 'proposal', 'negotiation')"
        ),
        "running_campaigns": ("SELECT COUNT(*) AS n FROM campaign WHERE state = 'running'"),
        "active_tariff_plans": ("SELECT COUNT(*) AS n FROM tariff_plan WHERE state = 'active'"),
        "expiring_tariff_plans": (
            "SELECT COUNT(*) AS n FROM tariff_plan WHERE state = 'active' AND valid_until <= ?"
        ),
        "open_commitments": (
            "SELECT COUNT(*) AS n FROM savings_commitment WHERE state = 'committed'"
        ),
        "failed_components": ("SELECT COUNT(*) AS n FROM asset_component WHERE state = 'failed'"),
        "transfers_in_transit": (
            "SELECT COUNT(*) AS n FROM asset_transfer WHERE state = 'in_transit'"
        ),
        "active_communities": ("SELECT COUNT(*) AS n FROM energy_community WHERE state = 'active'"),
        "open_member_bills": (
            "SELECT COUNT(*) AS n FROM member_bill WHERE state IN ('issued', 'overdue')"
        ),
        "overdue_member_bills": (
            "SELECT COUNT(*) AS n FROM member_bill "
            "WHERE state IN ('issued', 'overdue') AND due_on < ?"
        ),
        "draft_allocation_periods": (
            "SELECT COUNT(*) AS n FROM allocation_period WHERE state = 'draft'"
        ),
        "faulted_charge_points": ("SELECT COUNT(*) AS n FROM charge_point WHERE state = 'faulted'"),
        "open_charging_sessions": (
            "SELECT COUNT(*) AS n FROM charging_session WHERE state = 'open'"
        ),
        "expiring_charging_tariffs": (
            "SELECT COUNT(*) AS n FROM charging_tariff WHERE state = 'active' AND valid_until <= ?"
        ),
    }
    result: Book = {"as_of": as_of}
    for name, sql in queries.items():
        params = (as_of,) if "?" in sql else ()
        row = store.aggregate(sql, params)
        result[name] = int(row.get("n") or 0)
    return result


def record_counts(store: store.Store, catalog: Catalog) -> Book:
    """Total records per entity, for capacity and migration checks."""
    counts: dict[str, int] = {}
    for entity in catalog.entities():
        row = store.aggregate(f"SELECT COUNT(*) AS n FROM {entity.table}")
        counts[entity.name] = int(row.get("n") or 0)
    return {"counts": counts, "total": sum(counts.values())}


def audit_summary(store: store.Store) -> Book:
    """Audit trail volume by action and actor, for support calls."""
    by_action = store.query(
        "SELECT action, COUNT(*) AS entries FROM audit_log GROUP BY action ORDER BY action"
    )
    by_actor = store.query(
        "SELECT actor, COUNT(*) AS entries FROM audit_log GROUP BY actor ORDER BY actor"
    )
    latest = store.aggregate("SELECT COALESCE(MAX(seq), 0) AS seq FROM audit_log")
    return {
        "by_action": by_action,
        "by_actor": by_actor,
        "latest_seq": int(latest.get("seq") or 0),
        "entries": sum(int(row["entries"]) for row in by_action),
    }


def storage_summary(store: store.Store) -> Book:
    """Database page geometry, reported from SQLite pragmas."""
    page_size = store.query_one("PRAGMA page_size")
    page_count = store.query_one("PRAGMA page_count")
    freelist = store.query_one("PRAGMA freelist_count")
    size = int(page_size["page_size"]) if page_size else 0
    count = int(page_count["page_count"]) if page_count else 0
    return {
        "page_size_bytes": size,
        "page_count": count,
        "database_bytes": size * count,
        "freelist_pages": int(freelist["freelist_count"]) if freelist else 0,
    }


def diagnose(store: store.Store, catalog: Catalog, as_of: str) -> Book:
    """One diagnostic bundle for runbooks and support calls."""
    return {
        "integrity": integrity(store),
        "schema": schema_status(store),
        "backlog": backlog(store, as_of),
        "records": record_counts(store, catalog),
        "audit": audit_summary(store),
        "storage": storage_summary(store),
    }
