"""Settlement operations workflows: Metered settlement, imbalance reviews and PPA invoices
keep revenue reconciled."""

from __future__ import annotations

from solarline import workflow

settle_metered_generation_settlement = workflow.field_gate(
    "finance.manage metered_generation_settlement draft settled "
    "megawatt_hours_settled < megawatt_hours_metered "
    "generation_settlement_short|megawatt hours settled below megawatt hours "
    "metered"
)

review_imbalance_charge_review = workflow.field_gate(
    "finance.manage imbalance_charge_review draft reviewed imbalance_kwh > "
    "imbalance_allowance_kwh imbalance_over_allowance|imbalance kilowatt hours "
    "above the allowance"
)

issue_ppa_invoice_run = workflow.field_gate(
    "commercial.manage ppa_invoice_run draft issued invoices_issued < "
    "invoices_due ppa_invoices_short|PPA invoices issued below invoices due"
)

approve_curtailment_compensation_claim = workflow.field_gate(
    "commercial.manage curtailment_compensation_claim pending approved "
    "curtailed_mwh > compensable_mwh curtailment_claim_over|curtailed megawatt "
    "hours above compensable hours"
)

certify_availability_payment_calculation = workflow.field_gate(
    "finance.manage availability_payment_calculation draft certified "
    "availability_score_bp < availability_threshold_bp "
    "availability_below_threshold|availability score below the payment threshold"
)

accept_deemed_generation_estimate = workflow.field_gate(
    "engineering.manage deemed_generation_estimate draft accepted deemed_mwh > "
    "deemed_cap_mwh deemed_generation_over_cap|deemed generation above the cap"
)

apply_tariff_rate_application = workflow.field_gate(
    "finance.manage tariff_rate_application draft applied tariff_uplift_bp > "
    "uplift_cap_bp tariff_uplift_over_cap|tariff uplift above the cap"
)

reconcile_settlement_reconciliation = workflow.field_gate(
    "finance.manage settlement_reconciliation open reconciled entries_reconciled "
    "< entries_posted settlement_reconciliation_short|entries reconciled below "
    "entries posted"
)

release_credit_note_issuance = workflow.field_gate(
    "finance.manage credit_note_issuance pending released credit_notes_issued > "
    "credit_notes_approved credit_notes_over_approved|credit notes issued above "
    "credit notes approved"
)

confirm_payment_run_authorisation = workflow.field_gate(
    "finance.manage payment_run_authorisation pending confirmed "
    "payments_authorised < payments_scheduled payment_run_short|payments "
    "authorised below payments scheduled"
)
