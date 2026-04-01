"""Cleaning operations workflows: Wash cycles, water use and soiling recovery keep cleaning
worth its cost."""

from __future__ import annotations

from solarline import workflow

complete_wash_cycle = workflow.field_gate(
    "ops.manage wash_cycle scheduled completed rows_washed < rows_planned "
    "wash_cycle_short|rows washed below rows planned"
)

verify_soiling_recovery_check = workflow.field_gate(
    "engineering.manage soiling_recovery_check booked verified recovery_bp < "
    "recovery_target_bp soiling_recovery_short|soiling recovery below target"
)

accept_cleaning_water_account = workflow.field_gate(
    "finance.manage cleaning_water_account draft accepted litres_used > "
    "litres_budget cleaning_water_over|cleaning water above budget"
)

complete_robot_cleaner_service = workflow.field_gate(
    "ops.manage robot_cleaner_service open completed robots_serviced < "
    "robots_due robot_service_short|robots serviced below those due"
)

accept_cleaning_contract_review = workflow.field_gate(
    "commercial.manage cleaning_contract_review draft accepted saving_bp < "
    "saving_target_bp cleaning_saving_short|cleaning saving below target"
)
