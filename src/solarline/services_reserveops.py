"""
Reserve operations workflows: Spare holdings, battery reserve and contingency funds keep
failures covered.
"""

from __future__ import annotations

from solarline import workflow

verify_spare_module_reserve = workflow.gate(
    "ops.manage",
    "spare_module_reserve",
    "counted",
    "verified",
    lambda row: int(row["modules_held"]) < int(row["modules_required"]),
    "spare_modules_short",
    "spare modules held below requirement",
)

verify_inverter_spare_stock = workflow.gate(
    "ops.manage",
    "inverter_spare_stock",
    "recorded",
    "verified",
    lambda row: int(row["units_held"]) < int(row["units_minimum"]),
    "inverter_spares_short",
    "inverter spares held below minimum",
)

hold_battery_reserve_hold = workflow.gate(
    "ops.manage",
    "battery_reserve_hold",
    "scheduled",
    "held",
    lambda row: int(row["charge_bp"]) < int(row["reserve_floor_bp"]),
    "battery_charge_below_floor",
    "battery charge below reserve floor",
)

accept_contingency_reserve_fund = workflow.gate(
    "finance.manage",
    "contingency_reserve_fund",
    "draft",
    "accepted",
    lambda row: int(row["fund_cents"]) < int(row["target_cents"]),
    "contingency_fund_short",
    "contingency fund below target",
)

submit_reserve_capacity_bid = workflow.gate(
    "commercial.manage",
    "reserve_capacity_bid",
    "draft",
    "submitted",
    lambda row: int(row["bid_kw"]) > int(row["qualified_kw"]),
    "reserve_bid_over_qualified",
    "reserve bid above qualified capacity",
)

verify_genset_fuel_reserve = workflow.gate(
    "ops.manage",
    "genset_fuel_reserve",
    "recorded",
    "verified",
    lambda row: int(row["litres_held"]) < int(row["litres_minimum"]),
    "fuel_reserve_short",
    "genset fuel held below minimum",
)

verify_cleaning_water_reserve = workflow.gate(
    "ops.manage",
    "cleaning_water_reserve",
    "recorded",
    "verified",
    lambda row: int(row["tank_litres"]) < int(row["reserve_litres"]),
    "water_reserve_short",
    "cleaning water below reserve level",
)

confirm_crew_reserve_roster = workflow.gate(
    "ops.manage",
    "crew_reserve_roster",
    "draft",
    "confirmed",
    lambda row: int(row["technicians_on_call"]) < int(row["technicians_required"]),
    "crew_reserve_short",
    "technicians on call below requirement",
)

complete_reserve_replacement_schedule = workflow.gate(
    "engineering.manage",
    "reserve_replacement_schedule",
    "open",
    "completed",
    lambda row: int(row["units_scheduled"]) < int(row["units_due"]),
    "reserve_replacement_short",
    "reserve units scheduled below those due",
)

accept_insurance_reserve_estimate = workflow.gate(
    "finance.manage",
    "insurance_reserve_estimate",
    "draft",
    "accepted",
    lambda row: int(row["reserve_cents"]) < int(row["exposure_cents"]),
    "insurance_reserve_short",
    "insurance reserve below estimated exposure",
)
