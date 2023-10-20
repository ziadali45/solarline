"""Quote builder pricing and telemetry CSV import."""

import pytest

from solarline import checks
from solarline import services_design as services
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_battery, make_inverter, make_panel


def test_build_quote_prices_from_catalogue(seeded_engine: Engine) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    make_battery(seeded_engine)
    quote = services.build_quote(
        seeded_engine,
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
    lines = seeded_engine.list("quote_line", "boss")
    assert len(lines) == 4
    assert sum(int(row["line_total_cents"]) for row in lines) == 1320000


def test_built_quote_passes_reconciliation(seeded_engine: Engine, store: Store) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    services.build_quote(
        seeded_engine,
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
    seeded_engine.transition("quote", "q1", "sent", "boss")
    result = checks.run_checks(store, "2027-01-15")
    assert result["failures"] == 0


def test_telemetry_csv_import_reports_bad_rows(seeded_engine: Engine) -> None:
    text = (
        "date,energy_wh\n2027-03-01,42000\n2027-03-02,not-a-number\n2027-03-03,43000\ngarbage-row\n"
    )
    result = services.import_telemetry_csv(seeded_engine, "site1", "ti1", text, "boss")
    assert result["accepted"] == 2
    failures = result["failures"]
    assert isinstance(failures, list)
    assert len(failures) == 2
    readings = seeded_engine.list("meter_reading", "boss")
    assert sum(int(row["energy_wh"]) for row in readings) == 85000
    assert seeded_engine.show("telemetry_import", "ti1", "boss")["state"] == "applied"


def test_import_telemetry_no_valid_rows_refused(seeded_engine: Engine) -> None:
    from solarline.errors import RefusalError

    with pytest.raises(RefusalError):
        services.import_telemetry_csv(
            seeded_engine, "site1", "ti-bad", "date,energy_wh\nbogus,1\n", "boss"
        )
