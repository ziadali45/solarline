"""
Warehouse and stores workflows: Pallets, locations and cycle counts keep spares findable
when a site is down.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def mark_location_full(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a warehouse location to full when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "warehouse_location",
        record_id,
        "active",
        "full",
        lambda row: int(row["used_pallets"]) < int(row["capacity_pallets"]),
        "location_not_full",
        "location marked full below capacity",
    )


def reconcile_cycle_count(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a cycle count to reconciled when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "cycle_count",
        record_id,
        "counted",
        "reconciled",
        lambda row: int(row["counted_units"]) != int(row["expected_units"]),
        "cycle_count_variance",
        "counted units differ from expected units",
    )


def pick_pallet(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a pallet record to picked when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "pallet_record",
        record_id,
        "stored",
        "picked",
        lambda row: int(row["weight_kg"]) > int(row["rated_kg"]),
        "pallet_overweight",
        "pallet weight exceeds its rating",
    )


def issue_goods(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a goods issue to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "goods_issue",
        record_id,
        "requested",
        "issued",
        lambda row: int(row["quantity"]) > int(row["stock_before"]),
        "goods_over_stock",
        "issue quantity exceeds stock before issue",
    )
