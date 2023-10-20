"""Literal migration DDL, round-two era: contracts onward.

Append-only like every era: shipped DDL is never edited, a correction
is a new migration version.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND2: list[Migration] = [
    (
        16,
        (
            entity_table(
                "service_contract",
                "customer_id TEXT NOT NULL,\n        "
                "site_id TEXT NOT NULL,\n        "
                "tier TEXT NOT NULL,\n        "
                "annual_fee_cents INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "response_hours INTEGER NOT NULL,\n        "
                "availability_target_bp INTEGER NOT NULL,\n        "
                "included_visits INTEGER NOT NULL,\n        "
                "auto_renew INTEGER NOT NULL,",
            ),
            entity_table(
                "sla_credit",
                "contract_id TEXT NOT NULL,\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "measured_availability_bp INTEGER NOT NULL,\n        "
                "target_availability_bp INTEGER NOT NULL,\n        "
                "credit_cents INTEGER NOT NULL,\n        "
                "reason TEXT NOT NULL,",
            ),
            entity_table(
                "performance_guarantee",
                "contract_id TEXT NOT NULL,\n        "
                "guaranteed_yield_wh INTEGER NOT NULL,\n        "
                "measurement_years INTEGER NOT NULL,\n        "
                "shortfall_rate_bp INTEGER NOT NULL,\n        "
                "cap_cents INTEGER NOT NULL,\n        "
                "assessed_on TEXT NOT NULL,",
            ),
            entity_table(
                "contract_renewal",
                "contract_id TEXT NOT NULL,\n        "
                "offered_on TEXT NOT NULL,\n        "
                "new_ends_on TEXT NOT NULL,\n        "
                "new_annual_fee_cents INTEGER NOT NULL,\n        "
                "uplift_bp INTEGER NOT NULL,\n        "
                "offer_reference TEXT,",
            ),
        ),
    ),
    (
        17,
        (
            entity_table(
                "supplier",
                "name TEXT NOT NULL,\n        "
                "email TEXT NOT NULL,\n        "
                "lead_time_days INTEGER NOT NULL,\n        "
                "on_time_bp INTEGER NOT NULL,\n        "
                "category TEXT NOT NULL,\n        "
                "credit_limit_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "purchase_order",
                "supplier_id TEXT NOT NULL,\n        "
                "number TEXT NOT NULL,\n        "
                "ordered_on TEXT NOT NULL,\n        "
                "expected_on TEXT NOT NULL,\n        "
                "subtotal_cents INTEGER NOT NULL,\n        "
                "freight_cents INTEGER NOT NULL,\n        "
                "total_cents INTEGER NOT NULL,\n        "
                "terms TEXT NOT NULL,",
            ),
            entity_table(
                "purchase_line",
                "order_id TEXT NOT NULL,\n        "
                "part_id TEXT,\n        "
                "description TEXT NOT NULL,\n        "
                "quantity INTEGER NOT NULL,\n        "
                "unit_price_cents INTEGER NOT NULL,\n        "
                "line_total_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "goods_receipt",
                "order_id TEXT NOT NULL,\n        "
                "received_on TEXT NOT NULL,\n        "
                "received_by_id TEXT NOT NULL,\n        "
                "units_received INTEGER NOT NULL,\n        "
                "units_rejected INTEGER NOT NULL,\n        "
                "delivery_reference TEXT,",
            ),
        ),
    ),
    (
        18,
        (
            entity_table(
                "incident_report",
                "site_id TEXT,\n        "
                "reported_by_id TEXT NOT NULL,\n        "
                "occurred_on TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,\n        "
                "summary TEXT NOT NULL,\n        "
                "lost_days INTEGER NOT NULL,",
            ),
            entity_table(
                "training_record",
                "staff_id TEXT NOT NULL,\n        "
                "course TEXT NOT NULL,\n        "
                "completed_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "provider TEXT NOT NULL,\n        "
                "passed INTEGER NOT NULL,",
            ),
            entity_table(
                "toolbox_talk",
                "project_id TEXT,\n        "
                "led_by_id TEXT NOT NULL,\n        "
                "held_on TEXT NOT NULL,\n        "
                "topic TEXT NOT NULL,\n        "
                "attendees INTEGER NOT NULL,\n        "
                "signoff_complete INTEGER NOT NULL,",
            ),
            entity_table(
                "ppe_item",
                "staff_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "serial_number TEXT,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "inspection_due_on TEXT NOT NULL,\n        "
                "fit_checked INTEGER NOT NULL,",
            ),
        ),
    ),
]
