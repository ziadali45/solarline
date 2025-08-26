"""
Treasury workflows: Bank mandates, payment runs, currency hedges and credit facilities
keep cash controlled and authorised.
"""

from __future__ import annotations

from solarline import workflow

activate_bank_mandate = workflow.gate(
    "finance.manage",
    "bank_mandate",
    "draft",
    "active",
    lambda row: (
        int(row["required_signatures"]) > int(row["signatory_count"])
        or int(row["required_signatures"]) < 1
    ),
    "mandate_signatures_invalid",
    "required signatures outside signatory count",
)

approve_payment_run = workflow.gate(
    "finance.manage",
    "payment_run",
    "prepared",
    "approved",
    lambda row: int(row["total_cents"]) > int(row["limit_cents"]) or int(row["payment_count"]) <= 0,
    "payment_run_over_limit",
    "run total over mandate limit or empty",
)

settle_fx_hedge = workflow.gate(
    "finance.manage",
    "fx_hedge",
    "open",
    "settled",
    lambda row: int(row["hedged_bp"]) > 10000 or int(row["notional_cents"]) <= 0,
    "hedge_terms_invalid",
    "hedged share over whole or no notional",
)

activate_credit_facility = workflow.gate(
    "finance.manage",
    "credit_facility",
    "negotiating",
    "active",
    lambda row: int(row["drawn_cents"]) > int(row["limit_cents"]),
    "facility_overdrawn",
    "drawn amount exceeds facility limit",
)
