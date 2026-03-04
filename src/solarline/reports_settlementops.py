"""
Settlement operations book: Metered settlement, imbalance reviews and PPA invoices keep
revenue reconciled.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def settlementops_book(store: store.Store, as_of: str) -> Book:
    """Settlement operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "settled_megawatt_hours metered_generation_settlement sum:megawatt_hours_settled settled",
        "imbalance_kwh_total imbalance_charge_review sum:imbalance_kwh reviewed",
        "ppa_invoices_issued ppa_invoice_run sum:invoices_issued issued",
        "curtailed_mwh_claimed curtailment_compensation_claim sum:curtailed_mwh approved",
        "availability_payment_total availability_payment_calculation "
        "sum:availability_payment_cents certified",
        "deemed_mwh_total deemed_generation_estimate sum:deemed_mwh accepted",
        "tariff_revenue_total tariff_rate_application sum:tariff_revenue_cents applied",
        "entries_reconciled_total settlement_reconciliation sum:entries_reconciled reconciled",
        "credit_notes_issued_total credit_note_issuance sum:credit_notes_issued released",
        "payments_authorised_total payment_run_authorisation sum:payments_authorised confirmed",
    )
