"""Drone inspection: flights, thermography, defects, imagery.

Aerial thermography finds hot spots string testing misses.  Every
flight names its pilot and airframe, surveys state coverage, and
defect findings carry severity so imagery delivery can be checked
against what was actually flown.
"""

from __future__ import annotations

from solarline import declarations

DRONE_FLIGHT = declarations.seated(
    "ops",
    name="drone_flight",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("pilot"),
        declarations.text("airframe_serial"),
        declarations.day("flown_on"),
        declarations.integer("duration_minutes", minimum=0),
        declarations.integer("wind_ms_x10", minimum=0),
    ),
    states=("planned", "flown", "aborted"),
    transitions={
        "planned": ("flown", "aborted"),
        "flown": (),
        "aborted": (),
    },
    readonly_fields=("site_id", "pilot", "flown_on"),
    summary_fields=("site_id", "pilot", "flown_on", "duration_minutes"),
)

THERMOGRAPHY_SURVEY = declarations.seated(
    "engineering",
    name="thermography_survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("flight_id", "drone_flight"),
        declarations.day("surveyed_on"),
        declarations.bp("coverage_bp"),
        declarations.integer("modules_scanned", minimum=0),
        declarations.integer("hot_spots", minimum=0),
    ),
    states=("commissioned", "captured", "analysed", "delivered"),
    transitions={
        "commissioned": ("captured",),
        "captured": ("analysed",),
        "analysed": ("delivered",),
        "delivered": (),
    },
    readonly_fields=("site_id", "flight_id", "surveyed_on"),
    summary_fields=("site_id", "surveyed_on", "coverage_bp", "hot_spots"),
)

DEFECT_FINDING = declarations.seated(
    "engineering",
    name="defect_finding",
    fields=(
        declarations.ref("survey_id", "thermography_survey"),
        declarations.enum("defect_kind", ("hot_spot", "cracked_cell", "delamination", "soiling")),
        declarations.enum("severity", ("critical", "major", "minor")),
        declarations.integer("module_count", minimum=0),
        declarations.text("location_ref"),
    ),
    states=("open", "action_agreed", "resolved"),
    transitions={
        "open": ("action_agreed",),
        "action_agreed": ("resolved",),
        "resolved": (),
    },
    readonly_fields=("survey_id", "defect_kind", "location_ref"),
    summary_fields=("survey_id", "defect_kind", "severity", "module_count"),
)

IMAGERY_DELIVERY = declarations.seated(
    "engineering",
    name="imagery_delivery",
    fields=(
        declarations.ref("survey_id", "thermography_survey"),
        declarations.text("recipient"),
        declarations.day("delivered_on"),
        declarations.integer("file_count", minimum=0),
        declarations.text("checksum"),
    ),
    states=("prepared", "sent", "acknowledged"),
    transitions={
        "prepared": ("sent",),
        "sent": ("acknowledged",),
        "acknowledged": (),
    },
    readonly_fields=("survey_id", "recipient", "delivered_on"),
    summary_fields=("survey_id", "recipient", "delivered_on", "file_count"),
)

ENTITIES = (DRONE_FLIGHT, THERMOGRAPHY_SURVEY, DEFECT_FINDING, IMAGERY_DELIVERY)
