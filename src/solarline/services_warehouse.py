"""
Warehouse and stores workflows: Pallets, locations and cycle counts keep spares findable
when a site is down.
"""

from __future__ import annotations

from solarline import workflow

mark_location_full = workflow.gate(
    "ops.manage",
    "warehouse_location",
    "active",
    "full",
    lambda row: int(row["used_pallets"]) < int(row["capacity_pallets"]),
    "location_not_full",
    "location marked full below capacity",
)

reconcile_cycle_count = workflow.gate(
    "ops.manage",
    "cycle_count",
    "counted",
    "reconciled",
    lambda row: int(row["counted_units"]) != int(row["expected_units"]),
    "cycle_count_variance",
    "counted units differ from expected units",
)

pick_pallet = workflow.gate(
    "ops.manage",
    "pallet_record",
    "stored",
    "picked",
    lambda row: int(row["weight_kg"]) > int(row["rated_kg"]),
    "pallet_overweight",
    "pallet weight exceeds its rating",
)

issue_goods = workflow.gate(
    "ops.manage",
    "goods_issue",
    "requested",
    "issued",
    lambda row: int(row["quantity"]) > int(row["stock_before"]),
    "goods_over_stock",
    "issue quantity exceeds stock before issue",
)
