"""Reporting books: set-based aggregates over operational records.

Each book is one or two aggregate queries, never per-record loops.
Unknown figures stay unknown: a ratio with no denominator is None,
not zero.
"""

from __future__ import annotations

from typing import Any

from solarline.engine import Catalog
from solarline.errors import InputError
from solarline.reliability_math import age_days, ageing_bucket
from solarline.reports_ops import (
    alert_book,
    billing_book,
    catalog_book,
    contract_expiry_book,
    crew_book,
    customer_book,
    document_book,
    fault_age_book,
    incident_book,
    maintenance_due_book,
    metering_book,
    permit_book,
    project_book,
    quote_book,
    staff_book,
    supplier_book,
    task_book,
    training_book,
)
from solarline.store import Row, Store
from solarline.validation import escape_like, parse_date
from solarline.yield_math import performance_ratio_bp

Book = dict[str, Any]


def pipeline(store: Store, catalog: Catalog) -> Book:
    """Record counts by entity and state across the whole catalog."""
    result: Book = {}
    for entity in catalog.entities():
        rows = store.query(f"SELECT state, COUNT(*) AS n FROM {entity.table} GROUP BY state")
        result[entity.name] = {str(r["state"]): int(r["n"]) for r in rows}
    return result


def quote_conversion(store: Store) -> Book:
    rows = store.query("SELECT state, COUNT(*) AS n FROM quote GROUP BY state")
    counts = {str(r["state"]): int(r["n"]) for r in rows}
    decided = counts.get("accepted", 0) + counts.get("declined", 0)
    rate = counts.get("accepted", 0) * 10000 // decided if decided else None
    return {"by_state": counts, "conversion_bp": rate}


def capacity_book(store: Store) -> Book:
    row = store.aggregate(
        "SELECT COALESCE(SUM(capacity_w), 0) AS quoted_w FROM quote WHERE state = 'accepted'"
    )
    projects = store.aggregate(
        "SELECT COALESCE(SUM(capacity_w), 0) AS project_w, "
        "COALESCE(SUM(budget_cents), 0) AS budget_cents FROM project "
        "WHERE state != 'cancelled'"
    )
    regions = store.query(
        "SELECT grid_region, COUNT(*) AS sites FROM site "
        "WHERE state != 'cancelled' GROUP BY grid_region ORDER BY grid_region"
    )
    return {
        "accepted_quote_w": int(row.get("quoted_w") or 0),
        "project_w": int(projects.get("project_w") or 0),
        "project_budget_cents": int(projects.get("budget_cents") or 0),
        "sites_by_region": regions,
    }


def performance_book(store: Store) -> Book:
    """Generation per site against its issued yield estimate."""
    rows = store.query(
        """
        SELECT s.id AS site_id,
               COALESCE(SUM(m.energy_wh), 0) AS generation_wh,
               (SELECT annual_yield_wh FROM yield_estimate y
                WHERE y.site_id = s.id AND y.state IN ('issued', 'accepted')
                ORDER BY y.created_at DESC LIMIT 1) AS expected_wh
        FROM site s
        LEFT JOIN meter_reading m
          ON m.site_id = s.id AND m.channel = 'generation'
         AND m.state IN ('recorded', 'verified')
        GROUP BY s.id
        ORDER BY s.id
        """
    )
    for row in rows:
        expected = row["expected_wh"]
        row["performance_ratio_bp"] = (
            performance_ratio_bp(int(row["generation_wh"]), int(expected)) if expected else None
        )
    return {"sites": rows}


def fault_book(store: Store, as_of: str) -> Book:
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT severity, COUNT(*) AS open_tickets,
               COALESCE(SUM(lost_yield_wh), 0) AS lost_yield_wh,
               SUM(CASE WHEN due_on < ? THEN 1 ELSE 0 END) AS overdue
        FROM fault_ticket
        WHERE state IN ('open', 'triaged', 'in_progress')
        GROUP BY severity ORDER BY severity
        """,
        (day,),
    )
    return {"as_of": day, "by_severity": rows}


def warranty_book(store: Store, as_of: str) -> Book:
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT component, COUNT(*) AS warranties,
               COALESCE(SUM(cover_limit_cents), 0) AS cover_cents,
               SUM(CASE WHEN expires_on < ? THEN 1 ELSE 0 END) AS expired_by_date
        FROM warranty WHERE state IN ('active', 'claim_open')
        GROUP BY component ORDER BY component
        """,
        (day,),
    )
    return {"as_of": day, "by_component": rows}


