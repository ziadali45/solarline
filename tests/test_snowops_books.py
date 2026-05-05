"""Snow operations book, checks and CLI assert outcomes."""

from solarline import reports, services_snowops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_ice_dam_inspection,
    make_meltwater_drainage_check,
    make_snow_clearing_round,
    make_snow_load_review_record,
    make_winter_yield_review,
)


def _seed_snowops(engine: Engine) -> None:
    make_snow_load_review_record(engine, "r10snowops1")
    services_snowops.accept_snow_load_review_record(engine, "r10snowops1", "boss")
    make_snow_clearing_round(engine, "r10snowops2")
    services_snowops.complete_snow_clearing_round(engine, "r10snowops2", "boss")
    make_ice_dam_inspection(engine, "r10snowops3")
    services_snowops.pass_ice_dam_inspection(engine, "r10snowops3", "boss")
    make_meltwater_drainage_check(engine, "r10snowops4")
    services_snowops.verify_meltwater_drainage_check(engine, "r10snowops4", "boss")
    make_winter_yield_review(engine, "r10snowops5")
    services_snowops.accept_winter_yield_review(engine, "r10snowops5", "boss")


def test_snowops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_snowops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "snowops", "2027-12-31")
    assert book["snow_load_kg_m2"] == 42
    assert book["snow_clearing_cost_cents"] == 320000
    assert book["ice_dams_found"] == 1
    assert book["meltwater_channels_clear"] == 18
    assert book["winter_yield_bp"] == 7100


def test_snowops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_snowops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_snow_load_over",
            "completed_snow_clearing_short",
            "passed_ice_dams_over",
            "verified_meltwater_blocked",
            "accepted_winter_yield_low",
        ),
    )
    store.execute("UPDATE snow_load_review_record SET load_kg_m2 = 88 WHERE id = 'r10snowops1'")
    assert "accepted_snow_load_over" in failing_checks(store)


def test_snowops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_snow_load_review_record, "r10snowops1", "snow_load_review_record"
    )
    assert_duplicate(seeded_engine, make_snow_clearing_round, "r10snowops2", "snow_clearing_round")
    assert_duplicate(seeded_engine, make_ice_dam_inspection, "r10snowops3", "ice_dam_inspection")
    assert_duplicate(
        seeded_engine, make_meltwater_drainage_check, "r10snowops4", "meltwater_drainage_check"
    )
    assert_duplicate(seeded_engine, make_winter_yield_review, "r10snowops5", "winter_yield_review")


def test_snowops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "snowops",
        (
            "snow_load_review_record",
            "snow_clearing_round",
            "ice_dam_inspection",
            "meltwater_drainage_check",
            "winter_yield_review",
        ),
        (
            "snow_load_kg_m2",
            "snow_clearing_cost_cents",
            "ice_dams_found",
            "meltwater_channels_clear",
            "winter_yield_bp",
        ),
    )
