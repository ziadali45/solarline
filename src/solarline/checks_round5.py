"""Round-five reconciliation checks: community energy and charging.

Declared as data like the earlier checks; the runner in checks.py
assembles every registry so a check is stated once and run by the
same code path.  Each query returns only contradicting rows.
"""

from __future__ import annotations

from solarline.checkspec import Check

CHECKS_ROUND5: tuple[Check, ...] = (
    Check(
        "allocation_exceeds_generation",
        "Allocated energy never exceeds generated energy",
        """
        SELECT id AS record_id, generated_wh AS expected,
               allocated_wh AS actual
        FROM allocation_period
        WHERE allocated_wh > generated_wh
        """,
    ),
    Check(
        "allocation_period_inverted",
        "Allocation periods end on or after they start",
        """
        SELECT id AS record_id, period_start AS expected,
               period_end AS actual
        FROM allocation_period
        WHERE period_end < period_start
        """,
    ),
    Check(
        "member_allocation_oversubscribed",
        "Active member allocations fit the whole community",
        """
        SELECT community_id AS record_id, 10000 AS expected,
               SUM(allocation_bp) AS actual
        FROM community_member
        WHERE state = 'active'
        GROUP BY community_id
        HAVING SUM(allocation_bp) > 10000
        """,
    ),
    Check(
        "member_bill_due_before_issue",
        "Member bills fall due on or after they are issued",
        """
        SELECT id AS record_id, issued_on AS expected, due_on AS actual
        FROM member_bill
        WHERE due_on < issued_on
        """,
    ),
    Check(
        "paid_member_bill_without_day",
        "Paid member bills record the payment day",
        """
        SELECT id AS record_id, 'paid_on' AS expected, 'missing' AS actual
        FROM member_bill
        WHERE state = 'paid' AND paid_on IS NULL
        """,
    ),
    Check(
        "active_charge_point_unrated",
        "Active charge points state a positive rated power",
        """
        SELECT id AS record_id, 1 AS expected, rated_w AS actual
        FROM charge_point
        WHERE state = 'active' AND rated_w <= 0
        """,
    ),
    Check(
        "charging_tariff_period_inverted",
        "Charging tariffs end on or after they start",
        """
        SELECT id AS record_id, valid_from AS expected,
               valid_until AS actual
        FROM charging_tariff
        WHERE valid_until < valid_from
        """,
    ),
    Check(
        "billed_session_without_energy",
        "Billed sessions delivered some energy",
        """
        SELECT id AS record_id, 1 AS expected, energy_wh AS actual
        FROM charging_session
        WHERE state = 'billed' AND energy_wh <= 0
        """,
    ),
)
