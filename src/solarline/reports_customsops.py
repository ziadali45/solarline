"""
Customs operations book: Import declarations, duty payments and origin checks keep
equipment moving.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def customsops_book(store: store.Store, as_of: str) -> Book:
    """Customs operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "declaration_lines import_declaration_record sum:lines_declared accepted",
        "duty_paid_total_cents duty_payment_record sum:duty_paid_cents settled",
        "certificates_checked origin_certificate_check sum:certificates_checked verified",
        "bonded_cost_cents bonded_warehouse_record sum:cost_cents completed",
        "classification_lines tariff_classification_review sum:lines_reviewed accepted",
    )
