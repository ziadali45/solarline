"""
Reserve operations: Spare holdings, battery reserve and contingency funds keep failures
covered.
"""

from __future__ import annotations

from solarline import declarations

SPARE_MODULE_RESERVE = declarations.site_chain(
    "ops",
    "spare_module_reserve",
    ("int:modules_held", "int:modules_required", "day:counted_on", "text:store_ref"),
    ("counted", "verified", "closed"),
)

INVERTER_SPARE_STOCK = declarations.site_chain(
    "ops",
    "inverter_spare_stock",
    ("int:units_held", "int:units_minimum", "day:stocked_on", "cents:stock_cents"),
    ("recorded", "verified", "closed"),
)

BATTERY_RESERVE_HOLD = declarations.site_chain(
    "ops",
    "battery_reserve_hold",
    ("bp:charge_bp", "bp:reserve_floor_bp", "day:held_on", "int:mwh_held"),
    ("scheduled", "held", "released"),
)

CONTINGENCY_RESERVE_FUND = declarations.site_chain(
    "finance",
    "contingency_reserve_fund",
    ("cents:fund_cents", "cents:target_cents", "day:funded_on", "text:account_ref"),
    ("draft", "accepted", "filed"),
)

RESERVE_CAPACITY_BID = declarations.site_chain(
    "commercial",
    "reserve_capacity_bid",
    ("int:bid_kw", "int:qualified_kw", "day:bid_on", "cents:bid_cents"),
    ("draft", "submitted", "closed"),
)

GENSET_FUEL_RESERVE = declarations.site_chain(
    "ops",
    "genset_fuel_reserve",
    ("int:litres_held", "int:litres_minimum", "day:gauged_on", "text:tank_ref"),
    ("recorded", "verified", "closed"),
)

CLEANING_WATER_RESERVE = declarations.site_chain(
    "ops",
    "cleaning_water_reserve",
    ("int:tank_litres", "int:reserve_litres", "day:measured_on", "bp:level_bp"),
    ("recorded", "verified", "closed"),
)

CREW_RESERVE_ROSTER = declarations.site_chain(
    "ops",
    "crew_reserve_roster",
    ("int:technicians_on_call", "int:technicians_required", "day:rostered_on", "text:region_ref"),
    ("draft", "confirmed", "closed"),
)

RESERVE_REPLACEMENT_SCHEDULE = declarations.site_chain(
    "engineering",
    "reserve_replacement_schedule",
    ("int:units_scheduled", "int:units_due", "day:due_on", "cents:schedule_cents"),
    ("open", "completed", "closed"),
)

INSURANCE_RESERVE_ESTIMATE = declarations.site_chain(
    "finance",
    "insurance_reserve_estimate",
    ("cents:reserve_cents", "cents:exposure_cents", "day:estimated_on", "bp:confidence_bp"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    SPARE_MODULE_RESERVE,
    INVERTER_SPARE_STOCK,
    BATTERY_RESERVE_HOLD,
    CONTINGENCY_RESERVE_FUND,
    RESERVE_CAPACITY_BID,
    GENSET_FUEL_RESERVE,
    CLEANING_WATER_RESERVE,
    CREW_RESERVE_ROSTER,
    RESERVE_REPLACEMENT_SCHEDULE,
    INSURANCE_RESERVE_ESTIMATE,
)
