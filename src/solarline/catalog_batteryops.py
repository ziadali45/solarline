"""
Battery operations: Cycle counts, thermal checks, state-of-health tests and augmentation
keep storage capacity contracted and safe.
"""

from __future__ import annotations

from solarline import declarations

BATTERY_CYCLE_RECORD = declarations.chain(
    "ops",
    name="battery_cycle_record",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:recorded_on", "int:cycles", "int:warranty_cycles", "bp:depth_bp"
    ),
    states=("recorded", "reviewed", "closed"),
    readonly_fields=("site_id", "recorded_on"),
    summary_fields=("site_id", "recorded_on", "cycles", "warranty_cycles"),
    unique_fields=("site_id", "recorded_on"),
)

BATTERY_THERMAL_CHECK = declarations.chain(
    "engineering",
    name="battery_thermal_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:checked_on",
        "int:max_temp_c",
        "int:limit_c",
        "enum:verdict:pass|watch|fail",
    ),
    states=("scheduled", "checked", "closed"),
    readonly_fields=("site_id", "checked_on"),
    summary_fields=("site_id", "checked_on", "max_temp_c", "limit_c"),
    unique_fields=("site_id", "checked_on"),
)

STATE_OF_HEALTH_TEST = declarations.chain(
    "engineering",
    name="state_of_health_test",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:tested_on", "bp:health_bp", "bp:minimum_bp", "int:capacity_kwh"
    ),
    states=("planned", "tested", "accepted"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "health_bp", "minimum_bp"),
    unique_fields=("site_id", "tested_on"),
)

BATTERY_AUGMENTATION = declarations.chain(
    "commercial",
    name="battery_augmentation",
    fields=declarations.field_spec(
        "ref:site_id:site", "int:added_kwh", "int:required_kwh", "cents:cost_cents", "day:due_on"
    ),
    states=("proposed", "approved", "installed"),
    readonly_fields=("site_id", "added_kwh"),
    summary_fields=("site_id", "added_kwh", "required_kwh", "cost_cents"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (BATTERY_CYCLE_RECORD, BATTERY_THERMAL_CHECK, STATE_OF_HEALTH_TEST, BATTERY_AUGMENTATION)
