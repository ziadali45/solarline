"""
Microgrid operations book: Islanding tests, dispatch schedules and resynchronisation
keep islandable arrays dependable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def microgridops_book(store: store.Store, as_of: str) -> Book:
    """Microgrid operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "islanding_tests islanding_test_record count passed",
        "genset_kw_scheduled_total microgrid_dispatch_schedule sum:genset_kw_scheduled dispatched",
        "households_metered_total community_load_metering sum:households_metered reconciled",
        "resynchronisation_tests grid_resynchronisation_test count synchronised",
        "diesel_litres_displaced_total diesel_displacement_account "
        "sum:diesel_litres_displaced certified",
    )
