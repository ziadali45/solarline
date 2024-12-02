"""Land books: lease rent exposure, easements and bond cover."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def land_book(store: store.Store, as_of: str) -> Book:
    """Live leases with annual rent, break days and review pipeline."""
    day = validation.parse_date("as_of", as_of)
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
        (day,),
    )
    reviews = store.query(
        "SELECT id, lease_id, review_on, current_rent_cents, proposed_rent_cents, state "
        "FROM rent_review WHERE state IN ('scheduled', 'proposed', 'agreed') "
        "ORDER BY review_on"
    )
    return {
        "as_of": day,
        "leases": leases,
        "lease_count": int(totals.get("leases") or 0),
        "live_leases": int(totals.get("live") or 0),
        "live_rent_cents": int(totals.get("live_rent_cents") or 0),
        "breaks_passed_unserved": int(totals.get("breaks_passed") or 0),
        "open_reviews": reviews,
    }


def easement_book(store: store.Store, as_of: str) -> Book:
    """Easements by kind with registered share and lapsing corridors."""
    day = validation.parse_date("as_of", as_of)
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
    total = int(totals.get("total") or 0)
    registered = int(totals.get("registered") or 0)
    lapsing = store.query(
        "SELECT id, site_id, beneficiary, kind, expires_on FROM easement "
        "WHERE state IN ('granted', 'registered') AND expires_on IS NOT NULL "
        "AND expires_on < ? ORDER BY expires_on",
        (day,),
    )
    return {
        "as_of": day,
        "by_kind": rows,
        "easement_count": total,
        "registered": registered,
        "registered_bp": validation.ratio_bp("registered", registered, "total", total),
        "lapsed_by_date": lapsing,
    }


def bond_book(store: store.Store, as_of: str) -> Book:
    """Reinstatement bonds with live cover against leased sites."""
    day = validation.parse_date("as_of", as_of)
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
        (day,),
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
        "as_of": day,
        "bonds": bonds,
        "bond_count": int(totals.get("bonds") or 0),
        "active_cover_cents": int(totals.get("active_cover_cents") or 0),
        "expired_but_active": int(totals.get("expired_but_active") or 0),
        "leases_without_bond": uncovered,
    }
