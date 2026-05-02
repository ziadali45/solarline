"""Flood operations book, checks and CLI assert outcomes."""

from solarline import reports, services_floodops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bund_inspection,
    make_culvert_clearance,
    make_drainage_check,
    make_flood_plan_review,
    make_water_level_sensor_check,
)


def _seed_floodops(engine: Engine) -> None:
    make_drainage_check(engine, "r9floodops1")
    services_floodops.verify_drainage_check(engine, "r9floodops1", "boss")
    make_bund_inspection(engine, "r9floodops2")
    services_floodops.pass_bund_inspection(engine, "r9floodops2", "boss")
    make_flood_plan_review(engine, "r9floodops3")
    services_floodops.accept_flood_plan_review(engine, "r9floodops3", "boss")
    make_culvert_clearance(engine, "r9floodops4")
    services_floodops.complete_culvert_clearance(engine, "r9floodops4", "boss")
    make_water_level_sensor_check(engine, "r9floodops5")
    services_floodops.verify_water_level_sensor_check(engine, "r9floodops5", "boss")


def test_floodops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_floodops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "floodops", "2027-12-31")
    assert book["channels_checked"] == 22
    assert book["bund_volume_l"] == 12000
    assert book["flood_plans"] == 1
    assert book["culvert_cost_cents"] == 290000
    assert book["sensors_checked"] == 16


def test_floodops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_floodops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_channel_blockage_over",
            "passed_bund_too_small",
            "accepted_flood_plan_incomplete",
            "completed_culvert_clearance_short",
            "verified_sensor_faults_over",
        ),
    )
    store.execute("UPDATE drainage_check SET channels_blocked = 30 WHERE id = 'r9floodops1'")
    assert "verified_channel_blockage_over" in failing_checks(store)


def test_floodops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_drainage_check, "r9floodops1", "drainage_check")
    assert_duplicate(seeded_engine, make_bund_inspection, "r9floodops2", "bund_inspection")
    assert_duplicate(seeded_engine, make_flood_plan_review, "r9floodops3", "flood_plan_review")
    assert_duplicate(seeded_engine, make_culvert_clearance, "r9floodops4", "culvert_clearance")
    assert_duplicate(
        seeded_engine, make_water_level_sensor_check, "r9floodops5", "water_level_sensor_check"
    )


def test_floodops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "floodops",
        (
            "drainage_check",
            "bund_inspection",
            "flood_plan_review",
            "culvert_clearance",
            "water_level_sensor_check",
        ),
        (
            "channels_checked",
            "bund_volume_l",
            "flood_plans",
            "culvert_cost_cents",
            "sensors_checked",
        ),
    )
