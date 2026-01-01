"""Equipment catalogue records and uniqueness."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    assert_input_error,
    create,
    make_admin,
    make_battery,
    make_inverter,
    make_panel,
)


def test_catalogue_round_trip(engine: Engine) -> None:
    make_admin(engine)
    make_panel(engine)
    make_inverter(engine)
    make_battery(engine)
    panel = engine.show("panel_model", "p550", "boss")
    assert panel["watt_peak"] == 550
    assert panel["unit_price_cents"] == 12000
    assert engine.show("inverter_model", "inv10", "boss")["phase"] == "three"
    assert engine.show("battery_model", "bat10", "boss")["capacity_wh"] == 10240


def test_model_code_unique(engine: Engine) -> None:
    make_admin(engine)
    make_panel(engine)
    with pytest.raises(errors.ConflictError):
        make_panel(engine, "p550b")  # same model_code as the seeded panel


def test_efficiency_bp_bounded(engine: Engine) -> None:
    make_admin(engine)
    with assert_input_error():
        create(
            engine,
            "panel_model",
            "magic",
            manufacturer="Magic",
            model_code="M-1",
            watt_peak="900",
            area_cm2="10000",
            efficiency_bp="10001",
            voc_mv="50000",
            isc_ma="10000",
            unit_price_cents="1.00",
            warranty_years="1",
        )


def test_discontinue_flow(engine: Engine) -> None:
    make_admin(engine)
    make_panel(engine)
    assert engine.transition("panel_model", "p550", "preferred", "boss")["state"] == "preferred"
    row = engine.transition("panel_model", "p550", "discontinued", "boss")
    assert row["state"] == "discontinued"
