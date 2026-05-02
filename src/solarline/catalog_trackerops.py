"""
Tracker operations: Tracker stow tests, drive checks and backtracking reviews keep rows
following the sun.
"""

from __future__ import annotations

from solarline import declarations

TRACKER_STOW_TEST = declarations.chain(
    "ops",
    name="tracker_stow_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:stow_seconds",
        "int:stow_limit_seconds",
        "day:tested_on",
        "text:wind_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "stow_seconds"),
    summary_fields=("site_id", "stow_seconds", "stow_limit_seconds", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

TRACKER_DRIVE_CHECK = declarations.chain(
    "engineering",
    name="tracker_drive_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:drives_checked",
        "int:drives_faulty",
        "day:checked_on",
        "bp:availability_bp",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "drives_checked"),
    summary_fields=("site_id", "drives_checked", "drives_faulty", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

BACKTRACKING_REVIEW = declarations.chain(
    "engineering",
    name="backtracking_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:shading_saved_bp",
        "bp:shading_target_bp",
        "day:reviewed_on",
        "int:rows",
    ),
    states=("draft", "accepted", "applied"),
    readonly_fields=("site_id", "shading_saved_bp"),
    summary_fields=("site_id", "shading_saved_bp", "shading_target_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

TRACKER_BATTERY_SWAP = declarations.chain(
    "ops",
    name="tracker_battery_swap",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:batteries_swapped",
        "int:batteries_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "batteries_swapped"),
    summary_fields=("site_id", "batteries_swapped", "batteries_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

TRACKER_ANGLE_AUDIT = declarations.chain(
    "engineering",
    name="tracker_angle_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:angle_error_mdeg",
        "int:angle_limit_mdeg",
        "day:audited_on",
        "text:tool_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "angle_error_mdeg"),
    summary_fields=("site_id", "angle_error_mdeg", "angle_limit_mdeg", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

ENTITIES = (
    TRACKER_STOW_TEST,
    TRACKER_DRIVE_CHECK,
    BACKTRACKING_REVIEW,
    TRACKER_BATTERY_SWAP,
    TRACKER_ANGLE_AUDIT,
)
