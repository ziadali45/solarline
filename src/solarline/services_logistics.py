"""
Logistics and freight workflows: Shipments, customs, freight invoices and route surveys
get modules to site without surprises.
"""

from __future__ import annotations

from solarline import workflow

book_shipment = workflow.gate(
    "ops.manage",
    "shipment_plan",
    "planned",
    "booked",
    lambda row: int(row["pallet_count"]) > int(row["vehicle_capacity_pallets"]),
    "shipment_over_capacity",
    "pallets exceed vehicle capacity",
)

clear_customs_entry = workflow.gate(
    "ops.manage",
    "customs_entry",
    "filed",
    "cleared",
    lambda row: int(row["duty_cents"]) > int(row["goods_value_cents"]),
    "duty_over_value",
    "duty exceeds goods value",
)

approve_freight_invoice = workflow.gate(
    "finance.manage",
    "freight_invoice",
    "checked",
    "approved",
    lambda row: (
        int(row["amount_cents"]) * 10000
        > int(row["quoted_cents"]) * (10000 + int(row["tolerance_bp"]))
    ),
    "freight_over_quote",
    "freight invoice beyond quote tolerance",
)

approve_route_survey = workflow.gate(
    "ops.manage",
    "route_survey",
    "surveyed",
    "approved",
    lambda row: int(row["max_vehicle_kg"]) > int(row["bridge_limit_kg"]),
    "route_over_bridge_limit",
    "vehicle mass exceeds bridge limit on route",
)
