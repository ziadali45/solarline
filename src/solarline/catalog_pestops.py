"""
Pest operations: Bird deterrence, nesting checks and rodent control keep arrays
undisturbed.
"""

from __future__ import annotations

from solarline import declarations

BIRD_DETERRENT_INSTALL = declarations.site_chain(
    "ops",
    "bird_deterrent_install",
    ("int:units_installed", "int:units_planned", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

NESTING_SURVEY = declarations.site_chain(
    "engineering",
    "nesting_survey",
    ("int:nests_found", "int:nests_allowed", "day:surveyed_on", "text:ecologist"),
    ("booked", "reviewed", "closed"),
)

RODENT_CONTROL_VISIT = declarations.site_chain(
    "ops",
    "rodent_control_visit",
    ("int:stations_checked", "int:stations_total", "day:visited_on", "int:activity_signs"),
    ("scheduled", "completed", "closed"),
)

CABLE_GNAW_INSPECTION = declarations.site_chain(
    "ops",
    "cable_gnaw_inspection",
    ("int:cables_checked", "int:cables_damaged", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

PEST_TREATMENT_RECORD = declarations.site_chain(
    "ops",
    "pest_treatment_record",
    ("int:areas_treated", "int:areas_required", "day:due_on", "cents:cost_cents"),
    ("open", "verified", "closed"),
)

ENTITIES = (
    BIRD_DETERRENT_INSTALL,
    NESTING_SURVEY,
    RODENT_CONTROL_VISIT,
    CABLE_GNAW_INSPECTION,
    PEST_TREATMENT_RECORD,
)
