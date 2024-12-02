"""Round-seven reconciliation checks, declared as data.

Each query returns only contradicting rows; the runner in checks.py
assembles every registry so a check is stated once.
"""

from __future__ import annotations

from solarline.checkspec import Check

CHECKS_ROUND7: tuple[Check, ...] = (
    Check(
        "lease_period_inverted",
        "Land leases end after they start",
        """
        SELECT id AS record_id, starts_on AS expected, ends_on AS actual
        FROM land_lease WHERE ends_on <= starts_on
        """,
    ),
    Check(
        "active_lease_without_rent",
        "Live leases state a positive annual rent",
        """
        SELECT id AS record_id, 1 AS expected, annual_rent_cents AS actual
        FROM land_lease
        WHERE state IN ('active', 'break_served') AND annual_rent_cents <= 0
        """,
    ),
    Check(
        "agreed_review_without_rent",
        "Agreed rent reviews record the agreed rent",
        """
        SELECT id AS record_id, 'agreed_rent_cents' AS expected,
               'missing' AS actual
        FROM rent_review
        WHERE state IN ('agreed', 'applied') AND agreed_rent_cents IS NULL
        """,
    ),
    Check(
        "applied_review_rent_drift",
        "Applied reviews match the lease rent they set",
        """
        SELECT r.id AS record_id, r.agreed_rent_cents AS expected,
               l.annual_rent_cents AS actual
        FROM rent_review r JOIN land_lease l ON l.id = r.lease_id
        WHERE r.state = 'applied'
          AND r.agreed_rent_cents != l.annual_rent_cents
        """,
    ),
    Check(
        "bond_expired_but_active",
        "Active bonds have not passed their expiry day",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM reinstatement_bond
        WHERE state = 'active' AND expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "registered_easement_without_width",
        "Registered easements state a corridor width",
        """
        SELECT id AS record_id, 1 AS expected, width_mm AS actual
        FROM easement WHERE state = 'registered' AND width_mm <= 0
        """,
    ),
)
