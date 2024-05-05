"""Round-four reconciliation checks: CRM, asset registry, tariff.

Declared as data like the core checks; the runner in checks.py
assembles both registries so a check is stated once and run by
the same code path.
"""

from __future__ import annotations

from solarline.checkspec import Check

CHECKS_ROUND4: tuple[Check, ...] = (
    Check(
        "campaign_spend_over_budget",
        "Campaign spend never exceeds the stated budget",
        """
        SELECT id AS record_id, budget_cents AS expected,
               spent_cents AS actual
        FROM campaign
        WHERE spent_cents > budget_cents
        """,
    ),
    Check(
        "campaign_period_inverted",
        "Campaign periods end on or after they start",
        """
        SELECT id AS record_id, starts_on AS expected, ends_on AS actual
        FROM campaign
        WHERE ends_on < starts_on
        """,
    ),
    Check(
        "converted_lead_without_opportunity",
        "Converted leads have an opportunity to show for it",
        """
        SELECT l.id AS record_id, 'opportunity' AS expected,
               'missing' AS actual
        FROM lead l
        LEFT JOIN opportunity o ON o.lead_id = l.id
        WHERE l.state = 'converted' AND o.id IS NULL
        """,
    ),
    Check(
        "activity_done_without_outcome",
        "Completed sales activities record what happened",
        """
        SELECT id AS record_id, 'outcome' AS expected, 'missing' AS actual
        FROM sales_activity
        WHERE state = 'done'
          AND (outcome IS NULL OR TRIM(outcome) = '')
        """,
    ),
    Check(
        "transfer_completed_asset_at_destination",
        "Completed transfers leave the asset at the destination site",
        """
        SELECT t.id AS record_id, t.to_site_id AS expected,
               a.site_id AS actual
        FROM asset_transfer t
        JOIN installed_asset a ON a.id = t.asset_id
        WHERE t.state = 'completed' AND a.site_id != t.to_site_id
        """,
    ),
    Check(
        "retirement_completed_asset_removed",
        "Completed retirements leave the asset removed",
        """
        SELECT r.id AS record_id, 'removed' AS expected, a.state AS actual
        FROM asset_retirement r
        JOIN installed_asset a ON a.id = r.asset_id
        WHERE r.state = 'completed' AND a.state != 'removed'
        """,
    ),
    Check(
        "valuation_single_issued_per_asset",
        "At most one issued valuation stands per asset",
        """
        SELECT asset_id AS record_id, 1 AS expected, COUNT(*) AS actual
        FROM asset_valuation
        WHERE state = 'issued'
        GROUP BY asset_id
        HAVING actual > expected
        """,
    ),
    Check(
        "component_on_removed_asset",
        "Live components do not sit on removed assets",
        """
        SELECT c.id AS record_id, 'live asset' AS expected, a.state AS actual
        FROM asset_component c
        JOIN installed_asset a ON a.id = c.asset_id
        WHERE c.state IN ('in_service', 'degraded', 'failed')
          AND a.state IN ('replaced', 'removed')
        """,
    ),
    Check(
        "tariff_single_active_plan_per_customer",
        "At most one active tariff plan stands per customer",
        """
        SELECT customer_id AS record_id, 1 AS expected, COUNT(*) AS actual
        FROM tariff_plan
        WHERE state = 'active'
        GROUP BY customer_id
        HAVING actual > expected
        """,
    ),
    Check(
        "tariff_period_window_inverted",
        "Tariff period windows end after they start",
        """
        SELECT id AS record_id, starts_minute AS expected,
               ends_minute AS actual
        FROM tariff_period
        WHERE ends_minute <= starts_minute
        """,
    ),
    Check(
        "optimisation_issued_without_saving",
        "Issued optimisation runs beat their baseline",
        """
        SELECT id AS record_id, baseline_cost_cents AS expected,
               optimised_cost_cents AS actual
        FROM optimisation_run
        WHERE state IN ('issued', 'accepted')
          AND optimised_cost_cents >= baseline_cost_cents
        """,
    ),
    Check(
        "commitment_judged_without_measurement",
        "Judged commitments carry a measured figure",
        """
        SELECT id AS record_id, 'measured' AS expected, 'missing' AS actual
        FROM savings_commitment
        WHERE state IN ('met', 'missed') AND measured_saving_cents IS NULL
        """,
    ),
)
