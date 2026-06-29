"""
Switchgear operations: Breaker tests, busbar inspections and mechanism servicing keep
switching safe.
"""

from __future__ import annotations

from solarline import declarations

BREAKER_TIMING_TEST = declarations.site_chain(
    "engineering",
    "breaker_timing_test",
    ("int:open_ms", "int:open_limit_ms", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

BUSBAR_INSPECTION_RECORD = declarations.site_chain(
    "ops",
    "busbar_inspection_record",
    ("int:joints_checked", "int:joints_hot", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

MECHANISM_SERVICE_VISIT = declarations.site_chain(
    "ops",
    "mechanism_service_visit",
    ("int:mechanisms_serviced", "int:mechanisms_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

SF6_PRESSURE_CHECK = declarations.site_chain(
    "engineering",
    "sf6_pressure_check",
    ("int:pressure_mbar", "int:minimum_mbar", "day:checked_on", "text:gauge_ref"),
    ("planned", "verified", "closed"),
)

SWITCHGEAR_CLEANING_RECORD = declarations.site_chain(
    "ops",
    "switchgear_cleaning_record",
    ("int:cubicles_cleaned", "int:cubicles_planned", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    BREAKER_TIMING_TEST,
    BUSBAR_INSPECTION_RECORD,
    MECHANISM_SERVICE_VISIT,
    SF6_PRESSURE_CHECK,
    SWITCHGEAR_CLEANING_RECORD,
)
