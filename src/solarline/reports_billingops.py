"""Billing operations book: Direct debits, late charges, refunds and write-offs keep
receivables collectable and auditable."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def billingops_book(store: store.Store, as_of: str) -> Book:
    """Billing operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "mandates_active direct_debit_mandate count active",
        "late_charge_cents late_payment_charge sum:charge_cents applied",
        "refund_cents_paid refund_record sum:amount_cents paid",
        "write_off_cents write_off sum:amount_cents posted",
    )
