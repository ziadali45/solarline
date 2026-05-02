"""
Reserve operations: Spare holdings, battery reserve and contingency funds keep failures
covered.
"""

from __future__ import annotations

from solarline import declarations

SPARE_MODULE_RESERVE = declarations.chain(
    "ops",
    name="spare_module_reserve",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_held",
        "int:modules_required",
        "day:counted_on",
        "text:store_ref",
    ),
    states=("counted", "verified", "closed"),
    readonly_fields=("site_id", "modules_held"),
    summary_fields=("site_id", "modules_held", "modules_required", "counted_on"),
    unique_fields=("site_id", "counted_on"),
)

INVERTER_SPARE_STOCK = declarations.chain(
    "ops",
    name="inverter_spare_stock",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:units_held",
        "int:units_minimum",
        "day:stocked_on",
        "cents:stock_cents",
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "units_held"),
    summary_fields=("site_id", "units_held", "units_minimum", "stocked_on"),
    unique_fields=("site_id", "stocked_on"),
)

BATTERY_RESERVE_HOLD = declarations.chain(
    "ops",
    name="battery_reserve_hold",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:charge_bp",
        "bp:reserve_floor_bp",
        "day:held_on",
        "int:mwh_held",
    ),
    states=("scheduled", "held", "released"),
    readonly_fields=("site_id", "charge_bp"),
    summary_fields=("site_id", "charge_bp", "reserve_floor_bp", "held_on"),
    unique_fields=("site_id", "held_on"),
)

CONTINGENCY_RESERVE_FUND = declarations.chain(
    "finance",
    name="contingency_reserve_fund",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "cents:fund_cents",
        "cents:target_cents",
        "day:funded_on",
        "text:account_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "fund_cents"),
    summary_fields=("site_id", "fund_cents", "target_cents", "funded_on"),
    unique_fields=("site_id", "funded_on"),
)

RESERVE_CAPACITY_BID = declarations.chain(
    "commercial",
    name="reserve_capacity_bid",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:bid_kw",
        "int:qualified_kw",
        "day:bid_on",
        "cents:bid_cents",
    ),
    states=("draft", "submitted", "closed"),
    readonly_fields=("site_id", "bid_kw"),
    summary_fields=("site_id", "bid_kw", "qualified_kw", "bid_on"),
    unique_fields=("site_id", "bid_on"),
)

GENSET_FUEL_RESERVE = declarations.chain(
    "ops",
    name="genset_fuel_reserve",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:litres_held",
        "int:litres_minimum",
        "day:gauged_on",
        "text:tank_ref",
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "litres_held"),
    summary_fields=("site_id", "litres_held", "litres_minimum", "gauged_on"),
    unique_fields=("site_id", "gauged_on"),
)

CLEANING_WATER_RESERVE = declarations.chain(
    "ops",
    name="cleaning_water_reserve",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:tank_litres",
        "int:reserve_litres",
        "day:measured_on",
        "bp:level_bp",
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "tank_litres"),
    summary_fields=("site_id", "tank_litres", "reserve_litres", "measured_on"),
    unique_fields=("site_id", "measured_on"),
)

CREW_RESERVE_ROSTER = declarations.chain(
    "ops",
    name="crew_reserve_roster",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:technicians_on_call",
        "int:technicians_required",
        "day:rostered_on",
        "text:region_ref",
    ),
    states=("draft", "confirmed", "closed"),
    readonly_fields=("site_id", "technicians_on_call"),
    summary_fields=("site_id", "technicians_on_call", "technicians_required", "rostered_on"),
    unique_fields=("site_id", "rostered_on"),
)

RESERVE_REPLACEMENT_SCHEDULE = declarations.chain(
    "engineering",
    name="reserve_replacement_schedule",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:units_scheduled",
        "int:units_due",
        "day:due_on",
        "cents:schedule_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "units_scheduled"),
    summary_fields=("site_id", "units_scheduled", "units_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

INSURANCE_RESERVE_ESTIMATE = declarations.chain(
    "finance",
    name="insurance_reserve_estimate",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "cents:reserve_cents",
        "cents:exposure_cents",
        "day:estimated_on",
        "bp:confidence_bp",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "reserve_cents"),
    summary_fields=("site_id", "reserve_cents", "exposure_cents", "estimated_on"),
    unique_fields=("site_id", "estimated_on"),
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