def stock_book(store: Store) -> Book:
    rows = store.query(
        """
        SELECT p.id AS part_id, p.sku, p.reorder_level,
               COALESCE(SUM(m.quantity_delta), 0) AS balance
        FROM spare_part p
        LEFT JOIN stock_movement m
          ON m.part_id = p.id AND m.state IN ('recorded', 'verified')
        WHERE p.state = 'stocked'
        GROUP BY p.id ORDER BY p.sku
        """
    )
    for row in rows:
        row["below_reorder"] = int(row["balance"]) <= int(row["reorder_level"])
    return {"parts": rows}


def invoice_book(store: Store, as_of: str) -> Book:
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT state, COUNT(*) AS invoices,
               COALESCE(SUM(total_cents), 0) AS total_cents,
               SUM(CASE WHEN due_on < ? AND state IN ('issued', 'part_paid')
                        THEN total_cents ELSE 0 END) AS overdue_cents
        FROM invoice WHERE state != 'void'
        GROUP BY state ORDER BY state
        """,
        (day,),
    )
    paid = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS received_cents "
        "FROM payment WHERE state = 'cleared'"
    )
    return {
        "as_of": day,
        "by_state": rows,
        "received_cents": int(paid.get("received_cents") or 0),
    }


def diary(store: Store, as_of: str) -> Book:
    """Everything due on or before the date, across operational areas."""
    day = parse_date("as_of", as_of)
    sources = [
        (
            "task",
            "SELECT id, title AS label, due_on FROM task "
            "WHERE state IN ('open', 'doing') AND due_on <= ?",
        ),
        (
            "fault_ticket",
            "SELECT id, summary AS label, due_on FROM fault_ticket "
            "WHERE state IN ('open', 'triaged', 'in_progress') "
            "AND due_on <= ?",
        ),
        (
            "maintenance_plan",
            "SELECT id, kind AS label, next_due_on AS due_on "
            "FROM maintenance_plan WHERE state = 'active' "
            "AND next_due_on <= ?",
        ),
        (
            "invoice",
            "SELECT id, number AS label, due_on FROM invoice "
            "WHERE state IN ('issued', 'part_paid', 'overdue') "
            "AND due_on <= ?",
        ),
        (
            "quote",
            "SELECT id, customer_id AS label, valid_until AS due_on "
            "FROM quote WHERE state = 'sent' AND valid_until <= ?",
        ),
        (
            "permit",
            "SELECT id, kind AS label, expires_on AS due_on FROM permit "
            "WHERE state = 'approved' AND expires_on IS NOT NULL "
            "AND expires_on <= ?",
        ),
        (
            "service_contract",
            "SELECT id, tier AS label, ends_on AS due_on FROM service_contract "
            "WHERE state = 'active' AND ends_on <= ?",
        ),
        (
            "training_record",
            "SELECT id, course AS label, expires_on AS due_on FROM training_record "
            "WHERE state = 'verified' AND expires_on <= ?",
        ),
        (
            "ppe_item",
            "SELECT id, kind AS label, inspection_due_on AS due_on FROM ppe_item "
            "WHERE state = 'issued' AND inspection_due_on <= ?",
        ),
        (
            "purchase_order",
            "SELECT id, number AS label, expected_on AS due_on FROM purchase_order "
            "WHERE state IN ('sent', 'acknowledged', 'part_received') "
            "AND expected_on <= ?",
        ),
        (
            "contract_renewal",
            "SELECT id, contract_id AS label, offered_on AS due_on "
            "FROM contract_renewal WHERE state = 'offered' AND offered_on <= ?",
        ),
    ]
    items: list[Row] = []
    for entity, sql in sources:
        for row in store.query(sql, (day,)):
            items.append({"entity": entity, **row})
    items.sort(key=lambda r: (str(r["due_on"]), str(r["entity"]), str(r["id"])))
    return {"as_of": day, "items": items}


def search(store: Store, catalog: Catalog, text: str, limit: int = 20) -> Book:
    """Literal substring search over summary fields, one query per entity."""
    if not text.strip():
        raise InputError("bad_value", "search text must not be blank")
    pattern = f"%{escape_like(text.strip())}%"
    hits: list[Row] = []
    for entity in catalog.entities():
        fields = entity.summary_fields or ("id",)
        clauses = " OR ".join(f"{name} LIKE ? ESCAPE '\\'" for name in fields)
        rows = store.query(
            f"SELECT id, state FROM {entity.table} WHERE {clauses} ORDER BY id LIMIT ?",
            (*[pattern for _ in fields], limit),
        )
        for row in rows:
            hits.append({"entity": entity.name, **row})
    return {"query": text, "hits": hits}


REPORTS = (
    "pipeline",
    "quote-conversion",
    "capacity",
    "performance",
    "faults",
    "warranties",
    "stock",
    "invoices",
    "diary",
    "ageing",
    "export",
    "maintenance",
    "assets",
    "contracts",
    "procurement",
    "safety",
    "crews",
    "projects",
    "billing",
    "metering",
    "quotes",
    "maintenance-due",
    "fault-age",
    "suppliers",
    "contract-expiry",
    "training",
    "incidents",
    "alerts",
    "documents",
    "tasks",
    "permits",
    "customers",
    "staff",
    "catalog",
)


def run_report(store: Store, catalog: Catalog, name: str, as_of: str) -> Book:
    if name == "pipeline":
        return pipeline(store, catalog)
    if name == "quote-conversion":
        return quote_conversion(store)
    if name == "capacity":
        return capacity_book(store)
    if name == "performance":
        return performance_book(store)
    if name == "faults":
        return fault_book(store, as_of)
    if name == "warranties":
        return warranty_book(store, as_of)
    if name == "stock":
        return stock_book(store)
    if name == "invoices":
        return invoice_book(store, as_of)
    if name == "diary":
        return diary(store, as_of)
    if name == "ageing":
        return ageing_book(store, as_of)
    if name == "export":
        return export_book(store)
    if name == "maintenance":
        return maintenance_book(store, as_of)
    if name == "assets":
        return asset_book(store)
    if name == "contracts":
        return contract_book(store, as_of)
    if name == "procurement":
        return procurement_book(store, as_of)
    if name == "safety":
        return safety_book(store, as_of)
    if name == "crews":
        return crew_book(store, as_of)
    if name == "projects":
        return project_book(store, as_of)
    if name == "billing":
        return billing_book(store, as_of)
    if name == "metering":
        return metering_book(store, as_of)
    if name == "quotes":
        return quote_book(store, as_of)
    if name == "maintenance-due":
        return maintenance_due_book(store, as_of)
    if name == "fault-age":
        return fault_age_book(store, as_of)
    if name == "suppliers":
        return supplier_book(store, as_of)
    if name == "contract-expiry":
        return contract_expiry_book(store, as_of)
    if name == "training":
        return training_book(store, as_of)
    if name == "incidents":
        return incident_book(store, as_of)
    if name == "alerts":
        return alert_book(store, as_of)
    if name == "documents":
        return document_book(store, as_of)
    if name == "tasks":
        return task_book(store, as_of)
    if name == "permits":
        return permit_book(store, as_of)
    if name == "customers":
        return customer_book(store, as_of)
    if name == "staff":
        return staff_book(store, as_of)
    if name == "catalog":
        return catalog_book(store, as_of)
    raise InputError("unknown_report", f"unknown report: {name}")


def ageing_book(store: Store, as_of: str) -> Book:
    """Open invoice totals by ageing bucket at the as-of date."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT due_on, total_cents FROM invoice WHERE state IN ('issued', 'part_paid', 'overdue')"
    )
    buckets: dict[str, dict[str, int]] = {}
    for row in rows:
        bucket = ageing_bucket(age_days(str(row["due_on"]), day))
        entry = buckets.setdefault(bucket, {"invoices": 0, "total_cents": 0})
        entry["invoices"] += 1
        entry["total_cents"] += int(row["total_cents"])
    return {"as_of": day, "buckets": buckets}


