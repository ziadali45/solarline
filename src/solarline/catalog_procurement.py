"""Procurement: suppliers, purchase orders and goods receipts.

Stock movements stay the inventory truth; a goods receipt is the
commercial evidence that ordered material actually arrived.
"""

from __future__ import annotations

from solarline.declarations import bp, cents, day, enum, integer, ref, seated, text

SUPPLIER = seated(
    "commercial",
    name="supplier",
    fields=(
        text("name"),
        text("email", unique=True),
        integer("lead_time_days", minimum=0),
        bp("on_time_bp"),
        enum(
            "category", ("modules", "inverters", "batteries", "mounting", "electrical", "general")
        ),
        cents("credit_limit_cents", minimum=0),
    ),
    states=("prospect", "approved", "preferred", "suspended", "closed", "cancelled"),
    transitions={
        "prospect": ("approved", "cancelled"),
        "approved": ("preferred", "suspended", "closed"),
        "preferred": ("approved", "suspended", "closed"),
        "suspended": ("approved", "closed"),
        "closed": (),
        "cancelled": (),
    },
    summary_fields=("name", "category", "lead_time_days"),
)

PURCHASE_ORDER = seated(
    "commercial",
    name="purchase_order",
    fields=(
        ref("supplier_id", "supplier"),
        text("number", unique=True),
        day("ordered_on"),
        day("expected_on"),
        cents("subtotal_cents", minimum=0),
        cents("freight_cents", minimum=0),
        cents("total_cents", minimum=0),
        enum("terms", ("prepaid", "net_14", "net_30", "net_60")),
    ),
    states=("draft", "sent", "acknowledged", "part_received", "received", "cancelled"),
    transitions={
        "draft": ("sent", "cancelled"),
        "sent": ("acknowledged", "cancelled"),
        "acknowledged": ("part_received", "received", "cancelled"),
        "part_received": ("received", "cancelled"),
        "received": (),
        "cancelled": (),
    },
    readonly_fields=("supplier_id", "number", "total_cents"),
    summary_fields=("number", "supplier_id", "expected_on", "total_cents"),
)

PURCHASE_LINE = seated(
    "commercial",
    name="purchase_line",
    fields=(
        ref("order_id", "purchase_order"),
        ref("part_id", "spare_part", required=False),
        text("description"),
        integer("quantity", minimum=1),
        cents("unit_price_cents", minimum=0),
        cents("line_total_cents", minimum=0),
    ),
    states=("ordered", "part_received", "received", "cancelled"),
    transitions={
        "ordered": ("part_received", "received", "cancelled"),
        "part_received": ("received", "cancelled"),
        "received": (),
        "cancelled": (),
    },
    readonly_fields=("order_id", "line_total_cents"),
    summary_fields=("order_id", "description", "quantity"),
)

GOODS_RECEIPT = seated(
    "ops",
    name="goods_receipt",
    fields=(
        ref("order_id", "purchase_order"),
        day("received_on"),
        ref("received_by_id", "staff"),
        integer("units_received", minimum=0),
        integer("units_rejected", minimum=0),
        text("delivery_reference", required=False),
    ),
    states=("recorded", "verified", "disputed", "cancelled"),
    transitions={
        "recorded": ("verified", "disputed", "cancelled"),
        "verified": (),
        "disputed": ("verified", "cancelled"),
        "cancelled": (),
    },
    readonly_fields=("order_id",),
    summary_fields=("order_id", "received_on", "units_received"),
)

ENTITIES = (
    SUPPLIER,
    PURCHASE_ORDER,
    PURCHASE_LINE,
    GOODS_RECEIPT,
)
