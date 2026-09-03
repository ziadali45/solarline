"""
Transformer operations book: Oil analysis, cooling checks and tap changer servicing keep
transformers healthy.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def transformerops_book(store: store.Store, as_of: str) -> Book:
    """Transformer operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "oil_moisture_ppm oil_analysis_record sum:moisture_ppm reviewed",
        "cooling_fans_running cooling_fan_check sum:fans_running verified",
        "tap_changer_cost_cents tap_changer_service sum:cost_cents completed",
        "winding_temp_c winding_temperature_review sum:temp_c accepted",
        "buchholz_trips_tested buchholz_relay_test sum:trips_tested passed",
    )
