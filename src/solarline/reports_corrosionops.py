"""
Corrosion operations book: Coating checks, galvanising audits and rust treatment keep
steel sound.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def corrosionops_book(store: store.Store, as_of: str) -> Book:
    """Corrosion operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "coating_thickness_um coating_thickness_check sum:thickness_um verified",
        "rust_treatment_cost_cents rust_treatment_batch sum:cost_cents completed",
        "galvanising_samples_passed galvanising_audit sum:samples_passed passed",
        "anode_cost_cents anode_replacement_record sum:cost_cents completed",
        "corrosion_rate_um corrosion_rate_review sum:rate_um_year accepted",
    )
