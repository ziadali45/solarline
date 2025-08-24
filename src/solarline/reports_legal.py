"""
Legal matters book: Disputes, settlements, limitation deadlines and formal notices are
diarised before rights expire.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def legal_book(store: store.Store, as_of: str) -> Book:
    """Legal matters position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "disputes_open_cents",
                "contract_dispute",
                "COALESCE(SUM(amount_cents), 0)",
                "state IN ('open','negotiating')",
            ),
            (
                "settlement_cents_signed",
                "settlement_agreement",
                "COALESCE(SUM(settlement_cents), 0)",
                "state IN ('signed','performed')",
            ),
            ("limitations_tracked", "limitation_deadline", "COUNT(*)", "state = 'tracked'"),
            (
                "notices_served",
                "legal_notice",
                "COUNT(*)",
                "state IN ('served','cured','escalated')",
            ),
        ),
    )
