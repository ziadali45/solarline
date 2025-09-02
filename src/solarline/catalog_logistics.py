"""
Logistics and freight: Shipments, customs, freight invoices and route surveys get
modules to site without surprises.
"""

from __future__ import annotations

from solarline import declarations

SHIPMENT_PLAN = declarations.chain(
    "ops",
    name="shipment_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("carrier"),
        declarations.integer("pallet_count", minimum=0),
        declarations.integer("vehicle_capacity_pallets", minimum=0),
        declarations.day("ship_on"),
    ),
    states=("planned", "booked", "shipped", "delivered"),
    readonly_fields=("site_id", "carrier"),
    summary_fields=("site_id", "carrier", "pallet_count", "vehicle_capacity_pallets"),
    unique_fields=("site_id", "ship_on", "carrier"),
)

CUSTOMS_ENTRY = declarations.chain(
    "ops",
    name="customs_entry",
    fields=(
        declarations.text("entry_ref"),
        declarations.text("commodity_code"),
        declarations.cents("duty_cents", minimum=0),
        declarations.cents("goods_value_cents", minimum=0),
        declarations.day("cleared_on"),
    ),
    states=("filed", "cleared", "queried"),
    readonly_fields=("entry_ref", "commodity_code"),
    summary_fields=("entry_ref", "commodity_code", "duty_cents", "goods_value_cents"),
    unique_fields=("entry_ref",),
)

FREIGHT_INVOICE = declarations.chain(
    "finance",
    name="freight_invoice",
    fields=(
        declarations.text("carrier"),
        declarations.text("invoice_ref"),
        declarations.cents("amount_cents", minimum=0),
        declarations.cents("quoted_cents", minimum=0),
        declarations.integer("tolerance_bp", minimum=0),
    ),
    states=("received", "checked", "approved", "disputed"),
    readonly_fields=("carrier", "invoice_ref"),
    summary_fields=("carrier", "invoice_ref", "amount_cents", "quoted_cents"),
    unique_fields=("invoice_ref",),
)

ROUTE_SURVEY = declarations.chain(
    "ops",
    name="route_survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("route_ref"),
        declarations.integer("max_vehicle_kg", minimum=0),
        declarations.integer("bridge_limit_kg", minimum=0),
        declarations.integer("tight_turns", minimum=0),
    ),
    states=("commissioned", "surveyed", "approved"),
    readonly_fields=("site_id", "route_ref"),
    summary_fields=("site_id", "route_ref", "max_vehicle_kg", "bridge_limit_kg"),
    unique_fields=("site_id", "route_ref"),
)

ENTITIES = (SHIPMENT_PLAN, CUSTOMS_ENTRY, FREIGHT_INVOICE, ROUTE_SURVEY)
