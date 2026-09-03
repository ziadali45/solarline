"""
Thermal operations: Thermal scans, cooling checks and heat derating keep hot spots found
early.
"""

from __future__ import annotations

from solarline import declarations

THERMAL_SCAN = declarations.site_chain(
    "engineering",
    "thermal_scan",
    ("int:hotspots", "int:hotspot_limit", "day:scanned_on", "text:camera_ref"),
    ("booked", "reviewed", "closed"),
)

COOLING_CHECK = declarations.site_chain(
    "ops",
    "cooling_check",
    ("int:airflow_bp", "int:minimum_airflow_bp", "day:checked_on", "text:method"),
    ("scheduled", "verified", "closed"),
)

HEAT_DERATING_REVIEW = declarations.site_chain(
    "engineering",
    "heat_derating_review",
    ("bp:derating_bp", "bp:derating_limit_bp", "day:reviewed_on", "int:ambient_c"),
    ("draft", "accepted", "applied"),
)

JUNCTION_BOX_INSPECTION = declarations.site_chain(
    "ops",
    "junction_box_inspection",
    ("int:boxes_checked", "int:boxes_failed", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

THERMAL_REMEDIATION = declarations.site_chain(
    "ops",
    "thermal_remediation",
    ("int:actions_done", "int:actions_required", "day:due_on", "cents:cost_cents"),
    ("open", "verified", "closed"),
)

ENTITIES = (
    THERMAL_SCAN,
    COOLING_CHECK,
    HEAT_DERATING_REVIEW,
    JUNCTION_BOX_INSPECTION,
    THERMAL_REMEDIATION,
)
