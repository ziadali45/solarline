"""
Settlement operations workflows: Metered settlement, imbalance reviews and PPA invoices
keep revenue reconciled.
"""

from __future__ import annotations

from solarline import workflow

settle_metered_generation_settlement = workflow.gate(
    "finance.manage",
    "metered_generation_settlement",
    "draft",
    "settled",
    lambda row: int(row["megawatt_hours_settled"]) < int(row["megawatt_hours_metered"]),
    "generation_settlement_short",
    "megawatt hours settled below megawatt hours metered",
)

review_imbalance_charge_review = workflow.gate(
    "finance.manage",
    "imbalance_charge_review",
    "draft",
    "reviewed",
    lambda row: int(row["imbalance_kwh"]) > int(row["imbalance_allowance_kwh"]),
    "imbalance_over_allowance",
    "imbalance kilowatt hours above the allowance",
)

issue_ppa_invoice_run = workflow.gate(
    "commercial.manage",
    "ppa_invoice_run",
    "draft",
    "issued",
    lambda row: int(row["invoices_issued"]) < int(row["invoices_due"]),
    "ppa_invoices_short",
    "PPA invoices issued below invoices due",
)

approve_curtailment_compensation_claim = workflow.gate(
    "commercial.manage",
    "curtailment_compensation_claim",
    "pending",
    "approved",
    lambda row: int(row["curtailed_mwh"]) > int(row["compensable_mwh"]),
    "curtailment_claim_over",
    "curtailed megawatt hours above compensable hours",
)

certify_availability_payment_calculation = workflow.gate(
    "finance.manage",
    "availability_payment_calculation",
    "draft",
    "certified",
    lambda row: int(row["availability_score_bp"]) < int(row["availability_threshold_bp"]),
    "availability_below_threshold",
    "availability score below the payment threshold",
)

accept_deemed_generation_estimate = workflow.gate(
    "engineering.manage",
    "deemed_generation_estimate",
    "draft",
    "accepted",
    lambda row: int(row["deemed_mwh"]) > int(row["deemed_cap_mwh"]),
    "deemed_generation_over_cap",
    "deemed generation above the cap",
)

apply_tariff_rate_application = workflow.gate(
    "finance.manage",
    "tariff_rate_application",
    "draft",
    "applied",
    lambda row: int(row["tariff_uplift_bp"]) > int(row["uplift_cap_bp"]),
    "tariff_uplift_over_cap",
    "tariff uplift above the cap",
)

reconcile_settlement_reconciliation = workflow.gate(
    "finance.manage",
    "settlement_reconciliation",
    "open",
    "reconciled",
    lambda row: int(row["entries_reconciled"]) < int(row["entries_posted"]),
    "settlement_reconciliation_short",
    "entries reconciled below entries posted",
)

release_credit_note_issuance = workflow.gate(
    "finance.manage",
    "credit_note_issuance",
    "pending",
    "released",
    lambda row: int(row["credit_notes_issued"]) > int(row["credit_notes_approved"]),
    "credit_notes_over_approved",
    "credit notes issued above credit notes approved",
)

confirm_payment_run_authorisation = workflow.gate(
    "finance.manage",
    "payment_run_authorisation",
    "pending",
    "confirmed",
    lambda row: int(row["payments_authorised"]) < int(row["payments_scheduled"]),
    "payment_run_short",
    "payments authorised below payments scheduled",
)
