"""Installed assets, string layout checks and alert flow."""

from solarline.electrical_math import string_voc_mv
from solarline.engine import Engine
from tests.conftest import create, make_inverter, make_panel


def test_asset_and_alert_flow(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "installed_asset",
        "asset1",
        site_id="site1",
        kind="inverter",
        serial_number="VW-123",
        capacity_w="10000",
        installed_on="2027-02-12",
    )
    seeded_engine.transition("installed_asset", "asset1", "faulty", "boss")
    assert (
        seeded_engine.transition("installed_asset", "asset1", "installed", "boss")["state"]
        == "installed"
    )
    create(
        seeded_engine,
        "monitoring_alert",
        "al1",
        site_id="site1",
        kind="offline",
        raised_on="2027-04-01",
        lost_yield_wh="42000",
    )
    seeded_engine.transition("monitoring_alert", "al1", "acknowledged", "boss")
    assert (
        seeded_engine.transition("monitoring_alert", "al1", "cleared", "boss")["state"] == "cleared"
    )


def test_string_layout_voltage(seeded_engine: Engine) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    voc = string_voc_mv(49800, 18)
    row = seeded_engine.create(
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
    assert seeded_engine.transition("string_layout", "sl1", "checked", "boss")["state"] == "checked"
