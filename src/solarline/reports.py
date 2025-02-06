"""Reporting books: set-based aggregates over operational records.

Each book is one or two aggregate queries, never per-record loops.
Unknown figures stay unknown: a ratio with no denominator is None,
not zero.
"""

from __future__ import annotations

from typing import Any

from solarline import engine, errors, store, validation
from solarline.config import DEFAULT_CONFIG, DomainConfig
from solarline.reports_assets import component_book, retirement_book, transfer_book, valuation_book
from solarline.reports_charging import charging_book, roaming_book
from solarline.reports_community import allocation_book, community_book
from solarline.reports_crm import activity_book, campaign_book, lead_funnel_book, pipeline_book
from solarline.reports_cyber import firmware_book, security_book
from solarline.reports_dataops import dataops_book
from solarline.reports_dispatch import dispatch_book
from solarline.reports_domain import contract_book, procurement_book, safety_book
from solarline.reports_environment import environment_book
from solarline.reports_eol import eol_book
from solarline.reports_fieldops import fieldops_book
from solarline.reports_insurance import claims_book, insurance_book
from solarline.reports_land import bond_book, easement_book, land_book
from solarline.reports_ops import (
    ageing_book,
    alert_book,
    asset_book,
    billing_book,
    catalog_book,
    contract_expiry_book,
    crew_book,
    customer_book,
    document_book,
    export_book,
    fault_age_book,
    grid_book,
    incident_book,
    maintenance_book,
    maintenance_due_book,
    metering_book,
    permit_book,
    project_book,
    quote_book,
    rma_book,
    staff_book,
    supplier_book,
    survey_book,
    task_book,
    training_book,
)
from solarline.reports_portal import portal_book
from solarline.reports_quality import calibration_book, quality_book
from solarline.reports_returns import claim_decision_book, rma_logistics_book
from solarline.reports_tariff import commitment_book, optimisation_book, tariff_book
from solarline.reports_workforce import fleet_book, workforce_book
from solarline.yield_math import performance_ratio_bp

Book = dict[str, Any]


def pipeline(store: store.Store, catalog: engine.Catalog) -> Book:
    """Record counts by entity and state across the whole catalog."""
    result: Book = {}
    for entity in catalog.entities():
        rows = store.query(f"SELECT state, COUNT(*) AS n FROM {entity.table} GROUP BY state")
        result[entity.name] = {str(r["state"]): int(r["n"]) for r in rows}
    return result


def quote_conversion(store: store.Store) -> Book:
    rows = store.query("SELECT state, COUNT(*) AS n FROM quote GROUP BY state")
    counts = {str(r["state"]): int(r["n"]) for r in rows}
    decided = counts.get("accepted", 0) + counts.get("declined", 0)
    rate = counts.get("accepted", 0) * 10000 // decided if decided else None
    return {"by_state": counts, "conversion_bp": rate}


def capacity_book(store: store.Store) -> Book:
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


def performance_book(store: store.Store) -> Book:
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


def fault_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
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


def warranty_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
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


def stock_book(store: store.Store) -> Book:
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


def invoice_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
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


