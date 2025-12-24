"""Cyber books: firmware currency, patch coverage and access hygiene."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def firmware_book(store: store.Store, as_of: str) -> Book:
    """Releases by device kind with critical builds still unpublished."""
    rows = store.query(
        """
        SELECT device_kind, COUNT(*) AS releases,
               SUM(CASE WHEN state = 'released' THEN 1 ELSE 0 END) AS released,
               SUM(CASE WHEN critical = 1 AND state IN ('draft', 'approved')
                   THEN 1 ELSE 0 END) AS critical_unpublished
        FROM firmware_release GROUP BY device_kind ORDER BY device_kind
        """
    )
    campaigns = store.query(
        """
        SELECT c.id, c.site_id, c.state, c.scheduled_on,
               c.devices_total, c.devices_patched, r.version
        FROM patch_campaign c
        JOIN firmware_release r ON r.id = c.release_id
        ORDER BY c.scheduled_on
        """
    )
    for row in campaigns:
        total = int(row["devices_total"])
        row["patched_bp"] = validation.ratio_bp(
            "devices_patched", int(row["devices_patched"]), "devices_total", total
        )
    totals = store.aggregate(
        "SELECT COALESCE(SUM(devices_total), 0) AS devices, "
        "COALESCE(SUM(CASE WHEN state = 'completed' THEN devices_patched ELSE 0 END), 0) "
        "AS patched FROM patch_campaign"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_device_kind": rows,
        "campaigns": campaigns,
        "devices_in_scope": validation.int_or_zero(totals, "devices"),
        "devices_patched": validation.int_or_zero(totals, "patched"),
    }


def security_book(store: store.Store, as_of: str) -> Book:
    """Access reviews due and vendor risk tiers on the books."""
    reviews = store.query(
        "SELECT id, system, reviewer_id, state, due_on, "
        "accounts_reviewed, accounts_revoked FROM access_review ORDER BY due_on"
    )
    overdue = [
        row
        for row in reviews
        if row["state"] != "completed" and row["due_on"] < validation.parse_date("as_of", as_of)
    ]
    vendors = store.query(
        """
        SELECT tier, COUNT(*) AS assessments,
               SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved
        FROM vendor_risk_assessment GROUP BY tier ORDER BY tier
        """
    )
    stale = store.query(
        "SELECT id, supplier_id, tier, next_due_on FROM vendor_risk_assessment "
        "WHERE state = 'approved' AND next_due_on < ? ORDER BY next_due_on",
        (validation.parse_date("as_of", as_of),),
    )
    totals = store.aggregate(
        "SELECT COALESCE(SUM(accounts_reviewed), 0) AS reviewed, "
        "COALESCE(SUM(accounts_revoked), 0) AS revoked "
        "FROM access_review WHERE state = 'completed'"
    )
    reviewed = validation.int_or_zero(totals, "reviewed")
    revoked = validation.int_or_zero(totals, "revoked")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "access_reviews": reviews,
        "overdue_reviews": overdue,
        "vendor_tiers": vendors,
        "stale_assessments": stale,
        "accounts_reviewed": reviewed,
        "accounts_revoked": revoked,
        "revoked_bp": validation.ratio_bp("accounts_revoked", revoked, "reviewed", reviewed),
    }
