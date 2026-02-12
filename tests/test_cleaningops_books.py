"""Cleaning operations book, checks and CLI assert outcomes."""

from solarline import reports, services_cleaningops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cleaning_contract_review,
    make_cleaning_water_account,
    make_robot_cleaner_service,
    make_soiling_recovery_check,
    make_wash_cycle,
)


def _seed_cleaningops(engine: Engine) -> None:
    make_wash_cycle(engine, "r9cleaningops1")
    services_cleaningops.complete_wash_cycle(engine, "r9cleaningops1", "boss")
    make_soiling_recovery_check(engine, "r9cleaningops2")
    services_cleaningops.verify_soiling_recovery_check(engine, "r9cleaningops2", "boss")
    make_cleaning_water_account(engine, "r9cleaningops3")
    services_cleaningops.accept_cleaning_water_account(engine, "r9cleaningops3", "boss")
    make_robot_cleaner_service(engine, "r9cleaningops4")
    services_cleaningops.complete_robot_cleaner_service(engine, "r9cleaningops4", "boss")
    make_cleaning_contract_review(engine, "r9cleaningops5")
    services_cleaningops.accept_cleaning_contract_review(engine, "r9cleaningops5", "boss")


def test_cleaningops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_cleaningops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "cleaningops", "2027-12-31")
    assert book["rows_washed"] == 48
    assert book["recovery_bp"] == 860
    assert book["water_litres"] == 42000
    assert book["robot_service_cost_cents"] == 670000
    assert book["cleaning_value_cents"] == 2200000


def test_cleaningops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_cleaningops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_wash_cycle_short",
            "verified_soiling_recovery_short",
            "accepted_cleaning_water_over",
            "completed_robot_service_short",
            "accepted_cleaning_saving_short",
        ),
    )
    store.execute("UPDATE wash_cycle SET rows_washed = 20 WHERE id = 'r9cleaningops1'")
    assert "completed_wash_cycle_short" in failing_checks(store)


def test_cleaningops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_wash_cycle, "r9cleaningops1", "wash_cycle")
    assert_duplicate(
        seeded_engine, make_soiling_recovery_check, "r9cleaningops2", "soiling_recovery_check"
    )
    assert_duplicate(
        seeded_engine, make_cleaning_water_account, "r9cleaningops3", "cleaning_water_account"
    )
    assert_duplicate(
        seeded_engine, make_robot_cleaner_service, "r9cleaningops4", "robot_cleaner_service"
    )
    assert_duplicate(
        seeded_engine, make_cleaning_contract_review, "r9cleaningops5", "cleaning_contract_review"
    )


def test_cleaningops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "cleaningops",
        (
            "wash_cycle",
            "soiling_recovery_check",
            "cleaning_water_account",
            "robot_cleaner_service",
            "cleaning_contract_review",
        ),
        (
            "rows_washed",
            "recovery_bp",
            "water_litres",
            "robot_service_cost_cents",
            "cleaning_value_cents",
        ),
    )
