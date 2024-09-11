"""Warehouse throughput, space and shrinkage arithmetic, exact integers.

Counts are whole picks, orders, pallets and units; time is whole
minutes; floor area is square centimetres; money is integer cents;
shares are basis points (bp, 10_000 bp is 100%) and hourly rates
are thousandths so a slow hour is not rounded to a whole order.
A rate over no labour, no orders or no positions is ``None``
(unknown).  Occupancy above the space that exists is a contradiction
and is refused, never reported as more than full.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "cost_per_order_cents",
    "cost_variance_bp",
    "dock_utilisation_bp",
    "inventory_turns_milli",
    "labour_minutes_per_order",
    "order_cycle_minutes",
    "orders_per_labour_hour_milli",
    "pick_accuracy_bp",
    "picks_per_hour_milli",
    "putaway_backlog_days",
    "receiving_discrepancy_bp",
    "shrinkage_bp",
    "space_per_pallet_cm2",
    "storage_density_bp",
    "throughput_gap_orders",
]


def picks_per_hour_milli(picks: int, labour_minutes: int) -> int | None:
    """Pick rate in thousandths of a pick per labour hour."""
    validation.require_non_negative("picks", picks)
    validation.require_non_negative("labour_minutes", labour_minutes)
    if labour_minutes == 0:
        return None
    return picks * 60_000 // labour_minutes


def dock_utilisation_bp(occupied_dock_minutes: int, available_dock_minutes: int) -> int | None:
    """Share of available dock time with a vehicle against the door."""
    return validation.ratio_bp(
        "occupied_dock_minutes",
        occupied_dock_minutes,
        "available_dock_minutes",
        available_dock_minutes,
    )


def storage_density_bp(occupied_pallets: int, pallet_positions: int) -> int | None:
    """Occupied share of the pallet positions the building holds."""
    return validation.ratio_bp(
        "occupied_pallets", occupied_pallets, "pallet_positions", pallet_positions
    )


def order_cycle_minutes(queue_minutes: int, pick_minutes: int, pack_minutes: int) -> int:
    """Door-to-door cycle: waiting, picking, then packing, in minutes."""
    validation.require_non_negative("queue_minutes", queue_minutes)
    validation.require_non_negative("pick_minutes", pick_minutes)
    validation.require_non_negative("pack_minutes", pack_minutes)
    return queue_minutes + pick_minutes + pack_minutes


def shrinkage_bp(lost_units: int, counted_units: int) -> int | None:
    """Units unaccounted for as a share of the units counted."""
    return validation.ratio_bp("lost_units", lost_units, "counted_units", counted_units)


def pick_accuracy_bp(correct_picks: int, total_picks: int) -> int | None:
    """Share of picks that pulled the right item first time."""
    return validation.ratio_bp("correct_picks", correct_picks, "total_picks", total_picks)


def orders_per_labour_hour_milli(orders: int, labour_minutes: int) -> int | None:
    """Shipped orders per labour hour, in thousandths of an order."""
    validation.require_non_negative("orders", orders)
    validation.require_non_negative("labour_minutes", labour_minutes)
    return None if labour_minutes == 0 else orders * 60_000 // labour_minutes


def cost_per_order_cents(warehouse_cost_cents: int, orders: int) -> int | None:
    """Running cost of the building spread over orders shipped."""
    validation.require_non_negative("warehouse_cost_cents", warehouse_cost_cents)
    validation.require_non_negative("orders", orders)
    if orders == 0:
        return None
    return warehouse_cost_cents // orders


def putaway_backlog_days(backlog_pallets: int, pallets_per_day: int) -> int:
    """Days to shelve the waiting pallets, rounded up to whole days."""
    validation.require_non_negative("backlog_pallets", backlog_pallets)
    validation.require_positive("pallets_per_day", pallets_per_day)
    return validation.ceil_div(backlog_pallets, pallets_per_day)


def inventory_turns_milli(units_shipped: int, average_units_on_hand: int) -> int | None:
    """Stock turns in thousandths: shipped over average holding."""
    validation.require_non_negative("units_shipped", units_shipped)
    validation.require_non_negative("average_units_on_hand", average_units_on_hand)
    if average_units_on_hand == 0:
        return None
    return units_shipped * 1_000 // average_units_on_hand


def space_per_pallet_cm2(floor_area_cm2: int, pallet_positions: int) -> int | None:
    """Floor area standing behind each pallet position, in cm2."""
    validation.require_non_negative("floor_area_cm2", floor_area_cm2)
    validation.require_non_negative("pallet_positions", pallet_positions)
    return None if pallet_positions == 0 else floor_area_cm2 // pallet_positions


def receiving_discrepancy_bp(rejected_units: int, delivered_units: int) -> int | None:
    """Share of a delivery turned away at the goods-in door."""
    return validation.ratio_bp("rejected_units", rejected_units, "delivered_units", delivered_units)


def throughput_gap_orders(target_orders: int, actual_orders: int) -> int:
    """Signed shortfall against target; negative means target beaten."""
    validation.require_non_negative("target_orders", target_orders)
    validation.require_non_negative("actual_orders", actual_orders)
    return target_orders - actual_orders


def labour_minutes_per_order(total_minutes: int, orders: int) -> int | None:
    """Hands-on minutes embodied in each order that left."""
    validation.require_non_negative("total_minutes", total_minutes)
    validation.require_non_negative("orders", orders)
    if orders == 0:
        return None
    return total_minutes // orders


def cost_variance_bp(actual_cents: int, budget_cents: int) -> int | None:
    """Signed spend against budget; positive is over, in bp of budget.

    Unknown against a zero budget, and truncated toward zero so an
    overspend a fraction of a bp wide is not inflated.
    """
    validation.require_non_negative("actual_cents", actual_cents)
    validation.require_non_negative("budget_cents", budget_cents)
    if budget_cents == 0:
        return None
    drift = actual_cents - budget_cents
    magnitude = abs(drift) * validation.FULL_BP // budget_cents
    return magnitude if drift >= 0 else -magnitude
