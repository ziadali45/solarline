"""
Cable operations: Cable insulation tests, trench inspections and joint records keep
circuits proven.
"""

from __future__ import annotations

from solarline import declarations

INSULATION_TEST = declarations.chain(
    "engineering",
    name="insulation_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:resistance_mohm",
        "int:minimum_mohm",
        "day:tested_on",
        "text:circuit_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "resistance_mohm"),
    summary_fields=("site_id", "resistance_mohm", "minimum_mohm", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

TRENCH_INSPECTION = declarations.chain(
    "ops",
    name="trench_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:depth_mm",
        "int:minimum_depth_mm",
        "day:inspected_on",
        "text:route_ref",
    ),
    states=("planned", "verified", "backfilled"),
    readonly_fields=("site_id", "depth_mm"),
    summary_fields=("site_id", "depth_mm", "minimum_depth_mm", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

CABLE_JOINT_RECORD = declarations.chain(
    "engineering",
    name="cable_joint_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:joints_made",
        "int:joints_tested",
        "day:jointed_on",
        "text:jointer",
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "joints_made"),
    summary_fields=("site_id", "joints_made", "joints_tested", "jointed_on"),
    unique_fields=("site_id", "jointed_on"),
)

CABLE_ROUTE_SURVEY = declarations.chain(
    "engineering",
    name="cable_route_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:length_m",
        "int:planned_length_m",
        "day:surveyed_on",
        "bp:deviation_bp",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "length_m"),
    summary_fields=("site_id", "length_m", "planned_length_m", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

CABLE_REPLACEMENT = declarations.chain(
    "ops",
    name="cable_replacement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:metres_replaced",
        "int:metres_required",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "metres_replaced"),
    summary_fields=("site_id", "metres_replaced", "metres_required", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    INSULATION_TEST,
    TRENCH_INSPECTION,
    CABLE_JOINT_RECORD,
    CABLE_ROUTE_SURVEY,
    CABLE_REPLACEMENT,
)
