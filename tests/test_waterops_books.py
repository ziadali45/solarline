"""Water operations book, checks and CLI assert outcomes."""

from solarline import reports, services_waterops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_borehole_abstraction,
    make_runoff_sample,
    make_wash_water_record,
    make_water_tank_level,
)


def _seed_waterops(engine: Engine) -> None:
    make_wash_water_record(engine, "r8waterops1")
    services_waterops.verify_wash_water(engine, "r8waterops1", "boss")
    make_borehole_abstraction(engine, "r8waterops2")
    services_waterops.report_abstraction(engine, "r8waterops2", "boss")
    make_runoff_sample(engine, "r8waterops3")
    engine.transition("runoff_sample", "r8waterops3", "analysed", "boss")
    services_waterops.report_runoff_sample(engine, "r8waterops3", "boss")
    make_water_tank_level(engine, "r8waterops4")
    services_waterops.review_tank_level(engine, "r8waterops4", "boss")


def test_waterops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_waterops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "waterops", "2027-12-31")
    assert book["wash_litres_verified"] == 4200
    assert book["abstraction_m3"] == 86
    assert book["runoff_samples_reported"] == 1
    assert book["tank_levels_reviewed"] == 1


def test_waterops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_waterops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_wash_over",
            "reported_abstraction_over",
            "reported_runoff_pass_over",
            "reviewed_tank_low",
        ),
    )
    store.execute("UPDATE wash_water_record SET litres = 6400 WHERE id = 'r8waterops1'")
    assert "verified_wash_over" in failing_checks(store)


def test_waterops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_wash_water_record, "r8waterops1", "wash_water_record")
    assert_duplicate(
        seeded_engine, make_borehole_abstraction, "r8waterops2", "borehole_abstraction"
    )
    assert_duplicate(seeded_engine, make_runoff_sample, "r8waterops3", "runoff_sample")
    assert_duplicate(seeded_engine, make_water_tank_level, "r8waterops4", "water_tank_level")


def test_waterops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "waterops",
        ("wash_water_record", "borehole_abstraction", "runoff_sample", "water_tank_level"),
        (
            "wash_litres_verified",
            "abstraction_m3",
            "runoff_samples_reported",
            "tank_levels_reviewed",
        ),
    )
