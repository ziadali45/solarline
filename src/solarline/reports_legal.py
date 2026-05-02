"""Legal matters book: Disputes, settlements, limitation deadlines and formal notices are
diarised before rights expire."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def legal_book(store: store.Store, as_of: str) -> Book:
    """Legal matters position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "disputes_open_cents contract_dispute sum:amount_cents open,negotiating",
        "settlement_cents_signed settlement_agreement sum:settlement_cents signed,performed",
        "limitations_tracked limitation_deadline count tracked",
        "notices_served legal_notice count served,cured,escalated",
    )
