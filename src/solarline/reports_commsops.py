"""
Communications operations book: Fibre checks, radio surveys and network latency reviews
keep sites reachable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def commsops_book(store: store.Store, as_of: str) -> Book:
    """Communications operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "fibre_loss_mdb fibre_loss_test sum:loss_mdb passed",
        "radio_signal_loss_db radio_survey_record sum:signal_loss_db reviewed",
        "latency_ms network_latency_review sum:latency_ms accepted",
        "antennas_checked antenna_alignment_check sum:antennas_checked passed",
        "cabinet_cost_cents comms_cabinet_service sum:cost_cents completed",
    )
