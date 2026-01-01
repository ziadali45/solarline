"""Domain reporting books: contracts, procurement and safety."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def contract_book(store: store.Store, as_of: str) -> Book:
    """Service contract exposure: fees, tiers, credits and renewals due."""
    tiers = store.query(
        """
        SELECT tier, COUNT(*) AS contracts,
               COALESCE(SUM(annual_fee_cents), 0) AS annual_fee_cents,
               COALESCE(SUM(included_visits), 0) AS included_visits
        FROM service_contract WHERE state = 'active'
        GROUP BY tier ORDER BY tier
        """
    )
    credits = store.aggregate(
        "SELECT COUNT(*) AS n, COALESCE(SUM(credit_cents), 0) AS cents "
        "FROM sla_credit WHERE state IN ('raised', 'approved')"
    )
    expiring = store.query(
        "SELECT id, site_id, tier, ends_on FROM service_contract "
        "WHERE state = 'active' AND ends_on <= ? ORDER BY ends_on",
        (validation.parse_date("as_of", as_of),),
    )
    guarantees = store.query(
        "SELECT state, COUNT(*) AS guarantees, "
        "COALESCE(SUM(cap_cents), 0) AS cap_cents "
        "FROM performance_guarantee WHERE state != 'cancelled' GROUP BY state"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "active_by_tier": tiers,
        "open_sla_credits": validation.int_or_zero(credits, "n"),
        "open_sla_credit_cents": validation.int_or_zero(credits, "cents"),
        "expiring_contracts": expiring,
        "guarantees_by_state": guarantees,
    }


def procurement_book(store: store.Store, as_of: str) -> Book:
    """Open purchase orders, supplier exposure and receipt quality."""
    suppliers = store.query(
        """
        SELECT category, COUNT(*) AS suppliers,
               COALESCE(SUM(credit_limit_cents), 0) AS credit_limit_cents
        FROM supplier WHERE state IN ('approved', 'preferred')
        GROUP BY category ORDER BY category
        """
    )
    orders = store.query(
        """
        SELECT state, COUNT(*) AS orders,
               COALESCE(SUM(total_cents), 0) AS total_cents,
               SUM(CASE WHEN expected_on < ? THEN 1 ELSE 0 END) AS overdue
        FROM purchase_order
        WHERE state IN ('sent', 'acknowledged', 'part_received')
        GROUP BY state ORDER BY state
        """,
        (validation.parse_date("as_of", as_of),),
    )
    receipts = store.aggregate(
        "SELECT COALESCE(SUM(units_received), 0) AS received, "
        "COALESCE(SUM(units_rejected), 0) AS rejected "
        "FROM goods_receipt WHERE state = 'verified'"
    )
    received = validation.int_or_zero(receipts, "received")
    rejected = validation.int_or_zero(receipts, "rejected")
    quality = received * 10000 // (received + rejected) if received + rejected else None
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "approved_suppliers_by_category": suppliers,
        "open_orders_by_state": orders,
        "verified_units_received": received,
        "verified_units_rejected": rejected,
        "receipt_quality_bp": quality,
    }


def safety_book(store: store.Store, as_of: str) -> Book:
    """Open incidents, expiring training and overdue PPE inspections."""
    incidents = store.query(
        """
        SELECT kind, severity, COUNT(*) AS incidents,
               COALESCE(SUM(lost_days), 0) AS lost_days
        FROM incident_report
        WHERE state IN ('reported', 'investigating', 'actions_open')
        GROUP BY kind, severity ORDER BY kind, severity
        """
    )
    training = store.aggregate(
        "SELECT COUNT(*) AS expiring FROM training_record "
        "WHERE state = 'verified' AND expires_on <= ?",
        (validation.parse_date("as_of", as_of),),
    )
    ppe = store.aggregate(
        "SELECT COUNT(*) AS overdue FROM ppe_item "
        "WHERE state = 'issued' AND inspection_due_on <= ?",
        (validation.parse_date("as_of", as_of),),
    )
    talks = store.aggregate(
        "SELECT COUNT(*) AS held, COALESCE(SUM(attendees), 0) AS attendees "
        "FROM toolbox_talk WHERE state = 'held'"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "open_incidents": incidents,
        "training_expiring_by": validation.int_or_zero(training, "expiring"),
        "ppe_inspections_overdue": validation.int_or_zero(ppe, "overdue"),
        "toolbox_talks_held": validation.int_or_zero(talks, "held"),
        "toolbox_attendees": validation.int_or_zero(talks, "attendees"),
    }
