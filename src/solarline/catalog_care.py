"""
Customer care: Complaints, satisfaction, escalations and service credits are tracked to
closure, not inbox memory.
"""

from __future__ import annotations

from solarline import declarations

COMPLAINT_CASE = declarations.chain(
    "commercial",
    name="complaint_case",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "day:opened_on",
        "enum:category:billing|performance|damage|delay|other",
        "enum:severity:low|medium|high",
        "day:due_on",
    ),
    states=("open", "investigating", "resolved", "closed"),
    readonly_fields=("customer_id", "opened_on"),
    summary_fields=("customer_id", "opened_on", "category", "severity"),
    unique_fields=("customer_id", "opened_on", "category"),
)

SATISFACTION_SURVEY = declarations.chain(
    "commercial",
    name="satisfaction_survey",
    fields=declarations.field_spec(
        "ref:customer_id:customer", "day:sent_on", "int:score", "int:responses", "int:invited"
    ),
    states=("sent", "answered", "reported"),
    readonly_fields=("customer_id", "sent_on"),
    summary_fields=("customer_id", "sent_on", "score", "responses"),
    unique_fields=("customer_id", "sent_on"),
)

ESCALATION_RECORD = declarations.chain(
    "commercial",
    name="escalation_record",
    fields=declarations.field_spec(
        "ref:customer_id:customer", "day:escalated_on", "int:level", "text:owner", "day:due_on"
    ),
    states=("open", "in_progress", "closed"),
    readonly_fields=("customer_id", "escalated_on"),
    summary_fields=("customer_id", "escalated_on", "level", "owner"),
    unique_fields=("customer_id", "escalated_on"),
)

SERVICE_CREDIT_NOTE = declarations.chain(
    "finance",
    name="service_credit_note",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:amount_cents",
        "cents:invoice_total_cents",
        "day:issued_on",
        "text:reason",
    ),
    states=("draft", "issued", "applied", "void"),
    readonly_fields=("customer_id", "amount_cents"),
    summary_fields=("customer_id", "amount_cents", "invoice_total_cents", "issued_on"),
    unique_fields=("customer_id", "issued_on", "reason"),
)

ENTITIES = (COMPLAINT_CASE, SATISFACTION_SURVEY, ESCALATION_RECORD, SERVICE_CREDIT_NOTE)
