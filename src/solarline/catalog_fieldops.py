"""Field operations: module cleaning visits and vegetation surveys.

Cleaning and vegetation work restore yield lost to soiling and
shading; both are recorded against a site with before/after measures
so the recovered energy can be priced against the visit cost.
"""

from __future__ import annotations

from solarline import declarations

CLEANING_VISIT = declarations.seated(
    "ops",
    name="cleaning_visit",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("crew_id", "crew", required=False),
        declarations.day("scheduled_on"),
        declarations.day("completed_on", required=False),
        declarations.enum("method", ("water", "dry", "robotic")),
        declarations.integer("water_litres", minimum=0),
        declarations.integer("soiling_before_bp", minimum=0, maximum=10000),
        declarations.integer("soiling_after_bp", minimum=0, maximum=10000, required=False),
        declarations.cents("cost_cents"),
    ),
    states=("scheduled", "in_progress", "completed", "verified", "cancelled"),
    transitions={
        "scheduled": ("in_progress", "cancelled"),
        "in_progress": ("completed", "cancelled"),
        "completed": ("verified",),
        "verified": (),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "scheduled_on", "method", "cost_cents"),
)

VEGETATION_SURVEY = declarations.Entity(
    name="vegetation_survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("surveyor_id", "staff"),
        declarations.day("surveyed_on"),
        declarations.integer("max_height_mm", minimum=0),
        declarations.integer("shading_loss_bp", minimum=0, maximum=10000),
        declarations.enum("action", ("none", "monitor", "trim", "remove")),
        declarations.day("next_survey_on"),
    ),
    states=("draft", "issued", "action_open", "closed", "cancelled"),
    transitions={
        "draft": ("issued", "cancelled"),
        "issued": ("action_open", "closed"),
        "action_open": ("closed",),
        "closed": (),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "surveyed_on", "action", "shading_loss_bp"),
)

ENTITIES = (CLEANING_VISIT, VEGETATION_SURVEY)
