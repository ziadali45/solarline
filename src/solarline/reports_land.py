"""Land books: lease rent exposure, easements and bond cover."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def land_book(store: store.Store, as_of: str) -> Book:
    """Live leases with annual rent, break days and review pipeline."""
    leases = store.query(
        """
        SELECT l.id, l.site_id, l.landlord, l.parcel_ref, l.state,
               l.annual_rent_cents, l.indexation_bp, l.ends_on, l.break_on,
               COUNT(r.id) AS open_reviews
        FROM land_lease l
        LEFT JOIN rent_review r ON r.lease_id = l.id
          AND r.state IN ('scheduled', 'proposed', 'agreed')
        GROUP BY l.id ORDER BY l.ends_on
        """
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS leases, "
        "SUM(CASE WHEN state IN ('active', 'break_served') THEN 1 ELSE 0 END) AS live, "
        "COALESCE(SUM(CASE WHEN state IN ('active', 'break_served') "
        "THEN annual_rent_cents ELSE 0 END), 0) AS live_rent_cents, "
        "SUM(CASE WHEN state = 'active' AND break_on IS NOT NULL AND break_on < ? "
        "THEN 1 ELSE 0 END) AS breaks_passed FROM land_lease",
        (validation.parse_date("as_of", as_of),),
    )
    reviews = store.query(
        "SELECT id, lease_id, review_on, current_rent_cents, proposed_rent_cents, state "
        "FROM rent_review WHERE state IN ('scheduled', 'proposed', 'agreed') "
        "ORDER BY review_on"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "leases": leases,
        "lease_count": validation.int_or_zero(totals, "leases"),
        "live_leases": validation.int_or_zero(totals, "live"),
        "live_rent_cents": validation.int_or_zero(totals, "live_rent_cents"),
        "breaks_passed_unserved": validation.int_or_zero(totals, "breaks_passed"),
        "open_reviews": reviews,
    }


def easement_book(store: store.Store, as_of: str) -> Book:
    """Easements by kind with registered share and lapsing corridors."""
    rows = store.query(
        """
        SELECT kind, COUNT(*) AS easements,
               SUM(CASE WHEN state = 'registered' THEN 1 ELSE 0 END) AS registered,
               COALESCE(SUM(width_mm), 0) AS total_width_mm
        FROM easement WHERE state != 'lapsed'
        GROUP BY kind ORDER BY kind
        """
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS total, "
        "SUM(CASE WHEN state = 'registered' THEN 1 ELSE 0 END) AS registered "
        "FROM easement WHERE state != 'lapsed'"
    )
    total = validation.int_or_zero(totals, "total")
    registered = validation.int_or_zero(totals, "registered")
    lapsing = store.query(
        "SELECT id, site_id, beneficiary, kind, expires_on FROM easement "
        "WHERE state IN ('granted', 'registered') AND expires_on IS NOT NULL "
        "AND expires_on < ? ORDER BY expires_on",
        (validation.parse_date("as_of", as_of),),
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_kind": rows,
        "easement_count": total,
        "registered": registered,
        "registered_bp": validation.ratio_bp("registered", registered, "total", total),
        "lapsed_by_date": lapsing,
    }


def bond_book(store: store.Store, as_of: str) -> Book:
    """Reinstatement bonds with live cover against leased sites."""
    bonds = store.query(
        "SELECT id, site_id, provider, state, amount_cents, expires_on "
        "FROM reinstatement_bond ORDER BY expires_on"
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS bonds, "
        "COALESCE(SUM(CASE WHEN state = 'active' THEN amount_cents ELSE 0 END), 0) "
        "AS active_cover_cents, "
        "SUM(CASE WHEN state = 'active' AND expires_on < ? THEN 1 ELSE 0 END) "
        "AS expired_but_active FROM reinstatement_bond",
        (validation.parse_date("as_of", as_of),),
    )
    uncovered = store.query(
        """
        SELECT l.id, l.site_id, l.parcel_ref FROM land_lease l
        WHERE l.state IN ('active', 'break_served')
          AND NOT EXISTS (
            SELECT 1 FROM reinstatement_bond b
            WHERE b.site_id = l.site_id AND b.state = 'active'
          )
        ORDER BY l.id
        """
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "bonds": bonds,
        "bond_count": validation.int_or_zero(totals, "bonds"),
        "active_cover_cents": validation.int_or_zero(totals, "active_cover_cents"),
        "expired_but_active": validation.int_or_zero(totals, "expired_but_active"),
        "leases_without_bond": uncovered,
    }
