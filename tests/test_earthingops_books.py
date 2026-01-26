"""Earthing operations book, checks and CLI assert outcomes."""

from solarline import reports, services_earthingops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bonding_audit,
    make_earth_grid_extension,
    make_earth_resistance_test,
    make_electrode_inspection,
    make_lightning_down_conductor_check,
)


def _seed_earthingops(engine: Engine) -> None:
    make_earth_resistance_test(engine, "r9earthingops1")
    services_earthingops.pass_earth_resistance_test(engine, "r9earthingops1", "boss")
    make_electrode_inspection(engine, "r9earthingops2")
    services_earthingops.verify_electrode_inspection(engine, "r9earthingops2", "boss")
    make_bonding_audit(engine, "r9earthingops3")
    services_earthingops.pass_bonding_audit(engine, "r9earthingops3", "boss")
    make_lightning_down_conductor_check(engine, "r9earthingops4")
    services_earthingops.verify_lightning_down_conductor_check(engine, "r9earthingops4", "boss")
    make_earth_grid_extension(engine, "r9earthingops5")
    services_earthingops.complete_earth_grid_extension(engine, "r9earthingops5", "boss")


def test_earthingops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_earthingops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "earthingops", "2027-12-31")
    assert book["earth_tests"] == 1
    assert book["electrodes_checked"] == 64
    assert book["bonds_checked"] == 480
    assert book["conductors_checked"] == 28
    assert book["earth_extension_cost_cents"] == 720000


def test_earthingops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_earthingops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_earth_resistance_over",
            "verified_electrode_failures_over",
            "passed_bonding_missing_over",
            "verified_conductor_damage_over",
            "completed_earth_extension_short",
        ),
    )
    store.execute(
        "UPDATE earth_resistance_test SET resistance_milliohm = 15000 WHERE id = 'r9earthingops1'"
    )
    assert "passed_earth_resistance_over" in failing_checks(store)


def test_earthingops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_earth_resistance_test, "r9earthingops1", "earth_resistance_test"
    )
    assert_duplicate(
        seeded_engine, make_electrode_inspection, "r9earthingops2", "electrode_inspection"
    )
    assert_duplicate(seeded_engine, make_bonding_audit, "r9earthingops3", "bonding_audit")
    assert_duplicate(
        seeded_engine,
        make_lightning_down_conductor_check,
        "r9earthingops4",
        "lightning_down_conductor_check",
    )
    assert_duplicate(
        seeded_engine, make_earth_grid_extension, "r9earthingops5", "earth_grid_extension"
    )


def test_earthingops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "earthingops",
        (
            "earth_resistance_test",
            "electrode_inspection",
            "bonding_audit",
            "lightning_down_conductor_check",
            "earth_grid_extension",
        ),
        (
            "earth_tests",
            "electrodes_checked",
            "bonds_checked",
            "conductors_checked",
            "earth_extension_cost_cents",
        ),
    )
