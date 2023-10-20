"""Goods receipt workflow advances order state by coverage."""

import pytest

from solarline import services_procurement
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import RunCli, bootstrap_cli, create
from tests.test_procurement import make_order


def _acknowledged(engine: Engine) -> None:
    make_order(engine)
    create(
        engine,
        "purchase_line",
        "pl1",
        order_id="po1",
        description="Panels",
        quantity="19",
        unit_price_cents="120.00",
        line_total_cents="2280.00",
    )
    engine.transition("purchase_order", "po1", "sent", "boss")
    engine.transition("purchase_order", "po1", "acknowledged", "boss")


def test_partial_then_full_receipt(seeded_engine: Engine) -> None:
    _acknowledged(seeded_engine)
    services_procurement.receive_goods(seeded_engine, "po1", "gr1", "2027-02-20", 10, 1, "boss")
    assert seeded_engine.show("purchase_order", "po1", "boss")["state"] == "part_received"
    services_procurement.receive_goods(seeded_engine, "po1", "gr2", "2027-02-22", 9, 0, "boss")
    assert seeded_engine.show("purchase_order", "po1", "boss")["state"] == "received"


def test_receive_against_draft_refused(seeded_engine: Engine) -> None:
    make_order(seeded_engine)
    with pytest.raises(RefusalError):
        services_procurement.receive_goods(seeded_engine, "po1", "gr1", "2027-02-20", 1, 0, "boss")


def test_receive_negative_units_refused(seeded_engine: Engine) -> None:
    _acknowledged(seeded_engine)
    with pytest.raises(RefusalError):
        services_procurement.receive_goods(seeded_engine, "po1", "gr1", "2027-02-20", -1, 0, "boss")


def test_receive_goods_cli_missing_order(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli(
        "receive-goods",
        "missing",
        "gr1",
        "--received-on",
        "2027-02-20",
        "--units-received",
        "1",
    )
    assert code == 1
    assert "not_found" in err
