"""
Billing operations: Direct debits, late charges, refunds and write-offs keep receivables
collectable and auditable.
"""

from __future__ import annotations

from solarline import declarations

DIRECT_DEBIT_MANDATE = declarations.chain(
    "finance",
    name="direct_debit_mandate",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "text:mandate_ref",
        "day:signed_on",
        "int:max_amount_cents",
        "cents:typical_cents",
    ),
    states=("pending", "active", "cancelled"),
    readonly_fields=("customer_id", "mandate_ref"),
    summary_fields=("customer_id", "mandate_ref", "signed_on", "max_amount_cents"),
    unique_fields=("mandate_ref",),
)

LATE_PAYMENT_CHARGE = declarations.chain(
    "finance",
    name="late_payment_charge",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:overdue_cents",
        "int:days_late",
        "int:rate_bp",
        "cents:charge_cents",
    ),
    states=("calculated", "applied", "waived"),
    readonly_fields=("customer_id", "overdue_cents"),
    summary_fields=("customer_id", "overdue_cents", "days_late", "rate_bp"),
    unique_fields=("customer_id", "overdue_cents"),
)

REFUND_RECORD = declarations.chain(
    "finance",
    name="refund_record",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:amount_cents",
        "cents:paid_cents",
        "day:refunded_on",
        "text:reason",
    ),
    states=("requested", "approved", "paid", "rejected"),
    readonly_fields=("customer_id", "amount_cents"),
    summary_fields=("customer_id", "amount_cents", "paid_cents", "refunded_on"),
    unique_fields=("customer_id", "refunded_on", "reason"),
)

WRITE_OFF = declarations.chain(
    "finance",
    name="write_off",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:amount_cents",
        "int:age_days",
        "int:minimum_age_days",
        "text:approved_by",
    ),
    states=("proposed", "approved", "posted"),
    readonly_fields=("customer_id", "amount_cents"),
    summary_fields=("customer_id", "amount_cents", "age_days", "minimum_age_days"),
    unique_fields=("customer_id", "amount_cents"),
)

ENTITIES = (DIRECT_DEBIT_MANDATE, LATE_PAYMENT_CHARGE, REFUND_RECORD, WRITE_OFF)
