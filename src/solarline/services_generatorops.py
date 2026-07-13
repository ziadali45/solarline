"""
Generator operations workflows: Backup generator tests, fuel checks and load bank runs
keep standby ready.
"""

from __future__ import annotations

from solarline import workflow

pass_generator_start_test = workflow.field_gate(
    "ops.manage generator_start_test scheduled passed starts_passed < "
    "starts_tested generator_starts_failed|generator starts passed below starts "
    "tested"
)

verify_fuel_quality_check = workflow.field_gate(
    "engineering.manage fuel_quality_check planned verified water_ppm > "
    "water_limit_ppm fuel_water_over|fuel water above quality limit"
)

complete_load_bank_run_record = workflow.field_gate(
    "engineering.manage load_bank_run_record open completed load_kw > rated_kw "
    "load_bank_over_rated|load bank load above rated output"
)

pass_fuel_tank_inspection = workflow.field_gate(
    "ops.manage fuel_tank_inspection planned passed litres_stored > "
    "litres_capacity fuel_over_capacity|fuel stored above tank capacity"
)

complete_generator_service_visit = workflow.field_gate(
    "ops.manage generator_service_visit scheduled completed items_serviced < "
    "items_due generator_service_short|service items done below items due"
)
