"""
Earthing operations book: Earth resistance tests, electrode checks and bonding audits
keep fault paths proven.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def earthingops_book(store: store.Store, as_of: str) -> Book:
    """Earthing operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "earth_tests earth_resistance_test count passed",
        "electrodes_checked electrode_inspection sum:electrodes_checked verified",
        "bonds_checked bonding_audit sum:bonds_checked passed",
        "conductors_checked lightning_down_conductor_check sum:conductors_checked verified",
        "earth_extension_cost_cents earth_grid_extension sum:cost_cents completed",
    )
