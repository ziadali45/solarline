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
    Check(
        "policy_period_inverted",
        "Insurance policies end after they start",
        """
        SELECT id AS record_id, starts_on AS expected, ends_on AS actual
        FROM insurance_policy WHERE ends_on <= starts_on
        """,
    ),
    Check(
        "active_policy_without_cover",
        "Active policies state a positive sum insured",
        """
        SELECT id AS record_id, 1 AS expected, sum_insured_cents AS actual
        FROM insurance_policy
        WHERE state = 'active' AND sum_insured_cents <= 0
        """,
    ),
    Check(
        "claim_incident_outside_policy",
        "Claim incidents fall inside the policy period",
        """
        SELECT c.id AS record_id, p.starts_on AS expected,
               c.incident_on AS actual
        FROM claim_notice c JOIN insurance_policy p ON p.id = c.policy_id
        WHERE c.incident_on < p.starts_on OR c.incident_on >= p.ends_on
        """,
    ),
    Check(
        "claim_payments_exceed_cover",
        "Paid claim amounts fit the sum insured",
        """
        SELECT c.id AS record_id, p.sum_insured_cents AS expected,
               SUM(pay.amount_cents) AS actual
        FROM claim_notice c
        JOIN insurance_policy p ON p.id = c.policy_id
        JOIN claim_payment pay ON pay.claim_id = c.id
        WHERE pay.state = 'paid' AND pay.kind != 'recovery'
        GROUP BY c.id
        HAVING SUM(pay.amount_cents) > p.sum_insured_cents
        """,
    ),
    Check(
        "paid_claim_payment_without_day",
        "Paid claim payments record the payment day",
        """
        SELECT id AS record_id, 'paid_on' AS expected, 'missing' AS actual
        FROM claim_payment WHERE state = 'paid' AND paid_on IS NULL
        """,
    ),
    Check(
        "campaign_patched_exceeds_total",
        "Patched devices fit the campaign scope",
        """
        SELECT id AS record_id, devices_total AS expected,
               devices_patched AS actual
        FROM patch_campaign WHERE devices_patched > devices_total
        """,
    ),
    Check(
        "completed_campaign_incomplete",
        "Completed campaigns patched every device in scope",
        """
        SELECT id AS record_id, devices_total AS expected,
               devices_patched AS actual
        FROM patch_campaign
        WHERE state = 'completed' AND devices_patched != devices_total
        """,
    ),
    Check(
        "access_review_revoked_exceeds_reviewed",
        "Revoked accounts fit accounts reviewed",
        """
        SELECT id AS record_id, accounts_reviewed AS expected,
               accounts_revoked AS actual
        FROM access_review WHERE accounts_revoked > accounts_reviewed
        """,
    ),
    Check(
        "vendor_tier_score_mismatch",
        "Approved vendor tiers agree with assessed scores",
        """
        SELECT id AS record_id,
               CASE WHEN score_bp >= 8000 THEN 'low'
                    WHEN score_bp >= 6000 THEN 'medium'
                    WHEN score_bp >= 4000 THEN 'high'
                    ELSE 'critical' END AS expected,
               tier AS actual
        FROM vendor_risk_assessment
        WHERE state = 'approved' AND tier !=
               CASE WHEN score_bp >= 8000 THEN 'low'
                    WHEN score_bp >= 6000 THEN 'medium'
                    WHEN score_bp >= 4000 THEN 'high'
                    ELSE 'critical' END
        """,
    ),
    Check(
        "released_firmware_short_checksum",
        "Released firmware states a verifiable checksum",
        """
        SELECT id AS record_id, 16 AS expected,
               LENGTH(checksum) AS actual
        FROM firmware_release
        WHERE state = 'released' AND LENGTH(checksum) < 16
        """,
    ),
)
