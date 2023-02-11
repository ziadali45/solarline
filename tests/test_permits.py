"""Permit and grid-connection lifecycles."""

import pytest

from solarline.engine import Engine
from solarline.errors import ConflictError, RefusalError
from tests.conftest import make_admin, make_customer, make_site


def seeded(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)


def test_permit_rejection_can_redraft(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "permit",
        "pm1",
        {
            "site_id": "site1",
            "kind": "building",
            "authority": "City Council",
            "fee_cents": "250.00",
        },
        "boss",
    )
    engine.transition("permit", "pm1", "submitted", "boss")
    engine.transition("permit", "pm1", "rejected", "boss")
    assert engine.transition("permit", "pm1", "draft", "boss")["state"] == "draft"


def test_grid_connection_energise_flow(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "grid_connection",
        "gc1",
        {
            "site_id": "site1",
            "network_operator": "GridCo",
            "export_limit_w": "8000",
            "connection_type": "three_phase",
            "meter_point_id": "MP-001",
            "connection_fee_cents": "900.00",
        },
        "boss",
    )
    with pytest.raises(RefusalError):
        engine.transition("grid_connection", "gc1", "energised", "boss")
    for target in ("offered", "accepted", "energised"):
        row = engine.transition("grid_connection", "gc1", target, "boss")
    assert row["state"] == "energised"
    assert row["export_limit_w"] == 8000


def test_meter_point_unique(engine: Engine) -> None:
    seeded(engine)
    payload = {
        "site_id": "site1",
        "network_operator": "GridCo",
        "export_limit_w": "0",
        "connection_type": "single_phase",
        "meter_point_id": "MP-001",
        "connection_fee_cents": "0",
    }
    engine.create("grid_connection", "gc1", payload, "boss")
    with pytest.raises(ConflictError):
        engine.create("grid_connection", "gc2", payload, "boss")
