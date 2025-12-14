"""
Charging operations book: Charger uptime, session disputes, roaming settlements and load
management keep charging revenue collectable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def evops_book(store: store.Store, as_of: str) -> Book:
    """Charging operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "charger_uptime_bp",
                "charger_uptime_record",
                "CASE WHEN COUNT(*) = 0 THEN NULL ELSE SUM(uptime_bp) / COUNT(*) END",
                "state = 'reviewed'",
            ),
            (
                "dispute_refund_cents",
                "session_dispute",
                "COALESCE(SUM(charged_cents - correct_cents), 0)",
                "state = 'resolved'",
            ),
            (
                "roaming_net_cents",
                "roaming_settlement",
                "COALESCE(SUM(net_cents), 0)",
                "state = 'agreed'",
            ),
            ("load_events_active", "load_management_event", "COUNT(*)", "state = 'active'"),
        ),
    )
