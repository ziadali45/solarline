"""
Billing operations book: Direct debits, late charges, refunds and write-offs keep
receivables collectable and auditable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def billingops_book(store: store.Store, as_of: str) -> Book:
    """Billing operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("mandates_active", "direct_debit_mandate", "COUNT(*)", "state = 'active'"),
            (
                "late_charge_cents",
                "late_payment_charge",
                "COALESCE(SUM(charge_cents), 0)",
                "state = 'applied'",
            ),
            (
                "refund_cents_paid",
                "refund_record",
                "COALESCE(SUM(amount_cents), 0)",
                "state = 'paid'",
            ),
            ("write_off_cents", "write_off", "COALESCE(SUM(amount_cents), 0)", "state = 'posted'"),
        ),
    )
