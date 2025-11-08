"""Land operations book, checks and CLI assert outcomes."""

from solarline import reports, services_landops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_access_track_inspection,
    make_drainage_ditch_clearance,
    make_fence_inspection,
    make_grazing_agreement,
)


def _seed_landops(engine: Engine) -> None:
    make_access_track_inspection(engine, "r8landops1")
    engine.transition("access_track_inspection", "r8landops1", "inspected", "boss")
    services_landops.close_track_inspection(engine, "r8landops1", "boss")
    make_drainage_ditch_clearance(engine, "r8landops2")
    engine.transition("drainage_ditch_clearance", "r8landops2", "cleared", "boss")
    services_landops.verify_ditch_clearance(engine, "r8landops2", "boss")
    make_fence_inspection(engine, "r8landops3")
    engine.transition("fence_inspection", "r8landops3", "inspected", "boss")
    services_landops.close_fence_inspection(engine, "r8landops3", "boss")
    make_grazing_agreement(engine, "r8landops4")
    services_landops.activate_grazing(engine, "r8landops4", "boss")


def test_landops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_landops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "landops", "2027-12-31")
    assert book["track_inspections_closed"] == 1
    assert book["ditch_metres_verified"] == 850
    assert book["fence_inspections_closed"] == 1
    assert book["sheep_grazing"] == 240


def test_landops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_landops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "closed_track_pass_over_limit",
            "verified_ditch_short",
            "closed_fence_intact_breached",
            "active_grazing_over_max",
        ),
    )
    store.execute("UPDATE access_track_inspection SET rut_depth_mm = 120 WHERE id = 'r8landops1'")
    assert "closed_track_pass_over_limit" in failing_checks(store)


def test_landops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_access_track_inspection, "r8landops1", "access_track_inspection"
    )
    assert_duplicate(
        seeded_engine, make_drainage_ditch_clearance, "r8landops2", "drainage_ditch_clearance"
    )
    assert_duplicate(seeded_engine, make_fence_inspection, "r8landops3", "fence_inspection")
    assert_duplicate(seeded_engine, make_grazing_agreement, "r8landops4", "grazing_agreement")


def test_landops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "landops",
        (
            "access_track_inspection",
            "drainage_ditch_clearance",
            "fence_inspection",
            "grazing_agreement",
        ),
        (
            "track_inspections_closed",
            "ditch_metres_verified",
            "fence_inspections_closed",
            "sheep_grazing",
        ),
    )
