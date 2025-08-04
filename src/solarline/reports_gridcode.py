"""
Grid code compliance book: Frequency response, voltage dips, power quality and harmonics
proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def gridcode_book(store: store.Store, as_of: str) -> Book:
    """Grid code compliance position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "frequency_tests_accepted",
                "frequency_response_test",
                "COUNT(*)",
                "state = 'accepted'",
            ),
            ("voltage_dips_accepted", "voltage_dip_test", "COUNT(*)", "state = 'accepted'"),
            (
                "power_quality_pass_bp",
                "power_quality_measurement",
                "CASE WHEN COUNT(*) = 0 THEN NULL ELSE SUM(CASE WHEN verdict = 'pass' "
                "THEN 10000 ELSE 0 END) / COUNT(*) END",
                "state = 'reported'",
            ),
            ("harmonic_assessments_issued", "harmonic_assessment", "COUNT(*)", "state = 'issued'"),
        ),
    )
