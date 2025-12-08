"""Battery operations book, checks and CLI assert outcomes."""

from solarline import reports, services_batteryops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_battery_augmentation,
    make_battery_cycle_record,
    make_battery_thermal_check,
    make_state_of_health_test,
)


def _seed_batteryops(engine: Engine) -> None:
    make_battery_cycle_record(engine, "r8batteryops1")
    services_batteryops.review_battery_cycles(engine, "r8batteryops1", "boss")
    make_battery_thermal_check(engine, "r8batteryops2")
    engine.transition("battery_thermal_check", "r8batteryops2", "checked", "boss")
    services_batteryops.close_thermal_check(engine, "r8batteryops2", "boss")
    make_state_of_health_test(engine, "r8batteryops3")
    engine.transition("state_of_health_test", "r8batteryops3", "tested", "boss")
    services_batteryops.accept_health_test(engine, "r8batteryops3", "boss")
    make_battery_augmentation(engine, "r8batteryops4")
    services_batteryops.approve_augmentation(engine, "r8batteryops4", "boss")


def test_batteryops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_batteryops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "batteryops", "2027-12-31")
    assert book["battery_cycles_reviewed"] == 1240
    assert book["thermal_checks_closed"] == 1
    assert book["battery_capacity_kwh"] == 1840
    assert book["augmentation_kwh"] == 400


def test_batteryops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_batteryops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_battery_cycles_over",
            "closed_thermal_pass_over",
            "accepted_health_below",
            "approved_augmentation_short",
        ),
    )
    store.execute("UPDATE battery_cycle_record SET cycles = 7000 WHERE id = 'r8batteryops1'")
    assert "reviewed_battery_cycles_over" in failing_checks(store)


def test_batteryops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_battery_cycle_record, "r8batteryops1", "battery_cycle_record"
    )
    assert_duplicate(
        seeded_engine, make_battery_thermal_check, "r8batteryops2", "battery_thermal_check"
    )
    assert_duplicate(
        seeded_engine, make_state_of_health_test, "r8batteryops3", "state_of_health_test"
    )
    assert_duplicate(
        seeded_engine, make_battery_augmentation, "r8batteryops4", "battery_augmentation"
    )


def test_batteryops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "batteryops",
        (
            "battery_cycle_record",
            "battery_thermal_check",
            "state_of_health_test",
            "battery_augmentation",
        ),
        (
            "battery_cycles_reviewed",
            "thermal_checks_closed",
            "battery_capacity_kwh",
            "augmentation_kwh",
        ),
    )
