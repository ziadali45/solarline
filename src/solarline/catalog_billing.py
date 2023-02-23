"""Invoicing, payment milestones and payments received."""

from __future__ import annotations

from solarline.declarations import Entity, bp, cents, day, enum, ref, text
from solarline.engine import Catalog

MILESTONE = Entity(
    name="milestone",
    fields=(
        ref("project_id", "project"),
        text("label"),
        bp("share_bp"),
        cents("amount_cents", minimum=0),
        day("due_on"),
        enum("trigger", ("signing", "delivery", "install_start", "commissioning", "handover")),
    ),
    states=("pending", "reached", "invoiced", "paid", "cancelled"),
    transitions={
        "pending": ("reached", "cancelled"),
        "reached": ("invoiced",),
        "invoiced": ("paid",),
        "paid": (),
        "cancelled": (),
    },
    create_permission="finance.write",
    update_permission="finance.write",
    manage_permission="finance.manage",
    readonly_fields=("project_id",),
    summary_fields=("project_id", "label", "amount_cents", "due_on"),
)

INVOICE = Entity(
    name="invoice",
    fields=(
        ref("customer_id", "customer"),
        ref("milestone_id", "milestone", required=False),
        text("number", unique=True),
        cents("subtotal_cents", minimum=0),
        bp("tax_bp"),
        cents("total_cents", minimum=0),
        day("issued_on"),
        day("due_on"),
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
    create_permission="finance.write",
    update_permission="finance.write",
    manage_permission="finance.manage",
    readonly_fields=("customer_id", "number"),
    summary_fields=("customer_id", "number", "total_cents", "due_on"),
)

PAYMENT = Entity(
    name="payment",
    fields=(
        ref("invoice_id", "invoice"),
        cents("amount_cents", minimum=1),
        day("received_on"),
        enum("method", ("bank_transfer", "card", "cash", "direct_debit")),
        text("reference", required=False),
    ),
    states=("recorded", "cleared", "bounced", "refunded"),
    transitions={
        "recorded": ("cleared", "bounced"),
        "cleared": ("refunded",),
        "bounced": (),
        "refunded": (),
    },
    create_permission="finance.write",
    update_permission="finance.write",
    manage_permission="finance.manage",
    readonly_fields=("invoice_id", "amount_cents"),
    summary_fields=("invoice_id", "amount_cents", "received_on"),
)


def register(catalog: Catalog) -> None:
    catalog.register(MILESTONE)
    catalog.register(INVOICE)
    catalog.register(PAYMENT)
