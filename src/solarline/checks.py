"""Reconciliation checks: declared as data, run by one runner.

Each check is a query returning offending rows; an empty result is a
pass. Checks catch drift between records that single-record
invariants cannot see, such as quote lines that no longer sum to the
quoted subtotal after an edit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from solarline.store import Store
from solarline.validation import parse_date


@dataclass(frozen=True)
class Check:
    name: str
    description: str
    sql: str
    needs_as_of: bool = False


CHECKS: tuple[Check, ...] = (
    Check(
        "quote_lines_vs_subtotal",
        "Included quote lines sum to the quote subtotal",
        """
        SELECT q.id AS record_id, q.subtotal_cents AS expected,
               COALESCE(SUM(l.line_total_cents), 0) AS actual
        FROM quote q
        LEFT JOIN quote_line l ON l.quote_id = q.id AND l.state = 'included'
        WHERE q.state IN ('sent', 'accepted')
        GROUP BY q.id
        HAVING expected != actual
        """,
    ),
    Check(
        "invoice_payments_vs_total",
        "Paid invoices have cleared payments covering the total",
        """
        SELECT i.id AS record_id, i.total_cents AS expected,
               COALESCE(SUM(p.amount_cents), 0) AS actual
        FROM invoice i
        LEFT JOIN payment p ON p.invoice_id = i.id AND p.state = 'cleared'
        WHERE i.state = 'paid'
        GROUP BY i.id
        HAVING actual < expected
        """,
    ),
    Check(
        "milestone_shares_whole",
        "Project milestone shares sum to at most 100 percent",
        """
        SELECT project_id AS record_id, 10000 AS expected,
               SUM(share_bp) AS actual
        FROM milestone WHERE state != 'cancelled'
        GROUP BY project_id
        HAVING actual > expected
        """,
    ),
    Check(
        "stock_balance_non_negative",
        "No spare part has a negative stock balance",
        """
        SELECT part_id AS record_id, 0 AS expected,
               SUM(quantity_delta) AS actual
        FROM stock_movement WHERE state IN ('recorded', 'verified')
        GROUP BY part_id
        HAVING actual < 0
        """,
    ),
    Check(
        "warranty_expired_still_active",
        "Active warranties have not passed their expiry date",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM warranty
        WHERE state IN ('active', 'claim_open') AND expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "permit_expired_still_approved",
        "Approved permits have not passed their expiry date",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM permit
        WHERE state = 'approved' AND expires_on IS NOT NULL AND expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "project_progress_complete",
        "Complete projects report 100 percent progress",
        """
        SELECT id AS record_id, 10000 AS expected, progress_bp AS actual
        FROM project WHERE state = 'complete' AND progress_bp != 10000
        """,
    ),
    Check(
        "telemetry_rows_accepted_within_received",
        "Accepted telemetry rows never exceed received rows",
        """
        SELECT id AS record_id, rows_received AS expected,
               rows_accepted AS actual
        FROM telemetry_import WHERE rows_accepted > rows_received
        """,
    ),
    Check(
        "contract_expired_still_active",
        "Active service contracts have not passed their end date",
        """
        SELECT id AS record_id, ends_on AS expected, ? AS actual
        FROM service_contract
        WHERE state = 'active' AND ends_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "training_expired_still_verified",
        "Verified training has not passed its expiry date",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM training_record
        WHERE state = 'verified' AND expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "ppe_inspection_overdue",
        "Issued PPE has not passed its inspection due date",
        """
        SELECT id AS record_id, inspection_due_on AS expected, ? AS actual
        FROM ppe_item
        WHERE state = 'issued' AND inspection_due_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "purchase_lines_vs_subtotal",
        "Purchase lines sum to the order subtotal",
        """
        SELECT o.id AS record_id, o.subtotal_cents AS expected,
               COALESCE(SUM(l.line_total_cents), 0) AS actual
        FROM purchase_order o
        LEFT JOIN purchase_line l ON l.order_id = o.id AND l.state != 'cancelled'
        WHERE o.state IN ('sent', 'acknowledged', 'part_received', 'received')
        GROUP BY o.id
        HAVING expected != actual
        """,
    ),
    Check(
        "sla_credit_without_shortfall",
        "SLA credits only price a measured shortfall",
        """
        SELECT id AS record_id, target_availability_bp AS expected,
               measured_availability_bp AS actual
        FROM sla_credit
        WHERE state IN ('raised', 'approved', 'applied')
          AND measured_availability_bp >= target_availability_bp
        """,
    ),
    Check(
        "goods_receipts_exceed_ordered",
        "Verified receipts never exceed ordered units",
        """
        SELECT o.id AS record_id,
               (SELECT COALESCE(SUM(quantity), 0) FROM purchase_line
                WHERE order_id = o.id AND state != 'cancelled') AS expected,
               COALESCE(SUM(g.units_received), 0) AS actual
        FROM purchase_order o
        JOIN goods_receipt g ON g.order_id = o.id AND g.state = 'verified'
        GROUP BY o.id
        HAVING actual > expected
        """,
    ),
    Check(
        "crew_double_booked",
        "Crews are not booked on overlapping assignments",
        """
        SELECT a.crew_id AS record_id, a.id AS expected, b.id AS actual
        FROM assignment a
        JOIN assignment b ON b.crew_id = a.crew_id AND b.id > a.id
        WHERE a.state IN ('booked', 'on_site')
          AND b.state IN ('booked', 'on_site')
          AND a.starts_on <= b.ends_on AND b.starts_on <= a.ends_on
        """,
    ),
    Check(
        "incident_open_stale",
        "Open incidents are not left stale beyond ninety days",
        """
        SELECT id AS record_id, occurred_on AS expected, ? AS actual
        FROM incident_report
        WHERE state IN ('reported', 'investigating', 'actions_open')
          AND occurred_on < date(?, '-90 days')
        """,
        needs_as_of=True,
    ),
    Check(
        "renewal_on_expired_contract",
        "Offered renewals sit on live contracts",
        """
        SELECT r.id AS record_id, c.state AS expected, r.state AS actual
        FROM contract_renewal r
        JOIN service_contract c ON c.id = r.contract_id
        WHERE r.state = 'offered' AND c.state IN ('expired', 'cancelled')
        """,
    ),
    Check(
        "guarantee_period_elapsed_unmeasured",
        "Elapsed guarantee periods carry a measurement",
        """
        SELECT id AS record_id, assessed_on AS expected, ? AS actual
        FROM performance_guarantee
        WHERE state IN ('promised', 'measuring') AND assessed_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "ppe_issued_to_expired_training",
        "Issued PPE holders hold verified training",
        """
        SELECT p.id AS record_id, p.staff_id AS expected, p.state AS actual
        FROM ppe_item p
        WHERE p.state = 'issued'
          AND NOT EXISTS (
              SELECT 1 FROM training_record t
              WHERE t.staff_id = p.staff_id AND t.state = 'verified'
          )
        """,
    ),
    Check(
        "open_alert_without_fault",
        "Escalated alerts carry a fault ticket",
        """
        SELECT id AS record_id, state AS expected, fault_ticket_id AS actual
        FROM monitoring_alert
        WHERE state = 'escalated' AND fault_ticket_id IS NULL
        """,
    ),
    Check(
        "project_without_manager_training",
        "Installing projects have a trained manager",
        """
        SELECT p.id AS record_id, p.manager_id AS expected, p.state AS actual
        FROM project p
        WHERE p.state IN ('installing', 'commissioning')
          AND NOT EXISTS (
              SELECT 1 FROM training_record t
              WHERE t.staff_id = p.manager_id AND t.state = 'verified'
          )
        """,
    ),
    Check(
        "assessment_over_cover_limit",
        "Assessed value stays within the warranty cover limit",
        """
        SELECT a.id AS record_id, w.cover_limit_cents AS expected,
               a.assessed_value_cents AS actual
        FROM claim_assessment a
        JOIN warranty w ON w.id = a.warranty_id
        WHERE a.state IN ('issued', 'disputed', 'settled')
          AND a.assessed_value_cents > w.cover_limit_cents
        """,
    ),
    Check(
        "shipment_delivered_rma_open",
        "Delivered inbound shipments have replaced or closed RMAs",
        """
        SELECT s.id AS record_id, 'replaced' AS expected, r.state AS actual
        FROM rma_shipment s
        JOIN rma r ON r.id = s.rma_id
        WHERE s.direction = 'inbound' AND s.state = 'delivered'
          AND r.state NOT IN ('replaced', 'closed')
        """,
    ),
    Check(
        "shipment_overdue_in_transit",
        "In-transit shipments have not passed their expected date",
        """
        SELECT id AS record_id, expected_on AS expected, ? AS actual
        FROM rma_shipment
        WHERE state = 'in_transit' AND expected_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "dispatch_reserve_floor_breach",
        "Executed discharges respect the schedule reserve floor",
        """
        SELECT e.id AS record_id, s.reserve_floor_bp AS expected,
               e.ending_soc_bp AS actual
        FROM dispatch_event e
        JOIN dispatch_schedule s ON s.id = e.schedule_id
        WHERE e.state = 'executed' AND e.direction = 'discharge'
          AND e.ending_soc_bp < s.reserve_floor_bp
        """,
    ),
    Check(
        "dispatch_schedule_expired_active",
        "Active dispatch schedules have not passed their validity end",
        """
        SELECT id AS record_id, valid_until AS expected, ? AS actual
        FROM dispatch_schedule
        WHERE state = 'active' AND valid_until < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "portal_access_expired_active",
        "Active portal grants have not passed their expiry date",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM portal_access
        WHERE state = 'active' AND expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "portal_export_period_inverted",
        "Portal export periods end on or after they start",
        """
        SELECT id AS record_id, period_start AS expected, period_end AS actual
        FROM portal_export
        WHERE period_end < period_start
        """,
    ),
    Check(
        "cleaning_completed_without_measure",
        "Completed cleaning visits carry an after-soiling measure",
        """
        SELECT id AS record_id, 'measure' AS expected, 'missing' AS actual
        FROM cleaning_visit
        WHERE state IN ('completed', 'verified') AND soiling_after_bp IS NULL
        """,
    ),
    Check(
        "vegetation_survey_overdue",
        "Vegetation surveys are renewed before their next survey date",
        """
        SELECT id AS record_id, next_survey_on AS expected, ? AS actual
        FROM vegetation_survey
        WHERE state IN ('issued', 'action_open') AND next_survey_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "import_run_counts_balance",
        "Finished import runs account for every received row",
        """
        SELECT id AS record_id, rows_received AS expected,
               rows_imported + rows_quarantined AS actual
        FROM import_run
        WHERE state IN ('completed', 'partial', 'failed')
          AND rows_imported + rows_quarantined != rows_received
        """,
    ),
    Check(
        "quarantine_without_run",
        "Quarantined rows belong to a recorded import run",
        """
        SELECT q.id AS record_id, q.run_id AS expected, 'missing' AS actual
        FROM quarantine_record q
        LEFT JOIN import_run r ON r.id = q.run_id
        WHERE r.id IS NULL
        """,
    ),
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


def run_checks(store: Store, as_of: str) -> dict[str, Any]:
    day = parse_date("as_of", as_of)
    results: list[dict[str, Any]] = []
    failures = 0
    for check in CHECKS:
        params = (day, day) if check.needs_as_of else ()
        rows = store.query(check.sql, params)
        failures += len(rows)
        results.append(
            {
                "check": check.name,
                "description": check.description,
                "status": "fail" if rows else "pass",
                "offenders": rows,
            }
        )
    return {"as_of": day, "failures": failures, "checks": results}
