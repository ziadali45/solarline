"""Quotes and proposals: priced systems offered to customers."""

from __future__ import annotations

from solarline.declarations import (
    bp,
    cents,
    day,
    enum,
    integer,
    ref,
    seated,
    seated_linear,
    text,
)

QUOTE = seated(
    "commercial",
    name="quote",
    fields=(
        ref("customer_id", "customer"),
        ref("site_id", "site"),
        ref("yield_estimate_id", "yield_estimate", required=False),
        integer("capacity_w", minimum=1),
        cents("subtotal_cents", minimum=0),
        bp("discount_bp"),
        bp("tax_bp"),
        cents("total_cents", minimum=0),
        day("valid_until"),
        enum("finance", ("cash", "loan", "lease", "ppa")),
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

QUOTE_LINE = seated_linear(
    "commercial",
    name="quote_line",
    fields=(
        ref("quote_id", "quote"),
        enum("kind", ("panel", "inverter", "battery", "mounting", "labour", "other")),
        text("description"),
        integer("quantity", minimum=1),
        cents("unit_price_cents", minimum=0),
        cents("line_total_cents", minimum=0),
    ),
    states=("included", "optional", "excluded"),
    readonly_fields=("quote_id", "line_total_cents"),
    summary_fields=("quote_id", "kind", "line_total_cents"),
)


ENTITIES = (
    QUOTE,
    QUOTE_LINE,
)
