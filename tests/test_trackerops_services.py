"""Tracker operations workflow gates assert outcomes."""

from solarline import services_trackerops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_backtracking_review,
    make_tracker_angle_audit,
    make_tracker_battery_swap,
    make_tracker_drive_check,
    make_tracker_stow_test,
)


def test_pass_tracker_stow_test_gate(seeded_engine: Engine) -> None:
    make_tracker_stow_test(seeded_engine, "r9trackerops1bad", stow_seconds="420")
    with assert_refusal("stow_too_slow"):
        services_trackerops.pass_tracker_stow_test(seeded_engine, "r9trackerops1bad", "boss")
    make_tracker_stow_test(seeded_engine, "r9trackerops1", tested_on="2027-08-19")
    done = services_trackerops.pass_tracker_stow_test(seeded_engine, "r9trackerops1", "boss")
    assert done["state"] == "passed"


def test_verify_tracker_drive_check_gate(seeded_engine: Engine) -> None:
    make_tracker_drive_check(seeded_engine, "r9trackerops2bad", drives_faulty="120")
    with assert_refusal("faulty_drives_over_checked"):
        services_trackerops.verify_tracker_drive_check(seeded_engine, "r9trackerops2bad", "boss")
    make_tracker_drive_check(seeded_engine, "r9trackerops2", checked_on="2027-08-20")
    done = services_trackerops.verify_tracker_drive_check(seeded_engine, "r9trackerops2", "boss")
    assert done["state"] == "verified"


def test_accept_backtracking_review_gate(seeded_engine: Engine) -> None:
    make_backtracking_review(seeded_engine, "r9trackerops3bad", shading_saved_bp="600")
    with assert_refusal("backtracking_below_target"):
        services_trackerops.accept_backtracking_review(seeded_engine, "r9trackerops3bad", "boss")
    make_backtracking_review(seeded_engine, "r9trackerops3", reviewed_on="2027-08-21")
    done = services_trackerops.accept_backtracking_review(seeded_engine, "r9trackerops3", "boss")
    assert done["state"] == "accepted"


def test_complete_tracker_battery_swap_gate(seeded_engine: Engine) -> None:
    make_tracker_battery_swap(seeded_engine, "r9trackerops4bad", batteries_swapped="9")
    with assert_refusal("battery_swap_incomplete"):
        services_trackerops.complete_tracker_battery_swap(seeded_engine, "r9trackerops4bad", "boss")
    make_tracker_battery_swap(seeded_engine, "r9trackerops4", due_on="2027-09-25")
    done = services_trackerops.complete_tracker_battery_swap(seeded_engine, "r9trackerops4", "boss")
    assert done["state"] == "completed"


def test_pass_tracker_angle_audit_gate(seeded_engine: Engine) -> None:
    make_tracker_angle_audit(seeded_engine, "r9trackerops5bad", angle_error_mdeg="1500")
    with assert_refusal("angle_error_over_limit"):
        services_trackerops.pass_tracker_angle_audit(seeded_engine, "r9trackerops5bad", "boss")
    make_tracker_angle_audit(seeded_engine, "r9trackerops5", audited_on="2027-08-22")
    done = services_trackerops.pass_tracker_angle_audit(seeded_engine, "r9trackerops5", "boss")
    assert done["state"] == "passed"
