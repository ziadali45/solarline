"""
Treasury book: Bank mandates, payment runs, currency hedges and credit facilities keep
cash controlled and authorised.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def treasury_book(store: store.Store, as_of: str) -> Book:
    """Treasury position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("mandates_active", "bank_mandate", "COUNT(*)", "state = 'active'"),
            (
                "payment_run_cents",
                "payment_run",
                "COALESCE(SUM(total_cents), 0)",
                "state = 'executed'",
            ),
            (
                "hedge_notional_cents",
                "fx_hedge",
                "COALESCE(SUM(notional_cents), 0)",
                "state = 'open'",
            ),
            (
                "facility_headroom_cents",
                "credit_facility",
                "COALESCE(SUM(limit_cents - drawn_cents), 0)",
                "state = 'active'",
            ),
        ),
    )
