"""
Roofing and mounting substrate book: The roof carries the array for decades: condition,
load, penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def roofing_book(store: store.Store, as_of: str) -> Book:
    """Roofing and mounting substrate position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    roof_surveys_issued = store.aggregate(
        "SELECT COUNT(*) AS v FROM roof_condition_survey WHERE state = 'issued'"
    )
    roof_load_headroom_kg_m2 = store.aggregate(
        "SELECT COALESCE(MIN(capacity_kg_m2 - dead_load_kg_m2 - "
        "snow_load_kg_m2), 0) AS v FROM roof_load_assessment WHERE state = "
        "'approved'"
    )
    penetrations_sealed = store.aggregate(
        "SELECT COALESCE(SUM(sealed_count), 0) AS v FROM penetration_detail "
        "WHERE state IN ('sealed','inspected')"
    )
    membrane_inspections_closed = store.aggregate(
        "SELECT COUNT(*) AS v FROM membrane_inspection WHERE state = 'closed'"
    )
    return {
        "as_of": day,
        "roof_surveys_issued": roof_surveys_issued["v"]
        if roof_surveys_issued["v"] is not None
        else None,
        "roof_load_headroom_kg_m2": roof_load_headroom_kg_m2["v"]
        if roof_load_headroom_kg_m2["v"] is not None
        else None,
        "penetrations_sealed": penetrations_sealed["v"]
        if penetrations_sealed["v"] is not None
        else None,
        "membrane_inspections_closed": membrane_inspections_closed["v"]
        if membrane_inspections_closed["v"] is not None
        else None,
    }
