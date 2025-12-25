"""Portal books: access grants, export volume and download rate."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def portal_book(store: store.Store, as_of: str) -> Book:
    """Portal access by scope and exports by kind at the as-of date."""
    access = store.query(
        """
        SELECT scope, state, COUNT(*) AS grants,
               SUM(CASE WHEN mfa_enrolled THEN 1 ELSE 0 END) AS mfa_grants
        FROM portal_access
        GROUP BY scope, state ORDER BY scope, state
        """
    )
    exports = store.query(
        """
        SELECT kind, COUNT(*) AS exports,
               COALESCE(SUM(row_count), 0) AS rows_exported
        FROM portal_export
        WHERE generated_on <= ?
        GROUP BY kind ORDER BY kind
        """,
        (validation.parse_date("as_of", as_of),),
    )
    outcomes = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'downloaded' THEN 1 ELSE 0 END) AS done, "
        "SUM(CASE WHEN state IN ('generated', 'downloaded', 'expired') "
        "THEN 1 ELSE 0 END) AS finished FROM portal_export WHERE generated_on <= ?",
        (validation.parse_date("as_of", as_of),),
    )
    done = validation.int_or_zero(outcomes, "done")
    finished = validation.int_or_zero(outcomes, "finished")
    expiring = store.query(
        "SELECT id, customer_id, contact_email, expires_on FROM portal_access "
        "WHERE state = 'active' AND expires_on <= date(?, '+30 days') "
        "ORDER BY expires_on",
        (validation.parse_date("as_of", as_of),),
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "access_by_scope": access,
        "exports_by_kind": exports,
        "download_rate_bp": validation.ratio_bp("downloaded", done, "finished", finished),
        "expiring_access": expiring,
    }
