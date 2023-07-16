"""Procurement book: open orders, exposure and receipt quality."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create
from tests.test_procurement import make_order


def test_procurement_book_totals(seeded_engine: Engine, store: Store) -> None:
    make_order(seeded_engine)
    seeded_engine.transition("supplier", "sup1", "approved", "boss")
    seeded_engine.transition("purchase_order", "po1", "sent", "boss")
    create(
        seeded_engine,
        "goods_receipt",
        "gr1",
        order_id="po1",
        received_on="2027-02-20",
        received_by_id="boss",
        units_received="48",
        units_rejected="2",
    )
    seeded_engine.transition("goods_receipt", "gr1", "verified", "boss")
    book = reports.procurement_book(store, "2027-03-01")
    assert book["verified_units_received"] == 48
    assert book["receipt_quality_bp"] == 9600
    orders = book["open_orders_by_state"]
    assert isinstance(orders, list) and orders[0]["overdue"] == 1


def test_procurement_book_unknown_quality(seeded_engine: Engine, store: Store) -> None:
    book = reports.procurement_book(store, "2027-03-01")
    assert book["receipt_quality_bp"] is None
    assert book["open_orders_by_state"] == []
