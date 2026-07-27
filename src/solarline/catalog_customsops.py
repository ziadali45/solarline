"""
Customs operations: Import declarations, duty payments and origin checks keep equipment
moving.
"""

from __future__ import annotations

from solarline import declarations

IMPORT_DECLARATION_RECORD = declarations.site_chain(
    "commercial",
    "import_declaration_record",
    ("int:lines_declared", "int:lines_total", "day:declared_on", "text:broker_ref"),
    ("draft", "accepted", "filed"),
)

DUTY_PAYMENT_RECORD = declarations.site_chain(
    "finance",
    "duty_payment_record",
    ("cents:duty_paid_cents", "cents:duty_due_cents", "day:due_on", "text:receipt_ref"),
    ("open", "settled", "closed"),
)

ORIGIN_CERTIFICATE_CHECK = declarations.site_chain(
    "commercial",
    "origin_certificate_check",
    ("int:certificates_checked", "int:certificates_missing", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

BONDED_WAREHOUSE_RECORD = declarations.site_chain(
    "ops",
    "bonded_warehouse_record",
    ("int:pallets_stored", "int:pallets_capacity", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

TARIFF_CLASSIFICATION_REVIEW = declarations.site_chain(
    "commercial",
    "tariff_classification_review",
    ("int:lines_reviewed", "int:lines_total", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    IMPORT_DECLARATION_RECORD,
    DUTY_PAYMENT_RECORD,
    ORIGIN_CERTIFICATE_CHECK,
    BONDED_WAREHOUSE_RECORD,
    TARIFF_CLASSIFICATION_REVIEW,
)
