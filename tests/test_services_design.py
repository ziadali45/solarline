"""Quote builder pricing and telemetry CSV import."""

from solarline import checks
from solarline import services_design as services
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_battery, make_inverter, make_panel


def test_build_quote_prices_from_catalogue(seeded_engine: Engine) -> None:
    engine = seeded_engine
    make_panel(engine)
    make_inverter(engine)
    make_battery(engine)
    quote = services.build_quote(
        engine,
        "q1",
        "acme",
        "site1",
        "p550",
        19,
        "inv10",
        "bat10",
        592000,
        1000,
        2000,
        "2027-01-31",
        "boss",
    )
    # Panels 2280 + inverter 1800 + battery 3200 + labour 5920 = 13200.
    assert quote["subtotal_cents"] == 1320000
    assert quote["capacity_w"] == 10450
    lines = engine.list("quote_line", "boss")
    assert len(lines) == 4
    assert sum(int(row["line_total_cents"]) for row in lines) == 1320000


def test_built_quote_passes_reconciliation(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    make_panel(engine)
    make_inverter(engine)
    services.build_quote(
        engine,
        "q1",
        "acme",
        "site1",
        "p550",
        19,
        "inv10",
        None,
        592000,
        0,
        0,
        "2027-01-31",
        "boss",
    )
    engine.transition("quote", "q1", "sent", "boss")
    result = checks.run_checks(store, "2027-01-15")
    assert result["failures"] == 0


def test_telemetry_csv_import_reports_bad_rows(seeded_engine: Engine) -> None:
    engine = seeded_engine
    text = (
        "date,energy_wh\n2027-03-01,42000\n2027-03-02,not-a-number\n2027-03-03,43000\ngarbage-row\n"
    )
    result = services.import_telemetry_csv(engine, "site1", "ti1", text, "boss")
    assert result["accepted"] == 2
    failures = result["failures"]
    assert isinstance(failures, list)
    assert len(failures) == 2
    readings = engine.list("meter_reading", "boss")
    assert sum(int(row["energy_wh"]) for row in readings) == 85000
    assert engine.show("telemetry_import", "ti1", "boss")["state"] == "applied"
