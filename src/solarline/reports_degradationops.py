"""
Degradation operations book: Degradation rate reviews, light induced loss checks and
warranty claims keep output priced.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def degradationops_book(store: store.Store, as_of: str) -> Book:
    """Degradation operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "degradation_rate_bp degradation_rate_review sum:rate_bp accepted",
        "lid_loss_bp light_induced_loss_check sum:loss_bp verified",
        "pid_bp potential_induced_review sum:pid_bp accepted",
        "warranty_claim_cents output_warranty_claim sum:claim_cents settled",
        "ageing_sample_cost_cents module_ageing_sample sum:cost_cents completed",
    )
