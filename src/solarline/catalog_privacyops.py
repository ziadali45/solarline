"""
Privacy operations: Data subject requests, retention reviews and access audits keep
personal data governed.
"""

from __future__ import annotations

from solarline import declarations

DATA_SUBJECT_REQUEST = declarations.chain(
    "commercial",
    name="data_subject_request",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:requests_done",
        "int:requests_due",
        "day:due_on",
        "text:handler",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("customer_id", "requests_done"),
    summary_fields=("customer_id", "requests_done", "requests_due", "due_on"),
    unique_fields=("customer_id", "due_on"),
)

RETENTION_REVIEW_RECORD = declarations.site_chain(
    "commercial",
    "retention_review_record",
    ("int:records_reviewed", "int:records_due", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

ACCESS_AUDIT_RECORD = declarations.site_chain(
    "engineering",
    "access_audit_record",
    ("int:accounts_checked", "int:accounts_stale", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

CONSENT_RECORD_AUDIT = declarations.chain(
    "commercial",
    name="consent_record_audit",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:consents_checked",
        "int:consents_missing",
        "day:audited_on",
        "text:auditor",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("customer_id", "consents_checked"),
    summary_fields=("customer_id", "consents_checked", "consents_missing", "audited_on"),
    unique_fields=("customer_id", "audited_on"),
)

BREACH_DRILL_RECORD = declarations.site_chain(
    "engineering",
    "breach_drill_record",
    ("int:actions_done", "int:actions_required", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    DATA_SUBJECT_REQUEST,
    RETENTION_REVIEW_RECORD,
    ACCESS_AUDIT_RECORD,
    CONSENT_RECORD_AUDIT,
    BREACH_DRILL_RECORD,
)
