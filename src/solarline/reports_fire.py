"""
Fire safety book: DC arcs and hot batteries are the fire load: assessments, isolators,
runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def fire_book(store: store.Store, as_of: str) -> Book:
    """Fire safety position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    fire_assessments_issued = store.aggregate(
        "SELECT COUNT(*) AS v FROM fire_risk_assessment WHERE state = 'issued'"
    )
    isolators_inspected = store.aggregate(
        "SELECT COUNT(*) AS v FROM dc_isolator_inspection WHERE state IN ('inspected','replaced')"
    )
    runaway_plans_approved = store.aggregate(
        "SELECT COUNT(*) AS v FROM thermal_runaway_plan WHERE state = 'approved'"
    )
    fire_breaks_closed = store.aggregate(
        "SELECT COUNT(*) AS v FROM fire_break_inspection WHERE state = 'closed'"
    )
    return {
        "as_of": day,
        "fire_assessments_issued": fire_assessments_issued["v"]
        if fire_assessments_issued["v"] is not None
        else None,
        "isolators_inspected": isolators_inspected["v"]
        if isolators_inspected["v"] is not None
        else None,
        "runaway_plans_approved": runaway_plans_approved["v"]
        if runaway_plans_approved["v"] is not None
        else None,
        "fire_breaks_closed": fire_breaks_closed["v"]
        if fire_breaks_closed["v"] is not None
        else None,
    }
