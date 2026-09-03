"""
Snow operations book: Snow load checks, clearing rounds and melt reviews keep winter
yield honest.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def snowops_book(store: store.Store, as_of: str) -> Book:
    """Snow operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "snow_load_kg_m2 snow_load_review_record sum:load_kg_m2 accepted",
        "snow_clearing_cost_cents snow_clearing_round sum:cost_cents completed",
        "ice_dams_found ice_dam_inspection sum:dams_found passed",
        "meltwater_channels_clear meltwater_drainage_check sum:channels_clear verified",
        "winter_yield_bp winter_yield_review sum:yield_bp accepted",
    )