def diary(store: store.Store, as_of: str) -> Book:
    """Everything due on or before the date, across operational areas."""
    day = validation.parse_date("as_of", as_of)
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
        (
            "sales_activity",
            "SELECT id, kind AS label, due_on FROM sales_activity "
            "WHERE state = 'planned' AND due_on <= ?",
        ),
        (
            "campaign",
            "SELECT id, name AS label, ends_on AS due_on FROM campaign "
            "WHERE state = 'running' AND ends_on <= ?",
        ),
        (
            "tariff_plan",
            "SELECT id, plan_code AS label, valid_until AS due_on "
            "FROM tariff_plan WHERE state = 'active' AND valid_until <= ?",
        ),
        (
            "member_bill",
            "SELECT id, member_id AS label, due_on FROM member_bill "
            "WHERE state IN ('issued', 'overdue') AND due_on <= ?",
        ),
        (
            "charging_tariff",
            "SELECT id, name AS label, valid_until AS due_on "
            "FROM charging_tariff WHERE state = 'active' AND valid_until <= ?",
        ),
        (
            "allocation_period",
            "SELECT id, community_id AS label, period_end AS due_on "
            "FROM allocation_period WHERE state = 'draft' AND period_end <= ?",
        ),
        (
            "lead",
            "SELECT id, contact_name AS label, next_action_on AS due_on "
            "FROM lead WHERE state IN ('new', 'nurture', 'qualified') "
            "AND next_action_on <= ?",
        ),
        (
            "land_lease",
            "SELECT id, parcel_ref AS label, ends_on AS due_on FROM land_lease "
            "WHERE state IN ('active', 'break_served') AND ends_on <= ?",
        ),
        (
            "rent_review",
            "SELECT id, lease_id AS label, review_on AS due_on FROM rent_review "
            "WHERE state IN ('scheduled', 'proposed', 'agreed') AND review_on <= ?",
        ),
        (
            "reinstatement_bond",
            "SELECT id, provider AS label, expires_on AS due_on FROM reinstatement_bond "
            "WHERE state = 'active' AND expires_on <= ?",
        ),
        (
            "easement",
            "SELECT id, beneficiary AS label, expires_on AS due_on FROM easement "
            "WHERE state IN ('granted', 'registered') "
            "AND expires_on IS NOT NULL AND expires_on <= ?",
        ),
        (
            "insurance_policy",
            "SELECT id, policy_number AS label, ends_on AS due_on FROM insurance_policy "
            "WHERE state = 'active' AND ends_on <= ?",
        ),
        (
            "claim_notice",
            "SELECT id, policy_id AS label, notified_on AS due_on FROM claim_notice "
            "WHERE state = 'notified' AND notified_on <= ?",
        ),
        (
            "patch_campaign",
            "SELECT id, site_id AS label, scheduled_on AS due_on FROM patch_campaign "
            "WHERE state = 'planned' AND scheduled_on <= ?",
        ),
        (
            "access_review",
            "SELECT id, system AS label, due_on FROM access_review "
            "WHERE state IN ('scheduled', 'in_progress', 'overdue') AND due_on <= ?",
        ),
        (
            "vendor_risk_assessment",
            "SELECT id, supplier_id AS label, next_due_on AS due_on FROM vendor_risk_assessment "
            "WHERE state = 'approved' AND next_due_on <= ?",
        ),
        (
            "subcontractor",
            "SELECT id, name AS label, insurance_expires_on AS due_on FROM subcontractor "
            "WHERE state = 'approved' AND insurance_expires_on <= ?",
        ),
        (
            "vehicle",
            "SELECT id, registration AS label, mot_due_on AS due_on FROM vehicle "
            "WHERE state = 'active' AND mot_due_on <= ?",
        ),
        (
            "timesheet",
            "SELECT id, staff_id AS label, week_starting AS due_on FROM timesheet "
            "WHERE state = 'submitted' AND week_starting <= ?",
        ),
        (
            "calibration_certificate",
            "SELECT id, serial AS label, due_on FROM calibration_certificate "
            "WHERE state = 'issued' AND due_on <= ?",
        ),
        (
            "tool_asset",
            "SELECT id, serial AS label, calibration_due_on AS due_on FROM tool_asset "
            "WHERE state IN ('available', 'checked_out') AND calibration_due_on <= ?",
        ),
        (
            "lab_test",
            "SELECT id, sample_ref AS label, tested_on AS due_on FROM lab_test "
            "WHERE state IN ('requested', 'received') AND tested_on <= ?",
        ),
        (
            "biodiversity_action",
            "SELECT id, action_kind AS label, due_on FROM biodiversity_action "
            "WHERE state IN ('planned', 'in_progress', 'overdue') AND due_on <= ?",
        ),
        (
            "decommissioning_plan",
            "SELECT id, site_id AS label, restoration_due_on AS due_on FROM decommissioning_plan "
            "WHERE state IN ('approved', 'in_progress') AND restoration_due_on <= ?",
        ),
    ]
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
        fields = entity.summary_fields or ("id",)
        clauses = " OR ".join(f"{name} LIKE ? ESCAPE '\\'" for name in fields)
        rows = store.query(
            f"SELECT id, state FROM {entity.table} WHERE {clauses} ORDER BY id LIMIT ?",
            (*[pattern for _ in fields], limit),
        )
        for row in rows:
            hits.append({"entity": entity.name, **row})
    return {"query": text, "hits": hits}


