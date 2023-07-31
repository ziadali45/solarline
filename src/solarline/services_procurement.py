"""Procurement workflows: receiving goods against purchase orders."""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.store import Row


def receive_goods(
    engine: Engine,
    order_id: str,
    receipt_id: str,
    received_on: str,
    units_received: int,
    units_rejected: int,
    actor: str,
) -> Row:
    """Record a verified receipt and advance the order state.

    The order moves to part_received while ordered units remain
    outstanding and to received once receipts cover every line.
    Rejected units never count toward coverage.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    if units_received < 0 or units_rejected < 0:
        raise RefusalError("bad_value", "units must not be negative")
    with engine.store.transaction():
        order = engine.store.fetch("purchase_order", order_id)
        if order is None:
            raise not_found("purchase_order", order_id)
        if order["state"] not in ("acknowledged", "part_received"):
            raise RefusalError(
                "order_not_receivable",
                f"order {order_id} is {order['state']}, not acknowledged",
            )
        receipt = engine.create(
            "goods_receipt",
            receipt_id,
            {
                "order_id": order_id,
                "received_on": received_on,
                "received_by_id": actor,
                "units_received": str(units_received),
                "units_rejected": str(units_rejected),
            },
            actor,
        )
        engine.transition("goods_receipt", receipt_id, "verified", actor)
        ordered = engine.store.aggregate(
            "SELECT COALESCE(SUM(quantity), 0) AS units FROM purchase_line "
            "WHERE order_id = ? AND state != 'cancelled'",
            (order_id,),
        )
        received = engine.store.aggregate(
            "SELECT COALESCE(SUM(units_received), 0) AS units FROM goods_receipt "
            "WHERE order_id = ? AND state = 'verified'",
            (order_id,),
        )
        target = (
            "received"
            if int(received.get("units") or 0) >= int(ordered.get("units") or 0)
            else "part_received"
        )
        if order["state"] != target:
            engine.transition("purchase_order", order_id, target, actor)
    return receipt
