"""Generator operations book, checks and CLI assert outcomes."""

from solarline import reports, services_generatorops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_fuel_quality_check,
    make_fuel_tank_inspection,
    make_generator_service_visit,
    make_generator_start_test,
    make_load_bank_run_record,
)


def _seed_generatorops(engine: Engine) -> None:
    make_generator_start_test(engine, "r10generatorops1")
    services_generatorops.pass_generator_start_test(engine, "r10generatorops1", "boss")
    make_fuel_quality_check(engine, "r10generatorops2")
    services_generatorops.verify_fuel_quality_check(engine, "r10generatorops2", "boss")
    make_load_bank_run_record(engine, "r10generatorops3")
    services_generatorops.complete_load_bank_run_record(engine, "r10generatorops3", "boss")
    make_fuel_tank_inspection(engine, "r10generatorops4")
    services_generatorops.pass_fuel_tank_inspection(engine, "r10generatorops4", "boss")
    make_generator_service_visit(engine, "r10generatorops5")
    services_generatorops.complete_generator_service_visit(engine, "r10generatorops5", "boss")


def test_generatorops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_generatorops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "generatorops", "2027-12-31")
    assert book["generator_starts_passed"] == 4
    assert book["fuel_water_ppm"] == 120
    assert book["load_bank_cost_cents"] == 840000
    assert book["fuel_litres_stored"] == 3200
    assert book["generator_cost_cents"] == 560000


def test_generatorops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_generatorops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_generator_starts_failed",
            "verified_fuel_water_over",
            "completed_load_bank_over",
            "passed_fuel_over_capacity",
            "completed_generator_short",
        ),
    )
    store.execute("UPDATE generator_start_test SET starts_passed = 2 WHERE id = 'r10generatorops1'")
    assert "passed_generator_starts_failed" in failing_checks(store)


def test_generatorops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_generator_start_test, "r10generatorops1", "generator_start_test"
    )
    assert_duplicate(
        seeded_engine, make_fuel_quality_check, "r10generatorops2", "fuel_quality_check"
    )
    assert_duplicate(
        seeded_engine, make_load_bank_run_record, "r10generatorops3", "load_bank_run_record"
    )
    assert_duplicate(
        seeded_engine, make_fuel_tank_inspection, "r10generatorops4", "fuel_tank_inspection"
    )
    assert_duplicate(
        seeded_engine, make_generator_service_visit, "r10generatorops5", "generator_service_visit"
    )


def test_generatorops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "generatorops",
        (
            "generator_start_test",
            "fuel_quality_check",
            "load_bank_run_record",
            "fuel_tank_inspection",
            "generator_service_visit",
        ),
        (
            "generator_starts_passed",
            "fuel_water_ppm",
            "load_bank_cost_cents",
            "fuel_litres_stored",
            "generator_cost_cents",
        ),
    )
