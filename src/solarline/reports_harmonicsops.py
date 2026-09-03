"""
Harmonics operations book: Harmonic surveys, filter tuning and distortion reviews keep
power quality clean.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def harmonicsops_book(store: store.Store, as_of: str) -> Book:
    """Harmonics operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "thd_bp harmonic_survey sum:thd_bp reviewed",
        "filter_tuning_cost_cents filter_tuning_record sum:cost_cents completed",
        "flicker_milli flicker_assessment sum:flicker_milli accepted",
        "capacitor_cans_checked capacitor_bank_check sum:cans_checked passed",
        "pq_events power_quality_report sum:events_recorded accepted",
    )
