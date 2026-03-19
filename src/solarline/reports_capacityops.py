"""
Capacity operations book: Nameplate audits, export tests and capacity claims keep
declared megawatts honest.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def capacityops_book(store: store.Store, as_of: str) -> Book:
    """Capacity operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "declared_kw nameplate_capacity_audit sum:declared_kw verified",
        "export_kw export_capacity_test sum:export_kw passed",
        "capacity_claim_cents availability_capacity_claim sum:claim_cents accepted",
        "curtailed_kw curtailment_capacity_notice sum:curtailed_kw acknowledged",
        "capacity_upgrade_cents capacity_upgrade_plan sum:upgrade_cents completed",
        "dc_loading_kw inverter_loading_balance sum:dc_kw accepted",
        "capacity_revenue_cents capacity_factor_review sum:revenue_cents accepted",
        "reserved_kw grid_capacity_reservation sum:reserved_kw confirmed",
        "dispatched_kw peak_capacity_dispatch sum:dispatched_kw delivered",
        "shortfall_kw capacity_shortfall_notice sum:shortfall_kw reviewed",
    )
