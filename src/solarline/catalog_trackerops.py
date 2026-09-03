"""
Tracker operations: Tracker stow tests, drive checks and backtracking reviews keep rows
following the sun.
"""

from __future__ import annotations

from solarline import declarations

TRACKER_STOW_TEST = declarations.site_chain(
    "ops",
    "tracker_stow_test",
    ("int:stow_seconds", "int:stow_limit_seconds", "day:tested_on", "text:wind_ref"),
    ("scheduled", "passed", "closed"),
)

TRACKER_DRIVE_CHECK = declarations.site_chain(
    "engineering",
    "tracker_drive_check",
    ("int:drives_checked", "int:drives_faulty", "day:checked_on", "bp:availability_bp"),
    ("planned", "verified", "closed"),
)

BACKTRACKING_REVIEW = declarations.site_chain(
    "engineering",
    "backtracking_review",
    ("bp:shading_saved_bp", "bp:shading_target_bp", "day:reviewed_on", "int:rows"),
    ("draft", "accepted", "applied"),
)

TRACKER_BATTERY_SWAP = declarations.site_chain(
    "ops",
    "tracker_battery_swap",
    ("int:batteries_swapped", "int:batteries_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

TRACKER_ANGLE_AUDIT = declarations.site_chain(
    "engineering",
    "tracker_angle_audit",
    ("int:angle_error_mdeg", "int:angle_limit_mdeg", "day:audited_on", "text:tool_ref"),
    ("booked", "passed", "closed"),
)

ENTITIES = (
    TRACKER_STOW_TEST,
    TRACKER_DRIVE_CHECK,
    BACKTRACKING_REVIEW,
    TRACKER_BATTERY_SWAP,
    TRACKER_ANGLE_AUDIT,
)
