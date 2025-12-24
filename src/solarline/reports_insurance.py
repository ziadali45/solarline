"""Insurance books: live cover, claim reserves and payment totals."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def insurance_book(store: store.Store, as_of: str) -> Book:
    """Policies by cover kind with live sums insured and premium."""
    rows = store.query(
        """
        SELECT cover_kind, COUNT(*) AS policies,
               SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active,
               COALESCE(SUM(CASE WHEN state = 'active'
                   THEN sum_insured_cents ELSE 0 END), 0) AS live_cover_cents,
               COALESCE(SUM(CASE WHEN state = 'active'
                   THEN premium_cents ELSE 0 END), 0) AS live_premium_cents
        FROM insurance_policy GROUP BY cover_kind ORDER BY cover_kind
        """
    )
    expiring = store.query(
        "SELECT id, site_id, insurer, policy_number, cover_kind, ends_on "
        "FROM insurance_policy WHERE state = 'active' AND ends_on < ? "
        "ORDER BY ends_on",
        (validation.parse_date("as_of", as_of),),
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS policies, "
        "SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active "
        "FROM insurance_policy"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_cover_kind": rows,
        "policy_count": validation.int_or_zero(totals, "policies"),
        "active_policies": validation.int_or_zero(totals, "active"),
        "expired_but_active": expiring,
    }


def claims_book(store: store.Store, as_of: str) -> Book:
    """Open claims with reserves against payments already made."""
    claims = store.query(
        """
        SELECT c.id, c.policy_id, c.state, c.incident_on, c.notified_on,
               c.reserve_cents,
               COALESCE(SUM(CASE WHEN p.state = 'paid' AND p.kind != 'recovery'
                   THEN p.amount_cents ELSE 0 END), 0) AS paid_cents,
               COALESCE(SUM(CASE WHEN p.state = 'paid' AND p.kind = 'recovery'
                   THEN p.amount_cents ELSE 0 END), 0) AS recovered_cents
        FROM claim_notice c
        LEFT JOIN claim_payment p ON p.claim_id = c.id
        GROUP BY c.id ORDER BY c.notified_on
        """
    )
    for row in claims:
        row["outstanding_cents"] = (
            int(row["reserve_cents"]) - int(row["paid_cents"]) + int(row["recovered_cents"])
        )
    totals = store.aggregate(
        "SELECT COUNT(*) AS claims, "
        "SUM(CASE WHEN state IN ('notified', 'acknowledged', 'investigating') "
        "THEN 1 ELSE 0 END) AS open_claims, "
        "COALESCE(SUM(CASE WHEN state IN ('notified', 'acknowledged', 'investigating') "
        "THEN reserve_cents ELSE 0 END), 0) AS open_reserve_cents "
        "FROM claim_notice"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "claims": claims,
        "claim_count": validation.int_or_zero(totals, "claims"),
        "open_claims": validation.int_or_zero(totals, "open_claims"),
        "open_reserve_cents": validation.int_or_zero(totals, "open_reserve_cents"),
    }
