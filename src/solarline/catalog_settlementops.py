"""
Settlement operations: Metered settlement, imbalance reviews and PPA invoices keep
revenue reconciled.
"""

from __future__ import annotations

from solarline import declarations

METERED_GENERATION_SETTLEMENT = declarations.chain(
    "finance",
    name="metered_generation_settlement",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:megawatt_hours_settled",
        "int:megawatt_hours_metered",
        "day:settled_on",
        "cents:settlement_value_cents",
    ),
    states=("draft", "settled", "paid"),
    readonly_fields=("customer_id", "megawatt_hours_settled"),
    summary_fields=(
        "customer_id",
        "megawatt_hours_settled",
        "megawatt_hours_metered",
        "settled_on",
    ),
    unique_fields=("customer_id", "settled_on"),
)

IMBALANCE_CHARGE_REVIEW = declarations.chain(
    "finance",
    name="imbalance_charge_review",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:imbalance_kwh",
        "int:imbalance_allowance_kwh",
        "day:reviewed_on",
        "cents:imbalance_cost_cents",
    ),
    states=("draft", "reviewed", "filed"),
    readonly_fields=("customer_id", "imbalance_kwh"),
    summary_fields=("customer_id", "imbalance_kwh", "imbalance_allowance_kwh", "reviewed_on"),
    unique_fields=("customer_id", "reviewed_on"),
)

PPA_INVOICE_RUN = declarations.chain(
    "commercial",
    name="ppa_invoice_run",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:invoices_issued",
        "int:invoices_due",
        "day:due_on",
        "cents:invoiced_total_cents",
    ),
    states=("draft", "issued", "paid"),
    readonly_fields=("customer_id", "invoices_issued"),
    summary_fields=("customer_id", "invoices_issued", "invoices_due", "due_on"),
    unique_fields=("customer_id", "due_on"),
)

CURTAILMENT_COMPENSATION_CLAIM = declarations.chain(
    "commercial",
    name="curtailment_compensation_claim",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:curtailed_mwh",
        "int:compensable_mwh",
        "day:claimed_on",
        "cents:compensation_cents",
    ),
    states=("pending", "approved", "paid"),
    readonly_fields=("customer_id", "curtailed_mwh"),
    summary_fields=("customer_id", "curtailed_mwh", "compensable_mwh", "claimed_on"),
    unique_fields=("customer_id", "claimed_on"),
)

AVAILABILITY_PAYMENT_CALCULATION = declarations.chain(
    "finance",
    name="availability_payment_calculation",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "bp:availability_score_bp",
        "bp:availability_threshold_bp",
        "day:calculated_on",
        "cents:availability_payment_cents",
    ),
    states=("draft", "certified", "paid"),
    readonly_fields=("customer_id", "availability_score_bp"),
    summary_fields=(
        "customer_id",
        "availability_score_bp",
        "availability_threshold_bp",
        "calculated_on",
    ),
    unique_fields=("customer_id", "calculated_on"),
)

DEEMED_GENERATION_ESTIMATE = declarations.chain(
    "engineering",
    name="deemed_generation_estimate",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:deemed_mwh",
        "int:deemed_cap_mwh",
        "day:estimated_on",
        "text:method_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "deemed_mwh"),
    summary_fields=("site_id", "deemed_mwh", "deemed_cap_mwh", "estimated_on"),
    unique_fields=("site_id", "estimated_on"),
)

TARIFF_RATE_APPLICATION = declarations.chain(
    "finance",
    name="tariff_rate_application",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "bp:tariff_uplift_bp",
        "bp:uplift_cap_bp",
        "day:applied_on",
        "cents:tariff_revenue_cents",
    ),
    states=("draft", "applied", "filed"),
    readonly_fields=("customer_id", "tariff_uplift_bp"),
    summary_fields=("customer_id", "tariff_uplift_bp", "uplift_cap_bp", "applied_on"),
    unique_fields=("customer_id", "applied_on"),
)

SETTLEMENT_RECONCILIATION = declarations.chain(
    "finance",
    name="settlement_reconciliation",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:entries_reconciled",
        "int:entries_posted",
        "day:reconciled_on",
        "int:variance_count",
    ),
    states=("open", "reconciled", "closed"),
    readonly_fields=("customer_id", "entries_reconciled"),
    summary_fields=("customer_id", "entries_reconciled", "entries_posted", "reconciled_on"),
    unique_fields=("customer_id", "reconciled_on"),
)

CREDIT_NOTE_ISSUANCE = declarations.chain(
    "finance",
    name="credit_note_issuance",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:credit_notes_issued",
        "int:credit_notes_approved",
        "day:issued_on",
        "cents:credit_total_cents",
    ),
    states=("pending", "released", "paid"),
    readonly_fields=("customer_id", "credit_notes_issued"),
    summary_fields=("customer_id", "credit_notes_issued", "credit_notes_approved", "issued_on"),
    unique_fields=("customer_id", "issued_on"),
)

PAYMENT_RUN_AUTHORISATION = declarations.chain(
    "finance",
    name="payment_run_authorisation",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:payments_authorised",
        "int:payments_scheduled",
        "day:authorised_on",
        "cents:payment_total_cents",
    ),
    states=("pending", "confirmed", "paid"),
    readonly_fields=("customer_id", "payments_authorised"),
    summary_fields=("customer_id", "payments_authorised", "payments_scheduled", "authorised_on"),
    unique_fields=("customer_id", "authorised_on"),
)

ENTITIES = (
    METERED_GENERATION_SETTLEMENT,
    IMBALANCE_CHARGE_REVIEW,
    PPA_INVOICE_RUN,
    CURTAILMENT_COMPENSATION_CLAIM,
    AVAILABILITY_PAYMENT_CALCULATION,
    DEEMED_GENERATION_ESTIMATE,
    TARIFF_RATE_APPLICATION,
    SETTLEMENT_RECONCILIATION,
    CREDIT_NOTE_ISSUANCE,
    PAYMENT_RUN_AUTHORISATION,
)
