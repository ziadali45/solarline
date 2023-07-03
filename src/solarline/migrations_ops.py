"""Literal migration DDL, second era: commissioning through ops."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_OPS: list[Migration] = [
    (
        8,
        (
            entity_table(
                "commissioning_test",
                "project_id TEXT NOT NULL,\n        "
                "tester_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "measured_value INTEGER NOT NULL,\n        "
                "unit TEXT NOT NULL,\n        "
                "pass_threshold INTEGER NOT NULL,\n        "
                "tested_on TEXT NOT NULL,",
            ),
            entity_table(
                "inspection",
                "site_id TEXT NOT NULL,\n        "
                "inspector_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "soiling_loss_bp INTEGER NOT NULL,\n        "
                "hotspots_found INTEGER NOT NULL,\n        "
                "findings TEXT,",
            ),
        ),
    ),
    (
        9,
        (
            entity_table(
                "telemetry_import",
                "site_id TEXT NOT NULL,\n        "
                "source TEXT NOT NULL,\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "rows_received INTEGER NOT NULL,\n        "
                "rows_accepted INTEGER NOT NULL,\n        "
                "checksum TEXT,",
            ),
            entity_table(
                "meter_reading",
                "site_id TEXT NOT NULL,\n        "
                "channel TEXT NOT NULL,\n        "
                "reading_on TEXT NOT NULL,\n        "
                "energy_wh INTEGER NOT NULL,\n        "
                "quality TEXT NOT NULL,",
            ),
        ),
    ),
    (
        10,
        (
            entity_table(
                "fault_ticket",
                "site_id TEXT NOT NULL,\n        "
                "category TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,\n        "
                "summary TEXT NOT NULL,\n        "
                "reported_on TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "assignee_id TEXT,\n        "
                "lost_yield_wh INTEGER NOT NULL,",
            ),
            entity_table(
                "maintenance_plan",
                "site_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "interval_days INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        "
                "visit_price_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "maintenance_visit",
                "plan_id TEXT NOT NULL,\n        "
                "crew_id TEXT,\n        "
                "scheduled_on TEXT NOT NULL,\n        "
                "completed_on TEXT,\n        "
                "outcome TEXT,",
            ),
        ),
    ),
    (
        11,
        (
            entity_table(
                "warranty",
                "site_id TEXT NOT NULL,\n        "
                "component TEXT NOT NULL,\n        "
                "manufacturer TEXT NOT NULL,\n        "
                "serial_number TEXT,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "cover_limit_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "rma",
                "warranty_id TEXT NOT NULL,\n        "
                "fault_summary TEXT NOT NULL,\n        "
                "raised_on TEXT NOT NULL,\n        "
                "manufacturer_reference TEXT,\n        "
                "claim_value_cents INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        12,
        (
            entity_table(
                "spare_part",
                "sku TEXT NOT NULL,\n        "
                "description TEXT NOT NULL,\n        "
                "category TEXT NOT NULL,\n        "
                "reorder_level INTEGER NOT NULL,\n        "
                "unit_cost_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "stock_movement",
                "part_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "quantity_delta INTEGER NOT NULL,\n        "
                "moved_on TEXT NOT NULL,\n        "
                "site_id TEXT,\n        "
                "reference TEXT,",
            ),
        ),
    ),
    (
        13,
        (
            entity_table(
                "milestone",
                "project_id TEXT NOT NULL,\n        "
                "label TEXT NOT NULL,\n        "
                "share_bp INTEGER NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "trigger TEXT NOT NULL,",
            ),
            entity_table(
                "invoice",
                "customer_id TEXT NOT NULL,\n        "
                "milestone_id TEXT,\n        "
                "number TEXT NOT NULL,\n        "
                "subtotal_cents INTEGER NOT NULL,\n        "
                "tax_bp INTEGER NOT NULL,\n        "
                "total_cents INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,",
            ),
            entity_table(
                "payment",
                "invoice_id TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "received_on TEXT NOT NULL,\n        "
                "method TEXT NOT NULL,\n        "
                "reference TEXT,",
            ),
        ),
    ),
    (
        14,
        (
            entity_table(
                "document",
                "site_id TEXT,\n        "
                "kind TEXT NOT NULL,\n        "
                "title TEXT NOT NULL,\n        "
                "storage_ref TEXT NOT NULL,\n        "
                "checksum TEXT,",
            ),
            entity_table(
                "task",
                "title TEXT NOT NULL,\n        "
                "site_id TEXT,\n        "
                "assignee_id TEXT,\n        "
                "due_on TEXT NOT NULL,\n        "
                "priority TEXT NOT NULL,",
            ),
            entity_table(
                "safety_permit",
                "project_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "issued_by_id TEXT NOT NULL,\n        "
                "valid_from TEXT NOT NULL,\n        "
                "valid_until TEXT NOT NULL,\n        "
                "risk_assessment_done INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        15,
        (
            entity_table(
                "installed_asset",
                "site_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "serial_number TEXT,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "installed_on TEXT NOT NULL,",
            ),
            entity_table(
                "string_layout",
                "site_id TEXT NOT NULL,\n        "
                "panel_model_id TEXT NOT NULL,\n        "
                "inverter_model_id TEXT NOT NULL,\n        "
                "panels_in_series INTEGER NOT NULL,\n        "
                "parallel_strings INTEGER NOT NULL,\n        "
                "string_voc_mv INTEGER NOT NULL,\n        "
                "array_w INTEGER NOT NULL,",
            ),
            entity_table(
                "monitoring_alert",
                "site_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "raised_on TEXT NOT NULL,\n        "
                "lost_yield_wh INTEGER NOT NULL,\n        "
                "fault_ticket_id TEXT,",
            ),
        ),
    ),
]
