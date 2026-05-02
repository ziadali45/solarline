"""Water operations book: Panel washing water, borehole abstraction, runoff sampling and
tank levels keep water use permitted."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def waterops_book(store: store.Store, as_of: str) -> Book:
    """Water operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "wash_litres_verified wash_water_record sum:litres verified",
        "abstraction_m3 borehole_abstraction sum:cubic_metres reported",
        "runoff_samples_reported runoff_sample count reported",
        "tank_levels_reviewed water_tank_level count reviewed",
    )
