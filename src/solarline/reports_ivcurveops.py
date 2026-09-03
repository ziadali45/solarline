"""
IV curve operations book: IV curve traces, string comparisons and tracer calibration
keep module faults found.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def ivcurveops_book(store: store.Store, as_of: str) -> Book:
    """IV curve operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "strings_traced iv_curve_trace sum:strings_traced passed",
        "string_deviation_bp string_current_comparison sum:deviation_bp reviewed",
        "tracer_error_bp tracer_calibration_record sum:error_bp passed",
        "diodes_tested bypass_diode_test sum:diodes_tested passed",
        "flash_test_cost_cents module_flash_test_batch sum:cost_cents completed",
    )
