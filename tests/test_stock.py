"""Spare part stock movements and balance arithmetic."""

from solarline.engine import Engine
from tests.conftest import make_admin


def test_stock_balance_from_movements(engine: Engine) -> None:
    make_admin(engine)
    engine.create(
        "spare_part",
        "mc4",
        {
            "sku": "MC4-SET",
            "description": "MC4 connector pair",
            "category": "connector",
            "reorder_level": "20",
            "unit_cost_cents": "3.50",
        },
        "boss",
    )
    moves = [("receipt", 100), ("issue", -30), ("return", 5), ("write_off", -2)]
    for index, (kind, delta) in enumerate(moves):
        engine.create(
            "stock_movement",
            f"sm{index}",
            {
                "part_id": "mc4",
                "kind": kind,
                "quantity_delta": str(delta),
                "moved_on": "2027-04-02",
            },
            "boss",
        )
    rows = engine.list("stock_movement", "boss")
    assert sum(int(r["quantity_delta"]) for r in rows) == 73
