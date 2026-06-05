"""
Transformer operations: Oil analysis, cooling checks and tap changer servicing keep
transformers healthy.
"""

from __future__ import annotations

from solarline import declarations

OIL_ANALYSIS_RECORD = declarations.chain(
    "engineering",
    name="oil_analysis_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:moisture_ppm",
        "int:moisture_limit_ppm",
        "day:sampled_on",
        "text:lab_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "moisture_ppm"),
    summary_fields=("site_id", "moisture_ppm", "moisture_limit_ppm", "sampled_on"),
    unique_fields=("site_id", "sampled_on"),
)

COOLING_FAN_CHECK = declarations.chain(
    "ops",
    name="cooling_fan_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:fans_running",
        "int:fans_total",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "fans_running"),
    summary_fields=("site_id", "fans_running", "fans_total", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

TAP_CHANGER_SERVICE = declarations.chain(
    "ops",
    name="tap_changer_service",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:operations_done",
        "int:operations_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "operations_done"),
    summary_fields=("site_id", "operations_done", "operations_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

WINDING_TEMPERATURE_REVIEW = declarations.chain(
    "engineering",
    name="winding_temperature_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:temp_c",
        "int:temp_limit_c",
        "day:reviewed_on",
        "text:sensor_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "temp_c"),
    summary_fields=("site_id", "temp_c", "temp_limit_c", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

BUCHHOLZ_RELAY_TEST = declarations.chain(
    "engineering",
    name="buchholz_relay_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:trips_tested",
        "int:trips_failed",
        "day:tested_on",
        "text:tester_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "trips_tested"),
    summary_fields=("site_id", "trips_tested", "trips_failed", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

ENTITIES = (
    OIL_ANALYSIS_RECORD,
    COOLING_FAN_CHECK,
    TAP_CHANGER_SERVICE,
    WINDING_TEMPERATURE_REVIEW,
    BUCHHOLZ_RELAY_TEST,
)
