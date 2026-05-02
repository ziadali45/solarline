"""Microgrid operations book, checks and CLI assert outcomes."""

from solarline import reports, services_microgridops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_community_load_metering,
    make_diesel_displacement_account,
    make_grid_resynchronisation_test,
    make_islanding_test_record,
    make_microgrid_dispatch_schedule,
)


def _seed_microgridops(engine: Engine) -> None:
    make_islanding_test_record(engine, "r9microgridops1")
    services_microgridops.pass_islanding_test_record(engine, "r9microgridops1", "boss")
    make_microgrid_dispatch_schedule(engine, "r9microgridops2")
    services_microgridops.dispatch_microgrid_dispatch_schedule(engine, "r9microgridops2", "boss")
    make_community_load_metering(engine, "r9microgridops3")
    services_microgridops.reconcile_community_load_metering(engine, "r9microgridops3", "boss")
    make_grid_resynchronisation_test(engine, "r9microgridops4")
    services_microgridops.synchronise_grid_resynchronisation_test(engine, "r9microgridops4", "boss")
    make_diesel_displacement_account(engine, "r9microgridops5")
    services_microgridops.certify_diesel_displacement_account(engine, "r9microgridops5", "boss")


def test_microgridops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_microgridops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "microgridops", "2027-12-31")
    assert book["islanding_tests"] == 1
    assert book["genset_kw_scheduled_total"] == 260
    assert book["households_metered_total"] == 1240
    assert book["resynchronisation_tests"] == 1
    assert book["diesel_litres_displaced_total"] == 18400


def test_microgridops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_microgridops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_island_load_over",
            "dispatched_genset_over_available",
            "reconciled_households_unmetered",
            "synchronised_resync_too_slow",
            "certified_diesel_over_baseline",
        ),
    )
    store.execute(
        "UPDATE islanding_test_record SET island_load_kw = 520 WHERE id = 'r9microgridops1'"
    )
    assert "passed_island_load_over" in failing_checks(store)


def test_microgridops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_islanding_test_record, "r9microgridops1", "islanding_test_record"
    )
    assert_duplicate(
        seeded_engine,
        make_microgrid_dispatch_schedule,
        "r9microgridops2",
        "microgrid_dispatch_schedule",
    )
    assert_duplicate(
        seeded_engine, make_community_load_metering, "r9microgridops3", "community_load_metering"
    )
    assert_duplicate(
        seeded_engine,
        make_grid_resynchronisation_test,
        "r9microgridops4",
        "grid_resynchronisation_test",
    )
    assert_duplicate(
        seeded_engine,
        make_diesel_displacement_account,
        "r9microgridops5",
        "diesel_displacement_account",
    )


def test_microgridops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "microgridops",
        (
            "islanding_test_record",
            "microgrid_dispatch_schedule",
            "community_load_metering",
            "grid_resynchronisation_test",
            "diesel_displacement_account",
        ),
        (
            "islanding_tests",
            "genset_kw_scheduled_total",
            "households_metered_total",
            "resynchronisation_tests",
            "diesel_litres_displaced_total",
        ),
    )
