"""
Customer care: Complaints, satisfaction, escalations and service credits are tracked to
closure, not inbox memory.
"""

from __future__ import annotations

from solarline import declarations

COMPLAINT_CASE = declarations.chain(
    "commercial",
    name="complaint_case",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.day("opened_on"),
        declarations.enum("category", ("billing", "performance", "damage", "delay", "other")),
        declarations.enum("severity", ("low", "medium", "high")),
        declarations.day("due_on"),
    ),
    states=("open", "investigating", "resolved", "closed"),
    readonly_fields=("customer_id", "opened_on"),
    summary_fields=("customer_id", "opened_on", "category", "severity"),
    unique_fields=("customer_id", "opened_on", "category"),
)

SATISFACTION_SURVEY = declarations.chain(
    "commercial",
    name="satisfaction_survey",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.day("sent_on"),
        declarations.integer("score", minimum=0),
        declarations.integer("responses", minimum=0),
        declarations.integer("invited", minimum=0),
    ),
    states=("sent", "answered", "reported"),
    readonly_fields=("customer_id", "sent_on"),
    summary_fields=("customer_id", "sent_on", "score", "responses"),
    unique_fields=("customer_id", "sent_on"),
)

ESCALATION_RECORD = declarations.chain(
    "commercial",
    name="escalation_record",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.day("escalated_on"),
        declarations.integer("level", minimum=0),
        declarations.text("owner"),
        declarations.day("due_on"),
    ),
    states=("open", "in_progress", "closed"),
    readonly_fields=("customer_id", "escalated_on"),
    summary_fields=("customer_id", "escalated_on", "level", "owner"),
    unique_fields=("customer_id", "escalated_on"),
)

SERVICE_CREDIT_NOTE = declarations.chain(
    "finance",
    name="service_credit_note",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.cents("amount_cents", minimum=0),
        declarations.cents("invoice_total_cents", minimum=0),
        declarations.day("issued_on"),
        declarations.text("reason"),
    ),
    states=("draft", "issued", "applied", "void"),
    readonly_fields=("customer_id", "amount_cents"),
    summary_fields=("customer_id", "amount_cents", "invoice_total_cents", "issued_on"),
    unique_fields=("customer_id", "issued_on", "reason"),
)

ENTITIES = (COMPLAINT_CASE, SATISFACTION_SURVEY, ESCALATION_RECORD, SERVICE_CREDIT_NOTE)
