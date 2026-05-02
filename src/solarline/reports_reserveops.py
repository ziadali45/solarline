"""
Reserve operations book: Spare holdings, battery reserve and contingency funds keep
failures covered.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def reserveops_book(store: store.Store, as_of: str) -> Book:
    """Reserve operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "spare_modules_held spare_module_reserve sum:modules_held verified",
        "inverter_stock_cents inverter_spare_stock sum:stock_cents verified",
        "battery_mwh_held battery_reserve_hold sum:mwh_held held",
        "contingency_fund_cents contingency_reserve_fund sum:fund_cents accepted",
        "reserve_bid_cents reserve_capacity_bid sum:bid_cents submitted",
        "fuel_litres_held genset_fuel_reserve sum:litres_held verified",
        "reserve_tank_litres cleaning_water_reserve sum:tank_litres verified",
        "technicians_on_call crew_reserve_roster sum:technicians_on_call confirmed",
        "reserve_schedule_cents reserve_replacement_schedule sum:schedule_cents completed",
        "insurance_reserve_cents insurance_reserve_estimate sum:reserve_cents accepted",
    )
