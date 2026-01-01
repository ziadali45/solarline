"""
Commercial operations book: Tender bids, framework agreements, rebate claims and price
reviews keep the commercial book disciplined.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def commercialops_book(store: store.Store, as_of: str) -> Book:
    """Commercial operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "tender_bid_cents",
                "tender_bid",
                "COALESCE(SUM(bid_cents), 0)",
                "state = 'submitted'",
            ),
            (
                "framework_headroom_cents",
                "framework_agreement",
                "COALESCE(SUM(ceiling_cents - committed_cents), 0)",
                "state = 'active'",
            ),
            (
                "rebate_claimed_cents",
                "rebate_claim",
                "COALESCE(SUM(claimed_cents), 0)",
                "state = 'submitted'",
            ),
            ("price_reviews_agreed", "price_review", "COUNT(*)", "state = 'agreed'"),
        ),
    )
