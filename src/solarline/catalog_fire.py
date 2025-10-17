"""
Fire safety: DC arcs and hot batteries are the fire load: assessments, isolators,
runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import declarations

FIRE_RISK_ASSESSMENT = declarations.chain(
    "engineering",
    name="fire_risk_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:assessed_on",
        "enum:risk:low|medium|high",
        "int:open_actions",
        "day:review_due_on",
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "assessed_on"),
    summary_fields=("site_id", "assessed_on", "risk", "open_actions"),
    unique_fields=("site_id", "assessed_on"),
)

DC_ISOLATOR_INSPECTION = declarations.chain(
    "ops",
    name="dc_isolator_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:isolator_ref",
        "day:inspected_on",
        "int:contact_resistance_milliohm",
        "int:limit_milliohm",
        "day:next_due_on",
    ),
    states=("scheduled", "inspected", "passed", "failed"),
    readonly_fields=("site_id", "isolator_ref"),
    summary_fields=("site_id", "isolator_ref", "inspected_on", "contact_resistance_milliohm"),
    unique_fields=("site_id", "isolator_ref"),
)

THERMAL_RUNAWAY_PLAN = declarations.chain(
    "engineering",
    name="thermal_runaway_plan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:battery_kwh",
        "int:separation_m",
        "int:required_separation_m",
        "text:suppression",
    ),
    states=("draft", "approved", "superseded"),
    readonly_fields=("site_id", "battery_kwh"),
    summary_fields=("site_id", "battery_kwh", "separation_m", "required_separation_m"),
    unique_fields=("site_id", "battery_kwh"),
)

FIRE_BREAK_INSPECTION = declarations.chain(
    "ops",
    name="fire_break_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:inspected_on",
        "int:width_m",
        "int:required_width_m",
        "int:obstruction_count",
        "day:next_due_on",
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
