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
    Check(
        "timesheet_overtime_exceeds_worked",
        "Overtime fits inside minutes worked",
        """
        SELECT id AS record_id, minutes_worked AS expected,
               overtime_minutes AS actual
        FROM timesheet WHERE overtime_minutes > minutes_worked
        """,
    ),
    Check(
        "approved_timesheet_without_minutes",
        "Approved timesheets record worked minutes",
        """
        SELECT id AS record_id, 1 AS expected, minutes_worked AS actual
        FROM timesheet
        WHERE state IN ('approved', 'paid') AND minutes_worked <= 0
        """,
    ),
    Check(
        "reimbursed_expense_without_receipt",
        "Reimbursed expenses state their receipt",
        """
        SELECT id AS record_id, 'receipt_ref' AS expected,
               'missing' AS actual
        FROM expense_claim
        WHERE state = 'reimbursed' AND receipt_ref IS NULL
        """,
    ),
    Check(
        "active_vehicle_mot_lapsed",
        "Active vehicles have MOT in date",
        """
        SELECT id AS record_id, mot_due_on AS expected, ? AS actual
        FROM vehicle WHERE state = 'active' AND mot_due_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "approved_subcontractor_insurance_lapsed",
        "Approved subcontractors hold live insurance",
        """
        SELECT id AS record_id, insurance_expires_on AS expected,
               ? AS actual
        FROM subcontractor
        WHERE state = 'approved' AND insurance_expires_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "certificate_period_inverted",
        "Calibration certificates fall due after calibration",
        """
        SELECT id AS record_id, calibrated_on AS expected,
               due_on AS actual
        FROM calibration_certificate WHERE due_on <= calibrated_on
        """,
    ),
    Check(
        "tool_out_with_lapsed_calibration",
        "Checked-out tools hold calibration in date",
        """
        SELECT id AS record_id, calibration_due_on AS expected,
               ? AS actual
        FROM tool_asset
        WHERE state = 'checked_out' AND calibration_due_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "issued_structural_failed_verdict",
        "Issued structural assessments did not fail",
        """
        SELECT id AS record_id, 'pass_or_marginal' AS expected,
               verdict AS actual
        FROM structural_assessment
        WHERE state = 'issued' AND verdict = 'fail'
        """,
    ),
    Check(
        "lab_test_reported_without_unit",
        "Reported lab tests state their measured unit",
        """
        SELECT id AS record_id, 'unit' AS expected, 'missing' AS actual
        FROM lab_test WHERE state = 'reported' AND TRIM(unit) = ''
        """,
    ),
    Check(
        "noise_verdict_against_limit",
        "Reported noise verdicts agree with measured levels",
        """
        SELECT id AS record_id,
               CASE WHEN measured_db_x10 > limit_db_x10 THEN 'fail'
                    WHEN measured_db_x10 > limit_db_x10 - 20 THEN 'marginal'
                    ELSE 'pass' END AS expected,
               verdict AS actual
        FROM noise_assessment
        WHERE state = 'reported' AND verdict !=
               CASE WHEN measured_db_x10 > limit_db_x10 THEN 'fail'
                    WHEN measured_db_x10 > limit_db_x10 - 20 THEN 'marginal'
                    ELSE 'pass' END
        """,
    ),
    Check(
        "biodiversity_completed_without_day",
        "Completed biodiversity actions record delivery day",
        """
        SELECT id AS record_id, 'completed_on' AS expected,
               'missing' AS actual
        FROM biodiversity_action
        WHERE state = 'completed' AND completed_on IS NULL
        """,
    ),
    Check(
        "issued_habitat_without_species",
        "Issued habitat surveys counted species",
        """
        SELECT id AS record_id, 1 AS expected, species_count AS actual
        FROM habitat_survey
        WHERE state = 'issued' AND species_count <= 0
        """,
    ),
    Check(
        "aviation_glare_not_failed",
        "Aviation glare minutes earn a fail verdict",
        """
        SELECT id AS record_id, 'fail' AS expected, verdict AS actual
        FROM glare_assessment
        WHERE state = 'reported' AND receptor_kind = 'aviation'
          AND minutes_per_year > 0 AND verdict != 'fail'
        """,
    ),
    Check(
        "recycling_recovery_exceeds_input",
        "Processed recycling recovers no more than was sent",
        """
        SELECT id AS record_id, mass_in_kg AS expected,
               mass_recovered_kg AS actual
        FROM recycling_batch
        WHERE state = 'processed' AND mass_recovered_kg > mass_in_kg
        """,
    ),
    Check(
        "decommissioning_restoration_inverted",
        "Approved plans restore after work starts",
        """
        SELECT id AS record_id, planned_start_on AS expected,
               restoration_due_on AS actual
        FROM decommissioning_plan
        WHERE state != 'draft'
          AND restoration_due_on <= planned_start_on
        """,
    ),
    Check(
        "settled_recovery_without_proceeds",
        "Settled material recovery states proceeds",
        """
        SELECT id AS record_id, 1 AS expected, proceeds_cents AS actual
        FROM material_recovery_record
        WHERE state = 'settled' AND proceeds_cents <= 0
        """,
    ),
    Check(
        "received_waste_without_destination",
        "Received waste notes name their destination",
        """
        SELECT id AS record_id, 'destination' AS expected,
               'missing' AS actual
        FROM waste_transfer_note
        WHERE state = 'received' AND TRIM(destination) = ''
        """,
    ),
    Check(
        "closed_finding_unverified_action",
        "Closed findings have every action verified",
        """
        SELECT f.id AS record_id, 'verified' AS expected,
               a.state AS actual
        FROM audit_finding f
        JOIN corrective_action a ON a.finding_id = f.id
        WHERE f.state = 'closed' AND a.state != 'verified'
        """,
    ),
    Check(
        "verified_action_without_evidence",
        "Verified corrective actions state evidence",
        """
        SELECT id AS record_id, 'evidence_ref' AS expected,
               'missing' AS actual
        FROM corrective_action
        WHERE state = 'verified'
          AND (evidence_ref IS NULL OR TRIM(evidence_ref) = '')
        """,
    ),
    Check(
        "finding_due_before_raised",
        "Audit findings fall due after they are raised",
        """
        SELECT id AS record_id, raised_on AS expected,
               due_on AS actual
        FROM audit_finding WHERE due_on <= raised_on
        """,
    ),
    Check(
        "completed_programme_open_major",
        "Completed programmes hold no open major finding",
        """
        SELECT f.id AS record_id, 'closed' AS expected,
               f.state AS actual
        FROM audit_finding f
        JOIN audit_programme p ON p.id = f.programme_id
        WHERE p.state = 'completed' AND f.severity = 'major'
          AND f.state != 'closed'
        """,
    ),
    Check(
        "flown_over_wind_limit",
        "Flown drone flights stayed inside the wind limit",
        """
        SELECT id AS record_id, 100 AS expected,
               wind_ms_x10 AS actual
        FROM drone_flight
        WHERE state = 'flown' AND wind_ms_x10 > 100
        """,
    ),
    Check(
        "delivered_survey_below_coverage",
        "Delivered surveys met minimum coverage",
        """
        SELECT id AS record_id, 9500 AS expected,
               coverage_bp AS actual
        FROM thermography_survey
        WHERE state = 'delivered' AND coverage_bp < 9500
        """,
    ),
    Check(
        "hot_spots_exceed_modules_scanned",
        "Hot spots never exceed modules scanned",
        """
        SELECT id AS record_id, modules_scanned AS expected,
               hot_spots AS actual
        FROM thermography_survey WHERE hot_spots > modules_scanned
        """,
    ),
    Check(
        "sent_imagery_without_checksum",
        "Sent imagery states a verifiable checksum",
        """
        SELECT id AS record_id, 12 AS expected,
               LENGTH(TRIM(checksum)) AS actual
        FROM imagery_delivery
        WHERE state IN ('sent', 'acknowledged')
          AND LENGTH(TRIM(checksum)) < 12
        """,
    ),
    Check(
        "buy_orders_after_last_day",
        "Approved buys order before the last order day",
        """
        SELECT b.id AS record_id, n.last_order_on AS expected,
               b.order_by_on AS actual
        FROM last_time_buy b
        JOIN obsolescence_notice n ON n.id = b.notice_id
        WHERE b.state IN ('approved', 'ordered', 'received')
          AND b.order_by_on > n.last_order_on
        """,
    ),
    Check(
        "notice_last_order_before_notice",
        "Last order days follow their notices",
        """
        SELECT id AS record_id, notice_on AS expected,
               last_order_on AS actual
        FROM obsolescence_notice WHERE last_order_on <= notice_on
        """,
    ),
    Check(
        "effective_supersession_incompatible",
        "Effective supersessions state a compatibility path",
        """
        SELECT id AS record_id, 'compatible' AS expected,
               compatibility AS actual
        FROM supersession
        WHERE state = 'effective' AND compatibility = 'none'
        """,
    ),
    Check(
        "issued_forecast_without_base",
        "Issued spare forecasts state an installed base",
        """
        SELECT id AS record_id, 1 AS expected,
               installed_base AS actual
        FROM spare_forecast
        WHERE state = 'issued' AND installed_base <= 0
        """,
    ),
    Check(
        "laydown_used_over_capacity",
        "Laydown usage stays inside stated capacity",
        """
        SELECT id AS record_id, capacity_m2 AS expected,
               used_m2 AS actual
        FROM laydown_area WHERE used_m2 > capacity_m2
        """,
    ),
    Check(
        "delivery_over_plan_mass",
        "Booked deliveries stay inside the traffic plan cap",
        """
        SELECT d.id AS record_id, p.max_vehicle_kg AS expected,
               d.vehicle_kg AS actual
        FROM delivery_booking d
        JOIN traffic_management_plan p
          ON p.site_id = d.site_id AND p.state = 'approved'
        WHERE d.state != 'cancelled'
          AND d.vehicle_kg > p.max_vehicle_kg
        """,
    ),
    Check(
        "moved_load_without_escort",
        "Moved abnormal loads state their escort",
        """
        SELECT id AS record_id, 'escort_ref' AS expected,
               'missing' AS actual
        FROM abnormal_load
        WHERE state = 'moved'
          AND (escort_ref IS NULL OR TRIM(escort_ref) = '')
        """,
    ),
    Check(
        "laydown_window_inverted",
        "Laydown areas release after they become available",
        """
        SELECT id AS record_id, available_from AS expected,
               available_until AS actual
        FROM laydown_area WHERE available_until <= available_from
        """,
    ),
    Check(
        "in_use_track_unrated",
        "Tracks in use state a load rating",
        """
        SELECT id AS record_id, 1 AS expected,
               load_rating_kg AS actual
        FROM access_track
        WHERE state = 'in_use' AND load_rating_kg <= 0
        """,
    ),
)
