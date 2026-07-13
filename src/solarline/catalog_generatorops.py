"""
Generator operations: Backup generator tests, fuel checks and load bank runs keep
standby ready.
"""

from __future__ import annotations

from solarline import declarations

GENERATOR_START_TEST = declarations.site_chain(
    "ops",
    "generator_start_test",
    ("int:starts_passed", "int:starts_tested", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

FUEL_QUALITY_CHECK = declarations.site_chain(
    "engineering",
    "fuel_quality_check",
    ("int:water_ppm", "int:water_limit_ppm", "day:checked_on", "text:lab_ref"),
    ("planned", "verified", "closed"),
)

LOAD_BANK_RUN_RECORD = declarations.site_chain(
    "engineering",
    "load_bank_run_record",
    ("int:load_kw", "int:rated_kw", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

FUEL_TANK_INSPECTION = declarations.site_chain(
    "ops",
    "fuel_tank_inspection",
    ("int:litres_stored", "int:litres_capacity", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

GENERATOR_SERVICE_VISIT = declarations.site_chain(
    "ops",
    "generator_service_visit",
    ("int:items_serviced", "int:items_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    GENERATOR_START_TEST,
    FUEL_QUALITY_CHECK,
    LOAD_BANK_RUN_RECORD,
    FUEL_TANK_INSPECTION,
    GENERATOR_SERVICE_VISIT,
)
