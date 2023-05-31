"""Telemetry import and meter reading records."""

from solarline.engine import Engine
from tests.conftest import create


def test_import_applies_after_validation(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "telemetry_import",
        "ti1",
        site_id="site1",
        source="inverter_portal",
        period_start="2027-03-01",
        period_end="2027-03-31",
        rows_received="31",
        rows_accepted="31",
    )
    seeded_engine.transition("telemetry_import", "ti1", "validated", "boss")
    assert (
        seeded_engine.transition("telemetry_import", "ti1", "applied", "boss")["state"] == "applied"
    )


def test_readings_by_channel(seeded_engine: Engine) -> None:
    for index, (channel, energy) in enumerate(
        [("generation", 42000), ("export", 15000), ("import", 9000)]
    ):
        seeded_engine.create(
            "meter_reading",
            f"mr{index}",
            {
                "site_id": "site1",
                "channel": channel,
                "reading_on": "2027-03-15",
                "energy_wh": str(energy),
                "quality": "measured",
            },
            "boss",
        )
    rows = seeded_engine.list("meter_reading", "boss")
    assert sum(int(r["energy_wh"]) for r in rows) == 66000
    assert (
        seeded_engine.transition("meter_reading", "mr0", "verified", "boss")["state"] == "verified"
    )
