"""
Warehouse and stores workflows: Pallets, locations and cycle counts keep spares findable
when a site is down.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def mark_location_full(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a warehouse location to full when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "warehouse_location", record_id, "active", "warehouse_location_not_active"
        )
        if int(row["used_pallets"]) < int(row["capacity_pallets"]):
            raise errors.RefusalError("location_not_full", "location marked full below capacity")
        return engine.transition("warehouse_location", record_id, "full", actor)


def reconcile_cycle_count(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a cycle count to reconciled when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "cycle_count", record_id, "counted", "cycle_count_not_counted"
        )
        if int(row["counted_units"]) != int(row["expected_units"]):
            raise errors.RefusalError(
                "cycle_count_variance", "counted units differ from expected units"
            )
        return engine.transition("cycle_count", record_id, "reconciled", actor)


def pick_pallet(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a pallet record to picked when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "pallet_record", record_id, "stored", "pallet_record_not_stored"
        )
        if int(row["weight_kg"]) > int(row["rated_kg"]):
            raise errors.RefusalError("pallet_overweight", "pallet weight exceeds its rating")
        return engine.transition("pallet_record", record_id, "picked", actor)


def issue_goods(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a goods issue to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "goods_issue", record_id, "requested", "goods_issue_not_requested"
        )
        if int(row["quantity"]) > int(row["stock_before"]):
            raise errors.RefusalError(
                "goods_over_stock", "issue quantity exceeds stock before issue"
            )
        return engine.transition("goods_issue", record_id, "issued", actor)
