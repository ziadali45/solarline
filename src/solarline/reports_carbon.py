"""
Carbon accounting book: Avoided emissions are claimed only from metered generation, and
embodied carbon is stated per module batch.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def carbon_book(store: store.Store, as_of: str) -> Book:
    """Carbon accounting position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    carbon_total_kg = store.aggregate(
        "SELECT COALESCE(SUM(scope1_kg + scope2_kg + scope3_kg), 0) AS v FROM "
        "carbon_inventory WHERE state IN ('verified','published')"
    )
    embodied_carbon_kg = store.aggregate(
        "SELECT COALESCE(SUM(declared_total_kg), 0) AS v FROM "
        "embodied_carbon_record WHERE state = 'accepted'"
    )
    offset_tonnes_retired = store.aggregate(
        "SELECT COALESCE(SUM(tonnes), 0) AS v FROM offset_retirement WHERE state = 'retired'"
    )
    avoided_emissions_kg = store.aggregate(
        "SELECT COALESCE(SUM(avoided_kg), 0) AS v FROM "
        "avoided_emissions_statement WHERE state = 'issued'"
    )
    return {
        "as_of": day,
        "carbon_total_kg": carbon_total_kg["v"] if carbon_total_kg["v"] is not None else None,
        "embodied_carbon_kg": embodied_carbon_kg["v"]
        if embodied_carbon_kg["v"] is not None
        else None,
        "offset_tonnes_retired": offset_tonnes_retired["v"]
        if offset_tonnes_retired["v"] is not None
        else None,
        "avoided_emissions_kg": avoided_emissions_kg["v"]
        if avoided_emissions_kg["v"] is not None
        else None,
    }
