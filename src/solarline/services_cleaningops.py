"""
Cleaning operations workflows: Wash cycles, water use and soiling recovery keep cleaning
worth its cost.
"""

from __future__ import annotations

from solarline import workflow

complete_wash_cycle = workflow.gate(
    "ops.manage",
    "wash_cycle",
    "scheduled",
    "completed",
    lambda row: int(row["rows_washed"]) < int(row["rows_planned"]),
    "wash_cycle_short",
    "rows washed below rows planned",
)

verify_soiling_recovery_check = workflow.gate(
    "engineering.manage",
    "soiling_recovery_check",
    "booked",
    "verified",
    lambda row: int(row["recovery_bp"]) < int(row["recovery_target_bp"]),
    "soiling_recovery_short",
    "soiling recovery below target",
)

accept_cleaning_water_account = workflow.gate(
    "finance.manage",
    "cleaning_water_account",
    "draft",
    "accepted",
    lambda row: int(row["litres_used"]) > int(row["litres_budget"]),
    "cleaning_water_over",
    "cleaning water above budget",
)

complete_robot_cleaner_service = workflow.gate(
    "ops.manage",
    "robot_cleaner_service",
    "open",
    "completed",
    lambda row: int(row["robots_serviced"]) < int(row["robots_due"]),
    "robot_service_short",
    "robots serviced below those due",
)

accept_cleaning_contract_review = workflow.gate(
    "commercial.manage",
    "cleaning_contract_review",
    "draft",
    "accepted",
    lambda row: int(row["saving_bp"]) < int(row["saving_target_bp"]),
    "cleaning_saving_short",
    "cleaning saving below target",
)
