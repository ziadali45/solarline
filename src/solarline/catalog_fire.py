"""
Fire safety: DC arcs and hot batteries are the fire load: assessments, isolators,
runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import declarations

FIRE_RISK_ASSESSMENT = declarations.chain(
    "engineering",
    name="fire_risk_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.enum("risk", ("low", "medium", "high")),
        declarations.integer("open_actions", minimum=0),
        declarations.day("review_due_on"),
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "assessed_on"),
    summary_fields=("site_id", "assessed_on", "risk", "open_actions"),
    unique_fields=("site_id", "assessed_on"),
)

DC_ISOLATOR_INSPECTION = declarations.chain(
    "ops",
    name="dc_isolator_inspection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("isolator_ref"),
        declarations.day("inspected_on"),
        declarations.integer("contact_resistance_milliohm", minimum=0),
        declarations.integer("limit_milliohm", minimum=0),
        declarations.day("next_due_on"),
    ),
    states=("scheduled", "inspected", "passed", "failed"),
    readonly_fields=("site_id", "isolator_ref"),
    summary_fields=("site_id", "isolator_ref", "inspected_on", "contact_resistance_milliohm"),
    unique_fields=("site_id", "isolator_ref"),
)

THERMAL_RUNAWAY_PLAN = declarations.chain(
    "engineering",
    name="thermal_runaway_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("battery_kwh", minimum=0),
        declarations.integer("separation_m", minimum=0),
        declarations.integer("required_separation_m", minimum=0),
        declarations.text("suppression"),
    ),
    states=("draft", "approved", "superseded"),
    readonly_fields=("site_id", "battery_kwh"),
    summary_fields=("site_id", "battery_kwh", "separation_m", "required_separation_m"),
    unique_fields=("site_id", "battery_kwh"),
)

FIRE_BREAK_INSPECTION = declarations.chain(
    "ops",
    name="fire_break_inspection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("inspected_on"),
        declarations.integer("width_m", minimum=0),
        declarations.integer("required_width_m", minimum=0),
        declarations.integer("obstruction_count", minimum=0),
        declarations.day("next_due_on"),
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "width_m", "required_width_m"),
    unique_fields=("site_id", "inspected_on"),
)

ENTITIES = (
    FIRE_RISK_ASSESSMENT,
    DC_ISOLATOR_INSPECTION,
    THERMAL_RUNAWAY_PLAN,
    FIRE_BREAK_INSPECTION,
)
