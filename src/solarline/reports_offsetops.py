"""
Offset operations book: Carbon purchases, certificate retirements and origin transfers
keep claims backed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def offsetops_book(store: store.Store, as_of: str) -> Book:
    """Offset operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "offset_tonnes_bought carbon_offset_purchase sum:tonnes_bought confirmed",
        "certificates_retired offset_retirement_certificate sum:certificates_retired retired",
        "certificate_sale_cents renewable_certificate_sale sum:sale_cents confirmed",
        "emissions_tonnes emissions_offset_audit sum:emissions_tonnes verified",
        "origin_mwh_transferred guarantee_origin_transfer sum:mwh_transferred confirmed",
        "offset_diligence_reviews offset_project_diligence count accepted",
        "biodiversity_restoration_cents biodiversity_offset_plan sum:restoration_cents completed",
        "credits_issued carbon_credit_issuance sum:credits_issued issued",
        "offset_shortfall_tonnes offset_shortfall_notice sum:shortfall_tonnes reviewed",
        "net_tonnes net_zero_ledger_entry sum:net_tonnes accepted",
    )
