"""
Thermal operations: Thermal scans, cooling checks and heat derating keep hot spots found
early.
"""

from __future__ import annotations

from solarline import declarations

THERMAL_SCAN = declarations.chain(
    "engineering",
    name="thermal_scan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:hotspots",
        "int:hotspot_limit",
        "day:scanned_on",
        "text:camera_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "hotspots"),
    summary_fields=("site_id", "hotspots", "hotspot_limit", "scanned_on"),
    unique_fields=("site_id", "scanned_on"),
)

COOLING_CHECK = declarations.chain(
    "ops",
    name="cooling_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:airflow_bp",
        "int:minimum_airflow_bp",
        "day:checked_on",
        "text:method",
    ),
    states=("scheduled", "verified", "closed"),
    readonly_fields=("site_id", "airflow_bp"),
    summary_fields=("site_id", "airflow_bp", "minimum_airflow_bp", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

HEAT_DERATING_REVIEW = declarations.chain(
    "engineering",
    name="heat_derating_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:derating_bp",
        "bp:derating_limit_bp",
        "day:reviewed_on",
        "int:ambient_c",
    ),
    states=("draft", "accepted", "applied"),
    readonly_fields=("site_id", "derating_bp"),
    summary_fields=("site_id", "derating_bp", "derating_limit_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

JUNCTION_BOX_INSPECTION = declarations.chain(
    "ops",
    name="junction_box_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:boxes_checked",
        "int:boxes_failed",
        "day:inspected_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "boxes_checked"),
    summary_fields=("site_id", "boxes_checked", "boxes_failed", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

THERMAL_REMEDIATION = declarations.chain(
    "ops",
    name="thermal_remediation",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:actions_done",
        "int:actions_required",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "verified", "closed"),
    readonly_fields=("site_id", "actions_done"),
    summary_fields=("site_id", "actions_done", "actions_required", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    THERMAL_SCAN,
    COOLING_CHECK,
    HEAT_DERATING_REVIEW,
    JUNCTION_BOX_INSPECTION,
    THERMAL_REMEDIATION,
)
