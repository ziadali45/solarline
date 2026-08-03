"""
Cable operations: Cable insulation tests, trench inspections and joint records keep
circuits proven.
"""

from __future__ import annotations

from solarline import declarations

INSULATION_TEST = declarations.site_chain(
    "engineering",
    "insulation_test",
    ("int:resistance_mohm", "int:minimum_mohm", "day:tested_on", "text:circuit_ref"),
    ("booked", "passed", "closed"),
)

TRENCH_INSPECTION = declarations.site_chain(
    "ops",
    "trench_inspection",
    ("int:depth_mm", "int:minimum_depth_mm", "day:inspected_on", "text:route_ref"),
    ("planned", "verified", "backfilled"),
)

CABLE_JOINT_RECORD = declarations.site_chain(
    "engineering",
    "cable_joint_record",
    ("int:joints_made", "int:joints_tested", "day:jointed_on", "text:jointer"),
    ("recorded", "verified", "closed"),
)

CABLE_ROUTE_SURVEY = declarations.site_chain(
    "engineering",
    "cable_route_survey",
    ("int:length_m", "int:planned_length_m", "day:surveyed_on", "bp:deviation_bp"),
    ("draft", "accepted", "filed"),
)

CABLE_REPLACEMENT = declarations.site_chain(
    "ops",
    "cable_replacement",
    ("int:metres_replaced", "int:metres_required", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    INSULATION_TEST,
    TRENCH_INSPECTION,
    CABLE_JOINT_RECORD,
    CABLE_ROUTE_SURVEY,
    CABLE_REPLACEMENT,
)
