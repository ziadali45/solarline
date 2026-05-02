"""Literal migration DDL, round-two era: contracts onward.

Append-only like every era: shipped DDL is never edited, a correction
is a new migration version."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND2: list[Migration] = [
    (
        16,
        entity_tables(
            "service_contract customer_id:t site_id:t tier:t annual_fee_cents:i starts_on:t "
            "ends_on:t response_hours:i availability_target_bp:i included_visits:i "
            "auto_renew:i ~",
            "sla_credit contract_id:t period_start:t period_end:t "
            "measured_availability_bp:i target_availability_bp:i credit_cents:i reason:t ~",
            "performance_guarantee contract_id:t guaranteed_yield_wh:i measurement_years:i "
            "shortfall_rate_bp:i cap_cents:i assessed_on:t ~",
            "contract_renewal contract_id:t offered_on:t new_ends_on:t "
            "new_annual_fee_cents:i uplift_bp:i offer_reference:t? ~",
        ),
    ),
    (
        17,
        entity_tables(
            "supplier name:t email:t lead_time_days:i on_time_bp:i category:t "
            "credit_limit_cents:i ~",
            "purchase_order supplier_id:t number:t ordered_on:t expected_on:t "
            "subtotal_cents:i freight_cents:i total_cents:i terms:t ~",
            "purchase_line order_id:t part_id:t? description:t quantity:i "
            "unit_price_cents:i line_total_cents:i ~",
            "goods_receipt order_id:t received_on:t received_by_id:t units_received:i "
            "units_rejected:i delivery_reference:t? ~",
        ),
    ),
    (
        18,
        entity_tables(
            "incident_report site_id:t? reported_by_id:t occurred_on:t kind:t severity:t "
            "summary:t lost_days:i ~",
            "training_record staff_id:t course:t completed_on:t expires_on:t provider:t passed:i ~",
            "toolbox_talk project_id:t? led_by_id:t held_on:t topic:t attendees:i "
            "signoff_complete:i ~",
            "ppe_item staff_id:t kind:t serial_number:t? issued_on:t inspection_due_on:t "
            "fit_checked:i ~",
        ),
    ),
]
