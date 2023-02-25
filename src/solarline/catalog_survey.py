"""Surveys and yield estimates: what a site can actually produce."""

from __future__ import annotations

from solarline.declarations import seated, seated_linear, bp, day, enum, integer, linear, ref, text
from solarline.engine import Catalog

SURVEY = seated_linear("engineering", 
    name="survey",
    fields=(
        ref("site_id", "site"),
        ref("surveyor_id", "staff"),
        day("surveyed_on"),
        integer("roof_pitch_deg", minimum=0, maximum=90),
        integer("azimuth_deg", minimum=0, maximum=359),
        bp("shading_loss_bp"),
        enum("structure", ("sound", "reinforce", "unsuitable")),
        text("notes", required=False),
    ),
    states=("draft", "complete", "approved", "superseded"),
    readonly_fields=("site_id",),
    summary_fields=("site_id", "structure"),
)

YIELD_ESTIMATE = seated_linear("engineering", 
    name="yield_estimate",
    fields=(
        ref("site_id", "site"),
        ref("survey_id", "survey"),
        integer("capacity_w", minimum=1),
        integer("specific_yield_wh_per_w", minimum=1),
        bp("system_loss_bp"),
        integer("annual_yield_wh", minimum=0),
        bp("confidence_bp"),
    ),
    states=("draft", "issued", "accepted", "superseded"),
    readonly_fields=("site_id", "survey_id"),
    summary_fields=("site_id", "capacity_w", "annual_yield_wh"),
)


def register(catalog: Catalog) -> None:
    catalog.register(SURVEY)
    catalog.register(YIELD_ESTIMATE)