def export_book(store: Store, export_price_cents_per_kwh: int = 8) -> Book:
    """Exported energy and its value at a stated feed-in price."""
    if export_price_cents_per_kwh < 0:
        raise InputError("bad_value", "export price must not be negative")
    rows = store.query(
        """
        SELECT site_id, COALESCE(SUM(energy_wh), 0) AS export_wh
        FROM meter_reading
        WHERE channel = 'export' AND state IN ('recorded', 'verified')
        GROUP BY site_id ORDER BY site_id
        """
    )
    for row in rows:
        row["revenue_cents"] = int(row["export_wh"]) * export_price_cents_per_kwh // 1000
    total_wh = sum(int(row["export_wh"]) for row in rows)
    return {
        "export_price_cents_per_kwh": export_price_cents_per_kwh,
        "sites": rows,
        "total_export_wh": total_wh,
        "total_revenue_cents": total_wh * export_price_cents_per_kwh // 1000,
    }


def maintenance_book(store: Store, as_of: str) -> Book:
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT kind, COUNT(*) AS plans,
               SUM(CASE WHEN next_due_on <= ? THEN 1 ELSE 0 END) AS due,
               COALESCE(SUM(visit_price_cents), 0) AS visit_value_cents
        FROM maintenance_plan WHERE state = 'active'
        GROUP BY kind ORDER BY kind
        """,
        (day,),
    )
    visits = store.query("SELECT state, COUNT(*) AS visits FROM maintenance_visit GROUP BY state")
    return {"as_of": day, "plans_by_kind": rows, "visits_by_state": visits}


def asset_book(store: Store) -> Book:
    rows = store.query(
        """
        SELECT kind, state, COUNT(*) AS assets,
               COALESCE(SUM(capacity_w), 0) AS capacity_w
        FROM installed_asset GROUP BY kind, state ORDER BY kind, state
        """
    )
    alerts = store.query(
        "SELECT kind, COUNT(*) AS alerts, "
        "COALESCE(SUM(lost_yield_wh), 0) AS lost_yield_wh "
        "FROM monitoring_alert WHERE state != 'cleared' GROUP BY kind"
    )
    return {"assets": rows, "open_alerts": alerts}


def contract_book(store: Store, as_of: str) -> Book:
    """Service contract exposure: fees, tiers, credits and renewals due."""
    day = parse_date("as_of", as_of)
    tiers = store.query(
        """
        SELECT tier, COUNT(*) AS contracts,
               COALESCE(SUM(annual_fee_cents), 0) AS annual_fee_cents,
               COALESCE(SUM(included_visits), 0) AS included_visits
        FROM service_contract WHERE state = 'active'
        GROUP BY tier ORDER BY tier
        """
    )
    credits = store.aggregate(
        "SELECT COUNT(*) AS n, COALESCE(SUM(credit_cents), 0) AS cents "
        "FROM sla_credit WHERE state IN ('raised', 'approved')"
    )
    expiring = store.query(
        "SELECT id, site_id, tier, ends_on FROM service_contract "
        "WHERE state = 'active' AND ends_on <= ? ORDER BY ends_on",
        (day,),
    )
    guarantees = store.query(
        "SELECT state, COUNT(*) AS guarantees, "
        "COALESCE(SUM(cap_cents), 0) AS cap_cents "
        "FROM performance_guarantee WHERE state != 'cancelled' GROUP BY state"
    )
    return {
        "as_of": day,
        "active_by_tier": tiers,
        "open_sla_credits": int(credits.get("n") or 0),
        "open_sla_credit_cents": int(credits.get("cents") or 0),
        "expiring_contracts": expiring,
        "guarantees_by_state": guarantees,
    }


def procurement_book(store: Store, as_of: str) -> Book:
    """Open purchase orders, supplier exposure and receipt quality."""
    day = parse_date("as_of", as_of)
    suppliers = store.query(
        """
        SELECT category, COUNT(*) AS suppliers,
               COALESCE(SUM(credit_limit_cents), 0) AS credit_limit_cents
        FROM supplier WHERE state IN ('approved', 'preferred')
        GROUP BY category ORDER BY category
        """
    )
    orders = store.query(
        """
        SELECT state, COUNT(*) AS orders,
               COALESCE(SUM(total_cents), 0) AS total_cents,
               SUM(CASE WHEN expected_on < ? THEN 1 ELSE 0 END) AS overdue
        FROM purchase_order
        WHERE state IN ('sent', 'acknowledged', 'part_received')
        GROUP BY state ORDER BY state
        """,
        (day,),
    )
    receipts = store.aggregate(
        "SELECT COALESCE(SUM(units_received), 0) AS received, "
        "COALESCE(SUM(units_rejected), 0) AS rejected "
        "FROM goods_receipt WHERE state = 'verified'"
    )
    received = int(receipts.get("received") or 0)
    rejected = int(receipts.get("rejected") or 0)
    quality = received * 10000 // (received + rejected) if received + rejected else None
    return {
        "as_of": day,
        "approved_suppliers_by_category": suppliers,
        "open_orders_by_state": orders,
        "verified_units_received": received,
        "verified_units_rejected": rejected,
        "receipt_quality_bp": quality,
    }


def safety_book(store: Store, as_of: str) -> Book:
    """Open incidents, expiring training and overdue PPE inspections."""
    day = parse_date("as_of", as_of)
    incidents = store.query(
        """
        SELECT kind, severity, COUNT(*) AS incidents,
               COALESCE(SUM(lost_days), 0) AS lost_days
        FROM incident_report
        WHERE state IN ('reported', 'investigating', 'actions_open')
        GROUP BY kind, severity ORDER BY kind, severity
        """
    )
    training = store.aggregate(
        "SELECT COUNT(*) AS expiring FROM training_record "
        "WHERE state = 'verified' AND expires_on <= ?",
        (day,),
    )
    ppe = store.aggregate(
        "SELECT COUNT(*) AS overdue FROM ppe_item "
        "WHERE state = 'issued' AND inspection_due_on <= ?",
        (day,),
    )
    talks = store.aggregate(
        "SELECT COUNT(*) AS held, COALESCE(SUM(attendees), 0) AS attendees "
        "FROM toolbox_talk WHERE state = 'held'"
    )
    return {
        "as_of": day,
        "open_incidents": incidents,
        "training_expiring_by": int(training.get("expiring") or 0),
        "ppe_inspections_overdue": int(ppe.get("overdue") or 0),
        "toolbox_talks_held": int(talks.get("held") or 0),
        "toolbox_attendees": int(talks.get("attendees") or 0),
    }
