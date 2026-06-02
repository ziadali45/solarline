"""
Switchgear operations: Breaker tests, busbar inspections and mechanism servicing keep
switching safe.
"""

from __future__ import annotations

from solarline import declarations

BREAKER_TIMING_TEST = declarations.chain(
    "engineering",
    name="breaker_timing_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:open_ms",
        "int:open_limit_ms",
        "day:tested_on",
        "text:tester_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "open_ms"),
    summary_fields=("site_id", "open_ms", "open_limit_ms", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

BUSBAR_INSPECTION_RECORD = declarations.chain(
    "ops",
    name="busbar_inspection_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:joints_checked",
        "int:joints_hot",
        "day:inspected_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "joints_checked"),
    summary_fields=("site_id", "joints_checked", "joints_hot", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

MECHANISM_SERVICE_VISIT = declarations.chain(
    "ops",
    name="mechanism_service_visit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:mechanisms_serviced",
        "int:mechanisms_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "mechanisms_serviced"),
    summary_fields=("site_id", "mechanisms_serviced", "mechanisms_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

SF6_PRESSURE_CHECK = declarations.chain(
    "engineering",
    name="sf6_pressure_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:pressure_mbar",
        "int:minimum_mbar",
        "day:checked_on",
        "text:gauge_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "pressure_mbar"),
    summary_fields=("site_id", "pressure_mbar", "minimum_mbar", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

SWITCHGEAR_CLEANING_RECORD = declarations.chain(
    "ops",
    name="switchgear_cleaning_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cubicles_cleaned",
        "int:cubicles_planned",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "cubicles_cleaned"),
    summary_fields=("site_id", "cubicles_cleaned", "cubicles_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    BREAKER_TIMING_TEST,
    BUSBAR_INSPECTION_RECORD,
    MECHANISM_SERVICE_VISIT,
    SF6_PRESSURE_CHECK,
    SWITCHGEAR_CLEANING_RECORD,
)
