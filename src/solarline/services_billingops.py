"""
Billing operations workflows: Direct debits, late charges, refunds and write-offs keep
receivables collectable and auditable.
"""

from __future__ import annotations

from solarline import workflow

activate_direct_debit = workflow.gate(
    "finance.manage",
    "direct_debit_mandate",
    "pending",
    "active",
    lambda row: int(row["typical_cents"]) > int(row["max_amount_cents"]),
    "mandate_typical_over_max",
    "typical collection exceeds mandate maximum",
)

apply_late_charge = workflow.gate(
    "finance.manage",
    "late_payment_charge",
    "calculated",
    "applied",
    lambda row: int(row["days_late"]) <= 0 or int(row["charge_cents"]) > int(row["overdue_cents"]),
    "late_charge_invalid",
    "charge applied without lateness or over balance",
)

approve_refund = workflow.gate(
    "finance.manage",
    "refund_record",
    "requested",
    "approved",
    lambda row: int(row["amount_cents"]) > int(row["paid_cents"]),
    "refund_over_paid",
    "refund exceeds amount paid",
)

approve_write_off = workflow.gate(
    "finance.manage",
    "write_off",
    "proposed",
    "approved",
    lambda row: int(row["age_days"]) < int(row["minimum_age_days"]),
    "write_off_too_young",
    "debt written off before minimum age",
)
