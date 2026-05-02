"""
Ancillary service operations book: Frequency response, reactive support and voltage
control keep grid services delivered.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def ancillaryops_book(store: store.Store, as_of: str) -> Book:
    """Ancillary service operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "response_kw frequency_response_delivery sum:response_kw delivered",
        "kvar_supplied reactive_power_support sum:kvar_supplied supplied",
        "voltage_services voltage_control_service count verified",
        "black_start_drills black_start_drill count passed",
        "inertia_settings inertia_emulation_setting count applied",
        "ancillary_offer_cents ancillary_service_offer sum:offer_cents submitted",
        "deployed_kw fast_frequency_reserve sum:deployed_kw deployed",
        "power_factor_corrections power_factor_correction count verified",
        "ancillary_settled_cents ancillary_revenue_settlement sum:settled_cents accepted",
        "grid_support_cents grid_support_dispatch sum:dispatch_cents completed",
    )
