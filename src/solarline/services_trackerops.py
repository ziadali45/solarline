"""
Tracker operations workflows: Tracker stow tests, drive checks and backtracking reviews
keep rows following the sun.
"""

from __future__ import annotations

from solarline import workflow

pass_tracker_stow_test = workflow.gate(
    "ops.manage",
    "tracker_stow_test",
    "scheduled",
    "passed",
    lambda row: int(row["stow_seconds"]) > int(row["stow_limit_seconds"]),
    "stow_too_slow",
    "tracker stow slower than the limit",
)

verify_tracker_drive_check = workflow.gate(
    "engineering.manage",
    "tracker_drive_check",
    "planned",
    "verified",
    lambda row: int(row["drives_faulty"]) > int(row["drives_checked"]),
    "faulty_drives_over_checked",
    "faulty drives above drives checked",
)

accept_backtracking_review = workflow.gate(
    "engineering.manage",
    "backtracking_review",
    "draft",
    "accepted",
    lambda row: int(row["shading_saved_bp"]) < int(row["shading_target_bp"]),
    "backtracking_below_target",
    "backtracking shading saved below target",
)

complete_tracker_battery_swap = workflow.gate(
    "ops.manage",
    "tracker_battery_swap",
    "open",
    "completed",
    lambda row: int(row["batteries_swapped"]) < int(row["batteries_due"]),
    "battery_swap_incomplete",
    "tracker batteries swapped below those due",
)

pass_tracker_angle_audit = workflow.gate(
    "engineering.manage",
    "tracker_angle_audit",
    "booked",
    "passed",
    lambda row: int(row["angle_error_mdeg"]) > int(row["angle_limit_mdeg"]),
    "angle_error_over_limit",
    "tracker angle error above the limit",
)