_BOOKS: dict[str, Any] = {
    "pipeline": lambda store, catalog, as_of, config: pipeline(store, catalog),
    "quote-conversion": lambda store, catalog, as_of, config: quote_conversion(store),
    "capacity": lambda store, catalog, as_of, config: capacity_book(store),
    "performance": lambda store, catalog, as_of, config: performance_book(store),
    "faults": lambda store, catalog, as_of, config: fault_book(store, as_of),
    "warranties": lambda store, catalog, as_of, config: warranty_book(store, as_of),
    "stock": lambda store, catalog, as_of, config: stock_book(store),
    "invoices": lambda store, catalog, as_of, config: invoice_book(store, as_of),
    "diary": lambda store, catalog, as_of, config: diary(store, as_of),
    "ageing": lambda store, catalog, as_of, config: ageing_book(store, as_of),
    "export": lambda store, catalog, as_of, config: export_book(
        store, config.export_price_cents_per_kwh
    ),
    "maintenance": lambda store, catalog, as_of, config: maintenance_book(store, as_of),
    "assets": lambda store, catalog, as_of, config: asset_book(store),
    "contracts": lambda store, catalog, as_of, config: contract_book(store, as_of),
    "procurement": lambda store, catalog, as_of, config: procurement_book(store, as_of),
    "safety": lambda store, catalog, as_of, config: safety_book(store, as_of),
    "crews": lambda store, catalog, as_of, config: crew_book(store, as_of),
    "projects": lambda store, catalog, as_of, config: project_book(store, as_of),
    "billing": lambda store, catalog, as_of, config: billing_book(store, as_of),
    "metering": lambda store, catalog, as_of, config: metering_book(store, as_of),
    "quotes": lambda store, catalog, as_of, config: quote_book(store, as_of),
    "maintenance-due": lambda store, catalog, as_of, config: maintenance_due_book(store, as_of),
    "fault-age": lambda store, catalog, as_of, config: fault_age_book(store, as_of),
    "suppliers": lambda store, catalog, as_of, config: supplier_book(store, as_of),
    "contract-expiry": lambda store, catalog, as_of, config: contract_expiry_book(store, as_of),
    "training": lambda store, catalog, as_of, config: training_book(store, as_of),
    "incidents": lambda store, catalog, as_of, config: incident_book(store, as_of),
    "alerts": lambda store, catalog, as_of, config: alert_book(store, as_of),
    "documents": lambda store, catalog, as_of, config: document_book(store, as_of),
    "tasks": lambda store, catalog, as_of, config: task_book(store, as_of),
    "permits": lambda store, catalog, as_of, config: permit_book(store, as_of),
    "customers": lambda store, catalog, as_of, config: customer_book(store, as_of),
    "staff": lambda store, catalog, as_of, config: staff_book(store, as_of),
    "catalog": lambda store, catalog, as_of, config: catalog_book(store, as_of),
    "surveys": lambda store, catalog, as_of, config: survey_book(store, as_of),
    "grid": lambda store, catalog, as_of, config: grid_book(store, as_of),
    "returns": lambda store, catalog, as_of, config: rma_book(store, as_of),
    "rma-logistics": lambda store, catalog, as_of, config: rma_logistics_book(store, as_of),
    "claim-decisions": lambda store, catalog, as_of, config: claim_decision_book(store, as_of),
    "dispatch": lambda store, catalog, as_of, config: dispatch_book(store, as_of),
    "portal": lambda store, catalog, as_of, config: portal_book(store, as_of),
    "fieldops": lambda store, catalog, as_of, config: fieldops_book(store, as_of),
    "dataops": lambda store, catalog, as_of, config: dataops_book(store, as_of),
    "crm-pipeline": lambda store, catalog, as_of, config: pipeline_book(store, as_of),
    "lead-funnel": lambda store, catalog, as_of, config: lead_funnel_book(store, as_of),
    "campaigns": lambda store, catalog, as_of, config: campaign_book(store, as_of),
    "sales-activities": lambda store, catalog, as_of, config: activity_book(store, as_of),
    "components": lambda store, catalog, as_of, config: component_book(store, as_of),
    "asset-transfers": lambda store, catalog, as_of, config: transfer_book(store, as_of),
    "retirements": lambda store, catalog, as_of, config: retirement_book(store, as_of),
    "valuations": lambda store, catalog, as_of, config: valuation_book(store, as_of),
    "tariffs": lambda store, catalog, as_of, config: tariff_book(store, as_of),
    "optimisation": lambda store, catalog, as_of, config: optimisation_book(store, as_of),
    "commitments": lambda store, catalog, as_of, config: commitment_book(store, as_of),
    "communities": lambda store, catalog, as_of, config: community_book(store, as_of),
    "allocations": lambda store, catalog, as_of, config: allocation_book(store, as_of),
    "charging": lambda store, catalog, as_of, config: charging_book(store, as_of),
    "roaming": lambda store, catalog, as_of, config: roaming_book(store, as_of),
    "land": lambda store, catalog, as_of, config: land_book(store, as_of),
    "easements": lambda store, catalog, as_of, config: easement_book(store, as_of),
    "bonds": lambda store, catalog, as_of, config: bond_book(store, as_of),
    "insurance": lambda store, catalog, as_of, config: insurance_book(store, as_of),
    "claims": lambda store, catalog, as_of, config: claims_book(store, as_of),
    "firmware": lambda store, catalog, as_of, config: firmware_book(store, as_of),
    "security": lambda store, catalog, as_of, config: security_book(store, as_of),
    "workforce": lambda store, catalog, as_of, config: workforce_book(store, as_of),
    "fleet": lambda store, catalog, as_of, config: fleet_book(store, as_of),
    "calibration": lambda store, catalog, as_of, config: calibration_book(store, as_of),
    "quality": lambda store, catalog, as_of, config: quality_book(store, as_of),
    "environment": lambda store, catalog, as_of, config: environment_book(store, as_of),
    "eol": lambda store, catalog, as_of, config: eol_book(store, as_of),
}

REPORTS = tuple(_BOOKS)


def run_report(
    store: store.Store,
    catalog: engine.Catalog,
    name: str,
    as_of: str,
    config: DomainConfig = DEFAULT_CONFIG,
) -> Book:
    book = _BOOKS.get(name)
    if book is None:
        raise errors.InputError("unknown_report", f"unknown report: {name}")
    return book(store, catalog, as_of, config)  # type: ignore[no-any-return]
