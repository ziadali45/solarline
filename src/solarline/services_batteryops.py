"""
Battery operations workflows: Cycle counts, thermal checks, state-of-health tests and
augmentation keep storage capacity contracted and safe.
"""

from __future__ import annotations

from solarline import workflow

review_battery_cycles = workflow.gate(
    "ops.manage",
    "battery_cycle_record",
    "recorded",
    "reviewed",
    lambda row: int(row["cycles"]) > int(row["warranty_cycles"]),
    "battery_cycles_over_warranty",
    "cycles exceed warranty allowance",
)

close_thermal_check = workflow.gate(
    "engineering.manage",
    "battery_thermal_check",
    "checked",
    "closed",
    lambda row: row["verdict"] == "pass" and int(row["max_temp_c"]) > int(row["limit_c"]),
    "thermal_verdict_mismatch",
    "pass verdict above temperature limit",
)

accept_health_test = workflow.gate(
    "engineering.manage",
    "state_of_health_test",
    "tested",
    "accepted",
    lambda row: int(row["health_bp"]) < int(row["minimum_bp"]),
    "battery_health_below_minimum",
    "state of health below contracted minimum",
)

approve_augmentation = workflow.gate(
    "commercial.manage",
    "battery_augmentation",
    "proposed",
    "approved",
    lambda row: int(row["added_kwh"]) < int(row["required_kwh"]),
    "augmentation_short",
    "augmentation below required capacity",
)
