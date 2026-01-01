"""Flexibility book: curtailment, offers, balancing, limits."""

from __future__ import annotations

from solarline import services_flexibility, store, validation
from solarline.reports_common import Book


def flexibility_book(store: store.Store, as_of: str) -> Book:
    """Compliance rate, accepted capacity and settlement totals."""
    curtailment = store.aggregate(
        "SELECT COUNT(*) AS instructions, "
        "SUM(CASE WHEN state = 'complied' THEN 1 ELSE 0 END) AS complied, "
        "SUM(CASE WHEN state = 'breached' THEN 1 ELSE 0 END) AS breached "
        "FROM curtailment_instruction"
    )
    complied = validation.int_or_zero(curtailment, "complied")
    breached = validation.int_or_zero(curtailment, "breached")
    offers = store.query(
        """
        SELECT market, COUNT(*) AS offers,
               COALESCE(SUM(capacity_w), 0) AS capacity_w
        FROM flexibility_offer WHERE state IN ('accepted', 'delivered')
        GROUP BY market ORDER BY market
        """
    )
    balancing = store.aggregate(
        "SELECT COALESCE(SUM(instructed_wh), 0) AS instructed, "
        "COALESCE(SUM(delivered_wh), 0) AS delivered, "
        "COALESCE(SUM(settlement_cents), 0) AS settlement_cents "
        "FROM balancing_action WHERE state IN ('delivered', 'settled')"
    )
    instructed = validation.int_or_zero(balancing, "instructed")
    delivered = validation.int_or_zero(balancing, "delivered")
    limits = store.query(
        "SELECT id, site_id, limit_w, effective_until FROM export_limit "
        "WHERE state = 'active' AND effective_until <= ? ORDER BY effective_until",
        (validation.parse_date("as_of", as_of),),
    )
    ancillary = store.aggregate(
        "SELECT COALESCE(SUM(capacity_w), 0) AS capacity_w, "
        "COUNT(*) AS contracts FROM ancillary_contract WHERE state = 'active'"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "curtailment_complied": complied,
        "curtailment_breached": breached,
        "curtailment_compliance_bp": validation.ratio_bp(
            "complied", complied, "closed", complied + breached
        ),
        "accepted_offers_by_market": offers,
        "balancing_delivery_bp": services_flexibility.delivery_bp(instructed, delivered),
        "balancing_settlement_cents": validation.int_or_zero(balancing, "settlement_cents"),
        "export_limits_expiring": limits,
        "ancillary_capacity_w": validation.int_or_zero(ancillary, "capacity_w"),
        "ancillary_contracts": validation.int_or_zero(ancillary, "contracts"),
    }
