"""
Logistics and freight: Shipments, customs, freight invoices and route surveys get
modules to site without surprises.
"""

from __future__ import annotations

from solarline import declarations

SHIPMENT_PLAN = declarations.chain(
    "ops",
    name="shipment_plan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:carrier",
        "int:pallet_count",
        "int:vehicle_capacity_pallets",
        "day:ship_on",
    ),
    states=("planned", "booked", "shipped", "delivered"),
    readonly_fields=("site_id", "carrier"),
    summary_fields=("site_id", "carrier", "pallet_count", "vehicle_capacity_pallets"),
    unique_fields=("site_id", "ship_on", "carrier"),
)

CUSTOMS_ENTRY = declarations.chain(
    "ops",
    name="customs_entry",
    fields=declarations.field_spec(
        "text:entry_ref",
        "text:commodity_code",
        "cents:duty_cents",
        "cents:goods_value_cents",
        "day:cleared_on",
    ),
    states=("filed", "cleared", "queried"),
    readonly_fields=("entry_ref", "commodity_code"),
    summary_fields=("entry_ref", "commodity_code", "duty_cents", "goods_value_cents"),
    unique_fields=("entry_ref",),
)

FREIGHT_INVOICE = declarations.chain(
    "finance",
    name="freight_invoice",
    fields=declarations.field_spec(
        "text:carrier",
        "text:invoice_ref",
        "cents:amount_cents",
        "cents:quoted_cents",
        "int:tolerance_bp",
    ),
    states=("received", "checked", "approved", "disputed"),
    readonly_fields=("carrier", "invoice_ref"),
    summary_fields=("carrier", "invoice_ref", "amount_cents", "quoted_cents"),
    unique_fields=("invoice_ref",),
)

ROUTE_SURVEY = declarations.chain(
    "ops",
    name="route_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:route_ref",
        "int:max_vehicle_kg",
        "int:bridge_limit_kg",
        "int:tight_turns",
    ),
    states=("commissioned", "surveyed", "approved"),
    readonly_fields=("site_id", "route_ref"),
    summary_fields=("site_id", "route_ref", "max_vehicle_kg", "bridge_limit_kg"),
    unique_fields=("site_id", "route_ref"),
)

ENTITIES = (SHIPMENT_PLAN, CUSTOMS_ENTRY, FREIGHT_INVOICE, ROUTE_SURVEY)
