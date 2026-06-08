"""Transformer operations book, checks and CLI assert outcomes."""

from solarline import reports, services_transformerops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_buchholz_relay_test,
    make_cooling_fan_check,
    make_oil_analysis_record,
    make_tap_changer_service,
    make_winding_temperature_review,
)


def _seed_transformerops(engine: Engine) -> None:
    make_oil_analysis_record(engine, "r10transformerops1")
    services_transformerops.review_oil_analysis_record(engine, "r10transformerops1", "boss")
    make_cooling_fan_check(engine, "r10transformerops2")
    services_transformerops.verify_cooling_fan_check(engine, "r10transformerops2", "boss")
    make_tap_changer_service(engine, "r10transformerops3")
    services_transformerops.complete_tap_changer_service(engine, "r10transformerops3", "boss")
    make_winding_temperature_review(engine, "r10transformerops4")
    services_transformerops.accept_winding_temperature_review(engine, "r10transformerops4", "boss")
    make_buchholz_relay_test(engine, "r10transformerops5")
    services_transformerops.pass_buchholz_relay_test(engine, "r10transformerops5", "boss")


def test_transformerops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_transformerops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "transformerops", "2027-12-31")
    assert book["oil_moisture_ppm"] == 14
    assert book["cooling_fans_running"] == 12
    assert book["tap_changer_cost_cents"] == 980000
    assert book["winding_temp_c"] == 78
    assert book["buchholz_trips_tested"] == 6


def test_transformerops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_transformerops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_oil_moisture_over",
            "verified_cooling_fans_short",
            "completed_tap_changer_short",
            "accepted_winding_temp_over",
            "passed_buchholz_failures_over",
        ),
    )
    store.execute(
        "UPDATE oil_analysis_record SET moisture_ppm = 41 WHERE id = 'r10transformerops1'"
    )
    assert "reviewed_oil_moisture_over" in failing_checks(store)


def test_transformerops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_oil_analysis_record, "r10transformerops1", "oil_analysis_record"
    )
    assert_duplicate(
        seeded_engine, make_cooling_fan_check, "r10transformerops2", "cooling_fan_check"
    )
    assert_duplicate(
        seeded_engine, make_tap_changer_service, "r10transformerops3", "tap_changer_service"
    )
    assert_duplicate(
        seeded_engine,
        make_winding_temperature_review,
        "r10transformerops4",
        "winding_temperature_review",
    )
    assert_duplicate(
        seeded_engine, make_buchholz_relay_test, "r10transformerops5", "buchholz_relay_test"
    )


def test_transformerops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "transformerops",
        (
            "oil_analysis_record",
            "cooling_fan_check",
            "tap_changer_service",
            "winding_temperature_review",
            "buchholz_relay_test",
        ),
        (
            "oil_moisture_ppm",
            "cooling_fans_running",
            "tap_changer_cost_cents",
            "winding_temp_c",
            "buchholz_trips_tested",
        ),
    )
