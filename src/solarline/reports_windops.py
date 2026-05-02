"""
Wind operations book: Anemometer checks, uplift reviews and storm securing keep arrays
rated for wind.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def windops_book(store: store.Store, as_of: str) -> Book:
    """Wind operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "anemometer_checks anemometer_check count verified",
        "uplift_reviews uplift_review count accepted",
        "items_secured storm_securing sum:items_secured verified",
        "panels_checked wind_damage_survey sum:panels_checked reviewed",
        "clamp_cost_cents clamp_replacement sum:cost_cents completed",
    )
