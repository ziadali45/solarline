"""Surveys and yield estimates: what a site can actually produce."""

from __future__ import annotations

from solarline import declarations

SURVEY = declarations.seated_linear(
    "engineering",
    name="survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("surveyor_id", "staff"),
        declarations.day("surveyed_on"),
        declarations.integer("roof_pitch_deg", minimum=0, maximum=90),
        declarations.integer("azimuth_deg", minimum=0, maximum=359),
        declarations.bp("shading_loss_bp"),
        declarations.enum("structure", ("sound", "reinforce", "unsuitable")),
        declarations.text("notes", required=False),
    ),
    states=("draft", "complete", "approved", "superseded"),
    readonly_fields=("site_id",),
    summary_fields=("site_id", "structure"),
)

YIELD_ESTIMATE = declarations.seated_linear(
    "engineering",
    name="yield_estimate",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("survey_id", "survey"),
        declarations.integer("capacity_w", minimum=1),
        declarations.integer("specific_yield_wh_per_w", minimum=1),
        declarations.bp("system_loss_bp"),
        declarations.integer("annual_yield_wh", minimum=0),
        declarations.bp("confidence_bp"),
    ),
    states=("draft", "issued", "accepted", "superseded"),
    readonly_fields=("site_id", "survey_id"),
    summary_fields=("site_id", "capacity_w", "annual_yield_wh"),
)


ENTITIES = (
    SURVEY,
    YIELD_ESTIMATE,
)
