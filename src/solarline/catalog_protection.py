"""Electrical protection: lightning, earthing, surge and arc flash.

A solar plant is a large exposed conductor.  Lightning protection
states its class and inspection day, earthing tests state measured
resistance against the limit, surge devices state their rating,
and arc-flash studies state incident energy at working distance.
"""

from __future__ import annotations

from solarline import declarations

LIGHTNING_PROTECTION = declarations.seated(
    "engineering",
    name="lightning_protection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("protection_class", ("I", "II", "III", "IV")),
        declarations.integer("air_terminal_count", minimum=0),
        declarations.day("installed_on"),
        declarations.day("inspection_due_on"),
    ),
    states=("designed", "installed", "inspected", "failed"),
    transitions={
        "designed": ("installed",),
        "installed": ("inspected", "failed"),
        "inspected": ("failed",),
        "failed": ("installed",),
    },
    readonly_fields=("site_id", "protection_class"),
    summary_fields=("site_id", "protection_class", "inspection_due_on"),
)

EARTHING_TEST = declarations.seated(
    "engineering",
    name="earthing_test",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("tested_on"),
        declarations.integer("resistance_milliohm", minimum=0),
        declarations.integer("limit_milliohm", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("scheduled", "recorded", "verified"),
    transitions={
        "scheduled": ("recorded",),
        "recorded": ("verified",),
        "verified": (),
    },
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "resistance_milliohm", "verdict"),
)

SURGE_DEVICE = declarations.seated(
    "ops",
    name="surge_device",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("location_ref"),
        declarations.enum("device_type", ("type1", "type2", "type3")),
        declarations.integer("rating_ka", minimum=0),
        declarations.day("installed_on"),
        declarations.day("replacement_due_on"),
    ),
    states=("installed", "degraded", "replaced", "removed"),
    transitions={
        "installed": ("degraded", "replaced", "removed"),
        "degraded": ("replaced", "removed"),
        "replaced": (),
        "removed": (),
    },
    readonly_fields=("site_id", "location_ref", "device_type"),
    summary_fields=("site_id", "location_ref", "device_type", "replacement_due_on"),
)

ARC_FLASH_STUDY = declarations.seated(
    "engineering",
    name="arc_flash_study",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("studied_on"),
        declarations.integer("incident_energy_cal_x100", minimum=0),
        declarations.integer("working_distance_mm", minimum=0),
        declarations.enum("ppe_category", ("cat1", "cat2", "cat3", "cat4")),
    ),
    states=("commissioned", "in_progress", "issued"),
    transitions={
        "commissioned": ("in_progress",),
        "in_progress": ("issued",),
        "issued": (),
    },
    readonly_fields=("site_id", "studied_on"),
    summary_fields=("site_id", "studied_on", "incident_energy_cal_x100", "ppe_category"),
)

ENTITIES = (LIGHTNING_PROTECTION, EARTHING_TEST, SURGE_DEVICE, ARC_FLASH_STUDY)
