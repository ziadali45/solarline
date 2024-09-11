"""Quotes and proposals: priced systems offered to customers."""

from __future__ import annotations

from solarline import declarations

QUOTE = declarations.seated(
    "commercial",
    name="quote",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.ref("site_id", "site"),
        declarations.ref("yield_estimate_id", "yield_estimate", required=False),
        declarations.integer("capacity_w", minimum=1),
        declarations.cents("subtotal_cents", minimum=0),
        declarations.bp("discount_bp"),
        declarations.bp("tax_bp"),
        declarations.cents("total_cents", minimum=0),
        declarations.day("valid_until"),
        declarations.enum("finance", ("cash", "loan", "lease", "ppa")),
    ),
    states=("draft", "sent", "accepted", "declined", "expired", "cancelled"),
    transitions={
        "draft": ("sent", "cancelled"),
        "sent": ("accepted", "declined", "expired", "cancelled"),
        "accepted": (),
        "declined": (),
        "expired": (),
        "cancelled": (),
    },
    readonly_fields=("customer_id", "site_id", "subtotal_cents", "total_cents"),
    summary_fields=("customer_id", "capacity_w", "total_cents"),
)

QUOTE_LINE = declarations.seated_linear(
    "commercial",
    name="quote_line",
    fields=(
        declarations.ref("quote_id", "quote"),
        declarations.enum("kind", ("panel", "inverter", "battery", "mounting", "labour", "other")),
        declarations.text("description"),
        declarations.integer("quantity", minimum=1),
        declarations.cents("unit_price_cents", minimum=0),
        declarations.cents("line_total_cents", minimum=0),
    ),
    states=("included", "optional", "excluded"),
    readonly_fields=("quote_id", "line_total_cents"),
    summary_fields=("quote_id", "kind", "line_total_cents"),
)


ENTITIES = (
    QUOTE,
    QUOTE_LINE,
)
