"""Switchgear operations book, checks and CLI assert outcomes."""

from solarline import reports, services_switchgearops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_breaker_timing_test,
    make_busbar_inspection_record,
    make_mechanism_service_visit,
    make_sf6_pressure_check,
    make_switchgear_cleaning_record,
)


def _seed_switchgearops(engine: Engine) -> None:
    make_breaker_timing_test(engine, "r10switchgearops1")
    services_switchgearops.pass_breaker_timing_test(engine, "r10switchgearops1", "boss")
    make_busbar_inspection_record(engine, "r10switchgearops2")
    services_switchgearops.pass_busbar_inspection_record(engine, "r10switchgearops2", "boss")
    make_mechanism_service_visit(engine, "r10switchgearops3")
    services_switchgearops.complete_mechanism_service_visit(engine, "r10switchgearops3", "boss")
    make_sf6_pressure_check(engine, "r10switchgearops4")
    services_switchgearops.verify_sf6_pressure_check(engine, "r10switchgearops4", "boss")
    make_switchgear_cleaning_record(engine, "r10switchgearops5")
    services_switchgearops.complete_switchgear_cleaning_record(engine, "r10switchgearops5", "boss")


def test_switchgearops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_switchgearops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "switchgearops", "2027-12-31")
    assert book["breaker_open_ms"] == 42
    assert book["busbar_joints_checked"] == 88
    assert book["mechanism_cost_cents"] == 720000
    assert book["sf6_pressure_mbar"] == 5600
    assert book["cubicle_cost_cents"] == 390000


def test_switchgearops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_switchgearops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_breaker_slow",
            "passed_hot_joints_over",
            "completed_mechanism_short",
            "verified_sf6_low",
            "completed_cubicle_short",
        ),
    )
    store.execute("UPDATE breaker_timing_test SET open_ms = 130 WHERE id = 'r10switchgearops1'")
    assert "passed_breaker_slow" in failing_checks(store)


def test_switchgearops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_breaker_timing_test, "r10switchgearops1", "breaker_timing_test"
    )
    assert_duplicate(
        seeded_engine,
        make_busbar_inspection_record,
        "r10switchgearops2",
        "busbar_inspection_record",
    )
    assert_duplicate(
        seeded_engine, make_mechanism_service_visit, "r10switchgearops3", "mechanism_service_visit"
    )
    assert_duplicate(
        seeded_engine, make_sf6_pressure_check, "r10switchgearops4", "sf6_pressure_check"
    )
    assert_duplicate(
        seeded_engine,
        make_switchgear_cleaning_record,
        "r10switchgearops5",
        "switchgear_cleaning_record",
    )


def test_switchgearops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "switchgearops",
        (
            "breaker_timing_test",
            "busbar_inspection_record",
            "mechanism_service_visit",
            "sf6_pressure_check",
            "switchgear_cleaning_record",
        ),
        (
            "breaker_open_ms",
            "busbar_joints_checked",
            "mechanism_cost_cents",
            "sf6_pressure_mbar",
            "cubicle_cost_cents",
        ),
    )
