"""Reserve operations workflows: Spare holdings, battery reserve and contingency funds keep
failures covered."""

from __future__ import annotations

from solarline import workflow

verify_spare_module_reserve = workflow.field_gate(
    "ops.manage spare_module_reserve counted verified modules_held < "
    "modules_required spare_modules_short|spare modules held below requirement"
)

verify_inverter_spare_stock = workflow.field_gate(
    "ops.manage inverter_spare_stock recorded verified units_held < "
    "units_minimum inverter_spares_short|inverter spares held below minimum"
)

hold_battery_reserve_hold = workflow.field_gate(
    "ops.manage battery_reserve_hold scheduled held charge_bp < reserve_floor_bp "
    "battery_charge_below_floor|battery charge below reserve floor"
)

accept_contingency_reserve_fund = workflow.field_gate(
    "finance.manage contingency_reserve_fund draft accepted fund_cents < "
    "target_cents contingency_fund_short|contingency fund below target"
)

submit_reserve_capacity_bid = workflow.field_gate(
    "commercial.manage reserve_capacity_bid draft submitted bid_kw > "
    "qualified_kw reserve_bid_over_qualified|reserve bid above qualified "
    "capacity"
)

verify_genset_fuel_reserve = workflow.field_gate(
    "ops.manage genset_fuel_reserve recorded verified litres_held < "
    "litres_minimum fuel_reserve_short|genset fuel held below minimum"
)

verify_cleaning_water_reserve = workflow.field_gate(
    "ops.manage cleaning_water_reserve recorded verified tank_litres < "
    "reserve_litres water_reserve_short|cleaning water below reserve level"
)

confirm_crew_reserve_roster = workflow.field_gate(
    "ops.manage crew_reserve_roster draft confirmed technicians_on_call < "
    "technicians_required crew_reserve_short|technicians on call below "
    "requirement"
)

complete_reserve_replacement_schedule = workflow.field_gate(
    "engineering.manage reserve_replacement_schedule open completed "
    "units_scheduled < units_due reserve_replacement_short|reserve units "
    "scheduled below those due"
)

accept_insurance_reserve_estimate = workflow.field_gate(
    "finance.manage insurance_reserve_estimate draft accepted reserve_cents < "
    "exposure_cents insurance_reserve_short|insurance reserve below estimated "
    "exposure"
)
