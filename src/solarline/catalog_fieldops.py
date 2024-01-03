"""Field operations: module cleaning visits and vegetation surveys.

Cleaning and vegetation work restore yield lost to soiling and
shading; both are recorded against a site with before/after measures
so the recovered energy can be priced against the visit cost.
"""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, integer, ref, seated

CLEANING_VISIT = seated(
    "ops",
    name="cleaning_visit",
    fields=(
        ref("site_id", "site"),
        ref("crew_id", "crew", required=False),
        day("scheduled_on"),
        day("completed_on", required=False),
        enum("method", ("water", "dry", "robotic")),
        integer("water_litres", minimum=0),
        integer("soiling_before_bp", minimum=0, maximum=10000),
        integer("soiling_after_bp", minimum=0, maximum=10000, required=False),
        cents("cost_cents"),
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

VEGETATION_SURVEY = Entity(
    name="vegetation_survey",
    fields=(
        ref("site_id", "site"),
        ref("surveyor_id", "staff"),
        day("surveyed_on"),
        integer("max_height_mm", minimum=0),
        integer("shading_loss_bp", minimum=0, maximum=10000),
        enum("action", ("none", "monitor", "trim", "remove")),
        day("next_survey_on"),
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
