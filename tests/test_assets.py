"""Installed assets, string layout checks and alert flow."""

from solarline.electrical_math import string_voc_mv
from solarline.engine import Engine
from tests.conftest import make_inverter, make_panel, seed_site


def test_asset_and_alert_flow(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "installed_asset",
        "asset1",
        {
            "site_id": "site1",
            "kind": "inverter",
            "serial_number": "VW-123",
            "capacity_w": "10000",
            "installed_on": "2027-02-12",
        },
        "boss",
    )
    engine.transition("installed_asset", "asset1", "faulty", "boss")
    assert (
        engine.transition("installed_asset", "asset1", "installed", "boss")["state"] == "installed"
    )
    engine.create(
        "monitoring_alert",
        "al1",
        {
            "site_id": "site1",
            "kind": "offline",
            "raised_on": "2027-04-01",
            "lost_yield_wh": "42000",
        },
        "boss",
    )
    engine.transition("monitoring_alert", "al1", "acknowledged", "boss")
    assert engine.transition("monitoring_alert", "al1", "cleared", "boss")["state"] == "cleared"


def test_string_layout_voltage(engine: Engine) -> None:
    seed_site(engine)
    make_panel(engine)
    make_inverter(engine)
    voc = string_voc_mv(49800, 18)
    row = engine.create(
        "string_layout",
        "sl1",
        {
            "site_id": "site1",
            "panel_model_id": "p550",
            "inverter_model_id": "inv10",
            "panels_in_series": "18",
            "parallel_strings": "1",
            "string_voc_mv": str(voc),
            "array_w": "9900",
        },
        "boss",
    )
    assert row["string_voc_mv"] == 896400
    assert engine.transition("string_layout", "sl1", "checked", "boss")["state"] == "checked"
