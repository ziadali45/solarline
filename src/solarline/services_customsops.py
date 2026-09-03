"""
Customs operations workflows: Import declarations, duty payments and origin checks keep
equipment moving.
"""

from __future__ import annotations

from solarline import workflow

accept_import_declaration_record = workflow.field_gate(
    "commercial.manage import_declaration_record draft accepted lines_declared < "
    "lines_total declaration_lines_short|lines declared below lines total"
)

settle_duty_payment_record = workflow.field_gate(
    "finance.manage duty_payment_record open settled duty_paid_cents < "
    "duty_due_cents duty_payment_short|duty paid below duty due"
)

verify_origin_certificate_check = workflow.field_gate(
    "commercial.manage origin_certificate_check planned verified "
    "certificates_missing > certificates_checked "
    "missing_certificates_over|missing certificates above certificates checked"
)

complete_bonded_warehouse_record = workflow.field_gate(
    "ops.manage bonded_warehouse_record open completed pallets_stored > "
    "pallets_capacity pallets_over_capacity|pallets stored above warehouse "
    "capacity"
)

accept_tariff_classification_review = workflow.field_gate(
    "commercial.manage tariff_classification_review draft accepted "
    "lines_reviewed < lines_total classification_review_short|lines reviewed "
    "below lines total"
)
