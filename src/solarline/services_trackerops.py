"""Tracker operations workflows: Tracker stow tests, drive checks and backtracking reviews
keep rows following the sun."""

from __future__ import annotations

from solarline import workflow

pass_tracker_stow_test = workflow.field_gate(
    "ops.manage tracker_stow_test scheduled passed stow_seconds > "
    "stow_limit_seconds stow_too_slow|tracker stow slower than the limit"
)

verify_tracker_drive_check = workflow.field_gate(
    "engineering.manage tracker_drive_check planned verified drives_faulty > "
    "drives_checked faulty_drives_over_checked|faulty drives above drives "
    "checked"
)

accept_backtracking_review = workflow.field_gate(
    "engineering.manage backtracking_review draft accepted shading_saved_bp < "
    "shading_target_bp backtracking_below_target|backtracking shading saved "
    "below target"
)

complete_tracker_battery_swap = workflow.field_gate(
    "ops.manage tracker_battery_swap open completed batteries_swapped < "
    "batteries_due battery_swap_incomplete|tracker batteries swapped below those "
    "due"
)

pass_tracker_angle_audit = workflow.field_gate(
    "engineering.manage tracker_angle_audit booked passed angle_error_mdeg > "
    "angle_limit_mdeg angle_error_over_limit|tracker angle error above the limit"
)
