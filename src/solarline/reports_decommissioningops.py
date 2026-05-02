"""
Decommissioning operations book: Disconnection, dismantling and land restoration return
retired arrays to clean ground.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def decommissioningops_book(store: store.Store, as_of: str) -> Book:
    """Decommissioning operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "strings_isolated_total array_disconnection_record sum:strings_isolated confirmed",
        "modules_dismantled_total module_dismantling_batch sum:modules_dismantled completed",
        "inverters_deenergised_total inverter_decommissioning_record "
        "sum:inverters_deenergised verified",
        "posts_extracted_total mounting_post_extraction sum:posts_extracted extracted",
        "cable_metres_recovered_total buried_cable_recovery sum:cable_metres_recovered recovered",
        "hectares_restored_total land_restoration_survey sum:hectares_restored accepted",
        "handover_holdback_cents site_handover_inspection sum:holdback_cents closed",
        "bond_released_total_cents decommissioning_bond_release sum:bond_released_cents released",
        "asbestos_sheets_removed asbestos_sheet_clearance sum:sheets_removed certified",
        "disconnection_certificates grid_disconnection_certificate count approved",
    )
