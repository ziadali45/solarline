"""Ventilation operations book, checks and CLI assert outcomes."""

from solarline import reports, services_ventilationops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_filter_change_record,
    make_humidity_control_check,
    make_louvre_inspection_record,
    make_room_airflow_check,
    make_room_temperature_review,
)


def _seed_ventilationops(engine: Engine) -> None:
    make_room_airflow_check(engine, "r10ventilationops1")
    services_ventilationops.verify_room_airflow_check(engine, "r10ventilationops1", "boss")
    make_filter_change_record(engine, "r10ventilationops2")
    services_ventilationops.complete_filter_change_record(engine, "r10ventilationops2", "boss")
    make_room_temperature_review(engine, "r10ventilationops3")
    services_ventilationops.accept_room_temperature_review(engine, "r10ventilationops3", "boss")
    make_louvre_inspection_record(engine, "r10ventilationops4")
    services_ventilationops.pass_louvre_inspection_record(engine, "r10ventilationops4", "boss")
    make_humidity_control_check(engine, "r10ventilationops5")
    services_ventilationops.verify_humidity_control_check(engine, "r10ventilationops5", "boss")


def test_ventilationops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_ventilationops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "ventilationops", "2027-12-31")
    assert book["room_airflow_m3h"] == 4200
    assert book["filter_change_cost_cents"] == 190000
    assert book["room_temp_c"] == 31
    assert book["louvres_checked"] == 40
    assert book["humidity_bp"] == 5200


def test_ventilationops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_ventilationops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_room_airflow_low",
            "completed_filter_change_short",
            "accepted_room_temp_over",
            "passed_blocked_louvres_over",
            "verified_humidity_over",
        ),
    )
    store.execute(
        "UPDATE room_airflow_check SET airflow_m3h = 2600 WHERE id = 'r10ventilationops1'"
    )
    assert "verified_room_airflow_low" in failing_checks(store)


def test_ventilationops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_room_airflow_check, "r10ventilationops1", "room_airflow_check"
    )
    assert_duplicate(
        seeded_engine, make_filter_change_record, "r10ventilationops2", "filter_change_record"
    )
    assert_duplicate(
        seeded_engine, make_room_temperature_review, "r10ventilationops3", "room_temperature_review"
    )
    assert_duplicate(
        seeded_engine,
        make_louvre_inspection_record,
        "r10ventilationops4",
        "louvre_inspection_record",
    )
    assert_duplicate(
        seeded_engine, make_humidity_control_check, "r10ventilationops5", "humidity_control_check"
    )


def test_ventilationops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "ventilationops",
        (
            "room_airflow_check",
            "filter_change_record",
            "room_temperature_review",
            "louvre_inspection_record",
            "humidity_control_check",
        ),
        (
            "room_airflow_m3h",
            "filter_change_cost_cents",
            "room_temp_c",
            "louvres_checked",
            "humidity_bp",
        ),
    )
