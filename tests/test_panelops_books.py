"""Module operations book, checks and CLI assert outcomes."""

from solarline import reports, services_panelops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_connector_inspection,
    make_hotspot_scan,
    make_soiling_measurement,
    make_string_balance_test,
)


def _seed_panelops(engine: Engine) -> None:
    make_soiling_measurement(engine, "r8panelops1")
    engine.transition("soiling_measurement", "r8panelops1", "assessed", "boss")
    services_panelops.close_soiling_measurement(engine, "r8panelops1", "boss")
    make_hotspot_scan(engine, "r8panelops2")
    engine.transition("hotspot_scan", "r8panelops2", "scanned", "boss")
    services_panelops.close_hotspot_scan(engine, "r8panelops2", "boss")
    make_connector_inspection(engine, "r8panelops3")
    engine.transition("connector_inspection", "r8panelops3", "inspected", "boss")
    services_panelops.close_connector_inspection(engine, "r8panelops3", "boss")
    make_string_balance_test(engine, "r8panelops4")
    engine.transition("string_balance_test", "r8panelops4", "tested", "boss")
    services_panelops.accept_string_balance(engine, "r8panelops4", "boss")


def test_panelops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_panelops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "panelops", "2027-12-31")
    assert book["soiling_measurements_closed"] == 1
    assert book["hotspot_modules_scanned"] == 1400
    assert book["connectors_checked"] == 640
    assert book["string_tests_accepted"] == 1


def test_panelops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_panelops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "closed_soiling_monitor_over",
            "closed_hotspot_unreplaced",
            "closed_connector_unremade",
            "accepted_string_spread_over",
        ),
    )
    store.execute("UPDATE soiling_measurement SET loss_bp = 520 WHERE id = 'r8panelops1'")
    assert "closed_soiling_monitor_over" in failing_checks(store)


def test_panelops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_soiling_measurement, "r8panelops1", "soiling_measurement")
    assert_duplicate(seeded_engine, make_hotspot_scan, "r8panelops2", "hotspot_scan")
    assert_duplicate(
        seeded_engine, make_connector_inspection, "r8panelops3", "connector_inspection"
    )
    assert_duplicate(seeded_engine, make_string_balance_test, "r8panelops4", "string_balance_test")


def test_panelops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "panelops",
        ("soiling_measurement", "hotspot_scan", "connector_inspection", "string_balance_test"),
        (
            "soiling_measurements_closed",
            "hotspot_modules_scanned",
            "connectors_checked",
            "string_tests_accepted",
        ),
    )
