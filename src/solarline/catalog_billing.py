"""Invoicing, payment milestones and payments received."""

from __future__ import annotations

from solarline import declarations

MILESTONE = declarations.seated(
    "finance",
    name="milestone",
    fields=(
        declarations.ref("project_id", "project"),
        declarations.text("label"),
        declarations.bp("share_bp"),
        declarations.cents("amount_cents", minimum=0),
        declarations.day("due_on"),
        declarations.enum(
            "trigger", ("signing", "delivery", "install_start", "commissioning", "handover")
        ),
    ),
    states=("pending", "reached", "invoiced", "paid", "cancelled"),
    transitions={
        "pending": ("reached", "cancelled"),
        "reached": ("invoiced",),
        "invoiced": ("paid",),
        "paid": (),
        "cancelled": (),
    },
    readonly_fields=("project_id",),
    summary_fields=("project_id", "label", "amount_cents", "due_on"),
)

INVOICE = declarations.seated(
    "finance",
    name="invoice",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.ref("milestone_id", "milestone", required=False),
        declarations.text("number", unique=True),
        declarations.cents("subtotal_cents", minimum=0),
        declarations.bp("tax_bp"),
        declarations.cents("total_cents", minimum=0),
        declarations.day("issued_on"),
        declarations.day("due_on"),
    ),
    states=("draft", "issued", "part_paid", "paid", "overdue", "void"),
    transitions={
        "draft": ("issued", "void"),
        "issued": ("part_paid", "paid", "overdue", "void"),
        "part_paid": ("paid", "overdue"),
        "overdue": ("part_paid", "paid"),
        "paid": (),
        "void": (),
    },
    readonly_fields=("customer_id", "number", "subtotal_cents", "total_cents"),
    summary_fields=("customer_id", "number", "total_cents", "due_on"),
)

PAYMENT = declarations.seated(
    "finance",
    name="payment",
    fields=(
        declarations.ref("invoice_id", "invoice"),
        declarations.cents("amount_cents", minimum=1),
        declarations.day("received_on"),
        declarations.enum("method", ("bank_transfer", "card", "cash", "direct_debit")),
        declarations.text("reference", required=False),
    ),
    states=("recorded", "cleared", "bounced", "refunded"),
    transitions={
        "recorded": ("cleared", "bounced"),
        "cleared": ("refunded",),
        "bounced": (),
        "refunded": (),
    },
    readonly_fields=("invoice_id", "amount_cents"),
    summary_fields=("invoice_id", "amount_cents", "received_on"),
)


ENTITIES = (
    MILESTONE,
    INVOICE,
    PAYMENT,
)
