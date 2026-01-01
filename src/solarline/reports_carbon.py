"""
Carbon accounting book: Avoided emissions are claimed only from metered generation, and
embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def carbon_book(store: store.Store, as_of: str) -> Book:
    """Carbon accounting position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "carbon_total_kg",
                "carbon_inventory",
                "COALESCE(SUM(scope1_kg + scope2_kg + scope3_kg), 0)",
                "state IN ('verified','published')",
            ),
            (
                "embodied_carbon_kg",
                "embodied_carbon_record",
                "COALESCE(SUM(declared_total_kg), 0)",
                "state = 'accepted'",
            ),
            (
                "offset_tonnes_retired",
                "offset_retirement",
                "COALESCE(SUM(tonnes), 0)",
                "state = 'retired'",
            ),
            (
                "avoided_emissions_kg",
                "avoided_emissions_statement",
                "COALESCE(SUM(avoided_kg), 0)",
                "state = 'issued'",
            ),
        ),
    )
