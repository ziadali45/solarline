"""
Noise operations book: Acoustic surveys, complaint investigations and barrier checks
keep noise within consent.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def noiseops_book(store: store.Store, as_of: str) -> Book:
    """Noise operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "noise_decibels_measured acoustic_survey_record sum:decibels_measured reviewed",
        "noise_complaints_investigated noise_complaint_investigation "
        "sum:complaints_investigated completed",
        "barrier_panels_checked acoustic_barrier_check sum:panels_checked verified",
        "hum_units_checked inverter_hum_audit sum:units_checked reviewed",
        "nights_monitored night_noise_monitoring sum:nights_monitored completed",
    )
