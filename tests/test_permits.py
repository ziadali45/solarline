"""Permit and grid-connection lifecycles."""

import pytest

from solarline.engine import Engine
from solarline.errors import ConflictError, RefusalError
from tests.conftest import create


def test_permit_rejection_can_redraft(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "permit",
        "pm1",
        site_id="site1",
        kind="building",
        authority="City Council",
        fee_cents="250.00",
    )
    seeded_engine.transition("permit", "pm1", "submitted", "boss")
    seeded_engine.transition("permit", "pm1", "rejected", "boss")
    assert seeded_engine.transition("permit", "pm1", "draft", "boss")["state"] == "draft"


def test_grid_connection_energise_flow(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "grid_connection",
        "gc1",
        site_id="site1",
        network_operator="GridCo",
        export_limit_w="8000",
        connection_type="three_phase",
        meter_point_id="MP-001",
        connection_fee_cents="900.00",
    )
    with pytest.raises(RefusalError):
        seeded_engine.transition("grid_connection", "gc1", "energised", "boss")
    for target in ("offered", "accepted", "energised"):
        row = seeded_engine.transition("grid_connection", "gc1", target, "boss")
    assert row["state"] == "energised"
    assert row["export_limit_w"] == 8000


def test_meter_point_unique(seeded_engine: Engine) -> None:
    payload = {
        "site_id": "site1",
        "network_operator": "GridCo",
        "export_limit_w": "0",
        "connection_type": "single_phase",
        "meter_point_id": "MP-001",
        "connection_fee_cents": "0",
    }
    seeded_engine.create("grid_connection", "gc1", payload, "boss")
    with pytest.raises(ConflictError):
        seeded_engine.create("grid_connection", "gc2", payload, "boss")
