"""Mounting hardware book, checks and CLI assert outcomes."""

from solarline import reports, services_mounting
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_ballast_block,
    make_clamp_record,
    make_mounting_rail,
    make_tracker_drive,
)


def _seed_mounting(engine: Engine) -> None:
    make_mounting_rail(engine, "r8mounting1")
    engine.transition("mounting_rail", "r8mounting1", "installed", "boss")
    services_mounting.inspect_mounting_rail(engine, "r8mounting1", "boss")
    make_clamp_record(engine, "r8mounting2")
    engine.transition("clamp_record", "r8mounting2", "torqued", "boss")
    services_mounting.verify_clamp_torque(engine, "r8mounting2", "boss")
    make_ballast_block(engine, "r8mounting3")
    engine.transition("ballast_block", "r8mounting3", "checked", "boss")
    services_mounting.accept_ballast(engine, "r8mounting3", "boss")
    make_tracker_drive(engine, "r8mounting4")
    engine.transition("tracker_drive", "r8mounting4", "commissioned", "boss")
    services_mounting.activate_tracker_drive(engine, "r8mounting4", "boss")


def test_mounting_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_mounting(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "mounting", "2027-12-31")
    assert book["rails_inspected"] == 1
    assert book["clamps_verified"] == 96
    assert book["ballast_blocks_accepted"] == 64
    assert book["tracker_drives_active"] == 1


def test_mounting_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_mounting(seeded_engine)
    assert_checks_clean(
        store,
        (
            "inspected_rail_span_over",
            "verified_clamp_torque_low",
            "accepted_ballast_light",
            "active_tracker_overloaded",
        ),
    )
    store.execute("UPDATE mounting_rail SET span_mm = 2000 WHERE id = 'r8mounting1'")
    assert "inspected_rail_span_over" in failing_checks(store)


def test_mounting_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_mounting_rail, "r8mounting1", "mounting_rail")
    assert_duplicate(seeded_engine, make_clamp_record, "r8mounting2", "clamp_record")
    assert_duplicate(seeded_engine, make_ballast_block, "r8mounting3", "ballast_block")
    assert_duplicate(seeded_engine, make_tracker_drive, "r8mounting4", "tracker_drive")


def test_mounting_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "mounting",
        ("mounting_rail", "clamp_record", "ballast_block", "tracker_drive"),
        ("rails_inspected", "clamps_verified", "ballast_blocks_accepted", "tracker_drives_active"),
    )
