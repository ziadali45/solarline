"""Environmental compliance: habitat, biodiversity, noise, glare.

Planning consent for a solar farm carries ecology conditions:
habitat condition is surveyed, biodiversity actions are delivered
by a due day, and noise and glare at receptors are measured
against stated limits.  Sound levels are tenths of a decibel so
the comparison stays exact integer arithmetic.
"""

from __future__ import annotations

from solarline import declarations

HABITAT_SURVEY = declarations.seated(
    "engineering",
    name="habitat_survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("surveyed_on"),
        declarations.enum("habitat_kind", ("grassland", "woodland", "wetland", "hedgerow")),
        declarations.bp("condition_bp"),
        declarations.integer("species_count", minimum=0),
    ),
    states=("commissioned", "in_progress", "issued"),
    transitions={
        "commissioned": ("in_progress",),
        "in_progress": ("issued",),
        "issued": (),
    },
    readonly_fields=("site_id", "habitat_kind", "surveyed_on"),
    summary_fields=("site_id", "habitat_kind", "condition_bp", "species_count"),
)

BIODIVERSITY_ACTION = declarations.seated(
    "ops",
    name="biodiversity_action",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum(
            "action_kind",
            ("planting", "nesting_box", "pond", "hedge_restoration"),
        ),
        declarations.day("due_on"),
        declarations.integer("area_m2", minimum=0),
        declarations.day("completed_on", required=False),
    ),
    states=("planned", "in_progress", "completed", "overdue"),
    transitions={
        "planned": ("in_progress", "overdue"),
        "in_progress": ("completed", "overdue"),
        "overdue": ("in_progress",),
        "completed": (),
    },
    readonly_fields=("site_id", "action_kind", "due_on"),
    summary_fields=("site_id", "action_kind", "due_on", "area_m2"),
)

NOISE_ASSESSMENT = declarations.seated(
    "engineering",
    name="noise_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.text("receptor"),
        declarations.integer("measured_db_x10", minimum=0),
        declarations.integer("limit_db_x10", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("commissioned", "reported"),
    transitions={
        "commissioned": ("reported",),
        "reported": (),
    },
    readonly_fields=("site_id", "assessed_on", "receptor"),
    summary_fields=("site_id", "receptor", "measured_db_x10", "verdict"),
)

GLARE_ASSESSMENT = declarations.seated(
    "engineering",
    name="glare_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.enum("receptor_kind", ("road", "aviation", "residential")),
        declarations.integer("minutes_per_year", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("commissioned", "reported"),
    transitions={
        "commissioned": ("reported",),
        "reported": (),
    },
    readonly_fields=("site_id", "assessed_on", "receptor_kind"),
    summary_fields=("site_id", "receptor_kind", "minutes_per_year", "verdict"),
)

ENTITIES = (HABITAT_SURVEY, BIODIVERSITY_ACTION, NOISE_ASSESSMENT, GLARE_ASSESSMENT)
