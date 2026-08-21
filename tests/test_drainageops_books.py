"""Drainage operations book, checks and CLI assert outcomes."""

from solarline import reports, services_drainageops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_abstraction_meter_reading,
    make_drainage_inspection_record,
    make_flood_defence_check,
    make_silt_trap_service,
    make_water_sampling_round,
)


def _seed_drainageops(engine: Engine) -> None:
    make_drainage_inspection_record(engine, "r10drainageops1")
    services_drainageops.verify_drainage_inspection_record(engine, "r10drainageops1", "boss")
    make_abstraction_meter_reading(engine, "r10drainageops2")
    services_drainageops.review_abstraction_meter_reading(engine, "r10drainageops2", "boss")
    make_flood_defence_check(engine, "r10drainageops3")
    services_drainageops.pass_flood_defence_check(engine, "r10drainageops3", "boss")
    make_silt_trap_service(engine, "r10drainageops4")
    services_drainageops.complete_silt_trap_service(engine, "r10drainageops4", "boss")
    make_water_sampling_round(engine, "r10drainageops5")
    services_drainageops.complete_water_sampling_round(engine, "r10drainageops5", "boss")


def test_drainageops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_drainageops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "drainageops", "2027-12-31")
    assert book["drains_checked"] == 86
    assert book["kilolitres_used"] == 420
    assert book["flood_defences_checked"] == 24
    assert book["silt_traps_serviced"] == 16
    assert book["water_samples_taken"] == 28


def test_drainageops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_drainageops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_drains_over",
            "reviewed_abstraction_over",
            "passed_flood_defences_over",
            "completed_silt_trap_short",
            "completed_water_sample_short",
        ),
    )
    store.execute(
        "UPDATE drainage_inspection_record SET drains_blocked = 120 WHERE id = 'r10drainageops1'"
    )
    assert "verified_drains_over" in failing_checks(store)


def test_drainageops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_drainage_inspection_record,
        "r10drainageops1",
        "drainage_inspection_record",
    )
    assert_duplicate(
        seeded_engine,
        make_abstraction_meter_reading,
        "r10drainageops2",
        "abstraction_meter_reading",
    )
    assert_duplicate(
        seeded_engine, make_flood_defence_check, "r10drainageops3", "flood_defence_check"
    )
    assert_duplicate(seeded_engine, make_silt_trap_service, "r10drainageops4", "silt_trap_service")
    assert_duplicate(
        seeded_engine, make_water_sampling_round, "r10drainageops5", "water_sampling_round"
    )


def test_drainageops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "drainageops",
        (
            "drainage_inspection_record",
            "abstraction_meter_reading",
            "flood_defence_check",
            "silt_trap_service",
            "water_sampling_round",
        ),
        (
            "drains_checked",
            "kilolitres_used",
            "flood_defences_checked",
            "silt_traps_serviced",
            "water_samples_taken",
        ),
    )
