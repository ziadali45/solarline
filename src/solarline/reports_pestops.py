"""
Pest operations book: Bird deterrence, nesting checks and rodent control keep arrays
undisturbed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def pestops_book(store: store.Store, as_of: str) -> Book:
    """Pest operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "deterrent_cost_cents bird_deterrent_install sum:cost_cents completed",
        "nests_found nesting_survey sum:nests_found reviewed",
        "rodent_stations_checked rodent_control_visit sum:stations_checked completed",
        "gnaw_cables_checked cable_gnaw_inspection sum:cables_checked passed",
        "pest_treatment_cost_cents pest_treatment_record sum:cost_cents verified",
    )
