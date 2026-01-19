"""Tracker operations book, checks and CLI assert outcomes."""

from solarline import reports, services_trackerops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_backtracking_review,
    make_tracker_angle_audit,
    make_tracker_battery_swap,
    make_tracker_drive_check,
    make_tracker_stow_test,
)


def _seed_trackerops(engine: Engine) -> None:
    make_tracker_stow_test(engine, "r9trackerops1")
    services_trackerops.pass_tracker_stow_test(engine, "r9trackerops1", "boss")
    make_tracker_drive_check(engine, "r9trackerops2")
    services_trackerops.verify_tracker_drive_check(engine, "r9trackerops2", "boss")
    make_backtracking_review(engine, "r9trackerops3")
    services_trackerops.accept_backtracking_review(engine, "r9trackerops3", "boss")
    make_tracker_battery_swap(engine, "r9trackerops4")
    services_trackerops.complete_tracker_battery_swap(engine, "r9trackerops4", "boss")
    make_tracker_angle_audit(engine, "r9trackerops5")
    services_trackerops.pass_tracker_angle_audit(engine, "r9trackerops5", "boss")


def test_trackerops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_trackerops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "trackerops", "2027-12-31")
    assert book["stow_tests"] == 1
    assert book["drives_checked"] == 96
    assert book["shading_saved_bp"] == 1250
    assert book["battery_swap_cost_cents"] == 210000
    assert book["angle_audits"] == 1


def test_trackerops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_trackerops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_stow_too_slow",
            "verified_drive_faults_over",
            "accepted_backtracking_below",
            "completed_battery_swap_short",
            "passed_angle_error_over",
        ),
    )
    store.execute("UPDATE tracker_stow_test SET stow_seconds = 420 WHERE id = 'r9trackerops1'")
    assert "passed_stow_too_slow" in failing_checks(store)


def test_trackerops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_tracker_stow_test, "r9trackerops1", "tracker_stow_test")
    assert_duplicate(
        seeded_engine, make_tracker_drive_check, "r9trackerops2", "tracker_drive_check"
    )
    assert_duplicate(
        seeded_engine, make_backtracking_review, "r9trackerops3", "backtracking_review"
    )
    assert_duplicate(
        seeded_engine, make_tracker_battery_swap, "r9trackerops4", "tracker_battery_swap"
    )
    assert_duplicate(
        seeded_engine, make_tracker_angle_audit, "r9trackerops5", "tracker_angle_audit"
    )


def test_trackerops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "trackerops",
        (
            "tracker_stow_test",
            "tracker_drive_check",
            "backtracking_review",
            "tracker_battery_swap",
            "tracker_angle_audit",
        ),
        (
            "stow_tests",
            "drives_checked",
            "shading_saved_bp",
            "battery_swap_cost_cents",
            "angle_audits",
        ),
    )
