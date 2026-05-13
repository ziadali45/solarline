"""
Pest operations: Bird deterrence, nesting checks and rodent control keep arrays
undisturbed.
"""

from __future__ import annotations

from solarline import declarations

BIRD_DETERRENT_INSTALL = declarations.chain(
    "ops",
    name="bird_deterrent_install",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:units_installed",
        "int:units_planned",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "units_installed"),
    summary_fields=("site_id", "units_installed", "units_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
)

NESTING_SURVEY = declarations.chain(
    "engineering",
    name="nesting_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:nests_found",
        "int:nests_allowed",
        "day:surveyed_on",
        "text:ecologist",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "nests_found"),
    summary_fields=("site_id", "nests_found", "nests_allowed", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

RODENT_CONTROL_VISIT = declarations.chain(
    "ops",
    name="rodent_control_visit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:stations_checked",
        "int:stations_total",
        "day:visited_on",
        "int:activity_signs",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "stations_checked"),
    summary_fields=("site_id", "stations_checked", "stations_total", "visited_on"),
    unique_fields=("site_id", "visited_on"),
)

CABLE_GNAW_INSPECTION = declarations.chain(
    "ops",
    name="cable_gnaw_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cables_checked",
        "int:cables_damaged",
        "day:inspected_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "cables_checked"),
    summary_fields=("site_id", "cables_checked", "cables_damaged", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

PEST_TREATMENT_RECORD = declarations.chain(
    "ops",
    name="pest_treatment_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:areas_treated",
        "int:areas_required",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "verified", "closed"),
    readonly_fields=("site_id", "areas_treated"),
    summary_fields=("site_id", "areas_treated", "areas_required", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    BIRD_DETERRENT_INSTALL,
    NESTING_SURVEY,
    RODENT_CONTROL_VISIT,
    CABLE_GNAW_INSPECTION,
    PEST_TREATMENT_RECORD,
)
