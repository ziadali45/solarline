"""Procurement: suppliers, purchase orders and goods receipts.

Stock movements stay the inventory truth; a goods receipt is the
commercial evidence that ordered material actually arrived.
"""

from __future__ import annotations

from solarline import declarations

SUPPLIER = declarations.seated(
    "commercial",
    name="supplier",
    fields=(
        declarations.text("name"),
        declarations.text("email", unique=True),
        declarations.integer("lead_time_days", minimum=0),
        declarations.bp("on_time_bp"),
        declarations.enum(
            "category", ("modules", "inverters", "batteries", "mounting", "electrical", "general")
        ),
        declarations.cents("credit_limit_cents", minimum=0),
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

PURCHASE_ORDER = declarations.seated(
    "commercial",
    name="purchase_order",
    fields=(
        declarations.ref("supplier_id", "supplier"),
        declarations.text("number", unique=True),
        declarations.day("ordered_on"),
        declarations.day("expected_on"),
        declarations.cents("subtotal_cents", minimum=0),
        declarations.cents("freight_cents", minimum=0),
        declarations.cents("total_cents", minimum=0),
        declarations.enum("terms", ("prepaid", "net_14", "net_30", "net_60")),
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

PURCHASE_LINE = declarations.seated(
    "commercial",
    name="purchase_line",
    fields=(
        declarations.ref("order_id", "purchase_order"),
        declarations.ref("part_id", "spare_part", required=False),
        declarations.text("description"),
        declarations.integer("quantity", minimum=1),
        declarations.cents("unit_price_cents", minimum=0),
        declarations.cents("line_total_cents", minimum=0),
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

GOODS_RECEIPT = declarations.seated(
    "ops",
    name="goods_receipt",
    fields=(
        declarations.ref("order_id", "purchase_order"),
        declarations.day("received_on"),
        declarations.ref("received_by_id", "staff"),
        declarations.integer("units_received", minimum=0),
        declarations.integer("units_rejected", minimum=0),
        declarations.text("delivery_reference", required=False),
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
