"""
Grid code compliance book: Frequency response, voltage dips, power quality and harmonics
proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def gridcode_book(store: store.Store, as_of: str) -> Book:
    """Grid code compliance position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    frequency_tests_accepted = store.aggregate(
        "SELECT COUNT(*) AS v FROM frequency_response_test WHERE state = 'accepted'"
    )
    voltage_dips_accepted = store.aggregate(
        "SELECT COUNT(*) AS v FROM voltage_dip_test WHERE state = 'accepted'"
    )
    power_quality_pass_bp = store.aggregate(
        "SELECT CASE WHEN COUNT(*) = 0 THEN NULL ELSE SUM(CASE WHEN verdict = "
        "'pass' THEN 10000 ELSE 0 END) / COUNT(*) END AS v FROM "
        "power_quality_measurement WHERE state = 'reported'"
    )
    harmonic_assessments_issued = store.aggregate(
        "SELECT COUNT(*) AS v FROM harmonic_assessment WHERE state = 'issued'"
    )
    return {
        "as_of": day,
        "frequency_tests_accepted": frequency_tests_accepted["v"]
        if frequency_tests_accepted["v"] is not None
        else None,
        "voltage_dips_accepted": voltage_dips_accepted["v"]
        if voltage_dips_accepted["v"] is not None
        else None,
        "power_quality_pass_bp": power_quality_pass_bp["v"]
        if power_quality_pass_bp["v"] is not None
        else None,
        "harmonic_assessments_issued": harmonic_assessments_issued["v"]
        if harmonic_assessments_issued["v"] is not None
        else None,
    }
