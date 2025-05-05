"""Round-seven reconciliation checks, declared as data.

Each query returns only contradicting rows; the runner in checks.py
assembles every registry so a check is stated once."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND7: tuple[Check, ...] = checks_from(
    (
        "lease_period_inverted",
        "Land leases end after they start",
        """
        SELECT id AS record_id, starts_on AS expected, ends_on AS actual
        FROM land_lease WHERE ends_on <= starts_on
        """,
    ),
    (
        "active_lease_without_rent",
        "Live leases state a positive annual rent",
        """
        SELECT id AS record_id, 1 AS expected, annual_rent_cents AS actual
        FROM land_lease
        WHERE state IN ('active', 'break_served') AND annual_rent_cents <= 0
        """,
    ),
    (
        "agreed_review_without_rent",
        "Agreed rent reviews record the agreed rent",
        """
        SELECT id AS record_id, 'agreed_rent_cents' AS expected,
        'missing' AS actual
        FROM rent_review
        WHERE state IN ('agreed', 'applied') AND agreed_rent_cents IS NULL
        """,
    ),
    (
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
    (
        "bond_expired_but_active",
        "Active bonds have not passed their expiry day",
        """
        SELECT id AS record_id, expires_on AS expected, ? AS actual
        FROM reinstatement_bond
        WHERE state = 'active' AND expires_on < ?
        """,
        True,
    ),
    (
        "registered_easement_without_width",
        "Registered easements state a corridor width",
        """
        SELECT id AS record_id, 1 AS expected, width_mm AS actual
        FROM easement WHERE state = 'registered' AND width_mm <= 0
        """,
    ),
    (
        "policy_period_inverted",
        "Insurance policies end after they start",
        """
        SELECT id AS record_id, starts_on AS expected, ends_on AS actual
        FROM insurance_policy WHERE ends_on <= starts_on
        """,
    ),
    (
        "active_policy_without_cover",
        "Active policies state a positive sum insured",
        """
        SELECT id AS record_id, 1 AS expected, sum_insured_cents AS actual
        FROM insurance_policy
        WHERE state = 'active' AND sum_insured_cents <= 0
        """,
    ),
    (
        "claim_incident_outside_policy",
        "Claim incidents fall inside the policy period",
        """
        SELECT c.id AS record_id, p.starts_on AS expected,
        c.incident_on AS actual
        FROM claim_notice c JOIN insurance_policy p ON p.id = c.policy_id
        WHERE c.incident_on < p.starts_on OR c.incident_on >= p.ends_on
        """,
    ),
    (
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
    (
        "paid_claim_payment_without_day",
        "Paid claim payments record the payment day",
        """
        SELECT id AS record_id, 'paid_on' AS expected, 'missing' AS actual
        FROM claim_payment WHERE state = 'paid' AND paid_on IS NULL
        """,
    ),
    (
        "campaign_patched_exceeds_total",
        "Patched devices fit the campaign scope",
        """
        SELECT id AS record_id, devices_total AS expected,
        devices_patched AS actual
        FROM patch_campaign WHERE devices_patched > devices_total
        """,
    ),
    (
        "completed_campaign_incomplete",
        "Completed campaigns patched every device in scope",
        """
        SELECT id AS record_id, devices_total AS expected,
        devices_patched AS actual
        FROM patch_campaign
        WHERE state = 'completed' AND devices_patched != devices_total
        """,
    ),
    (
        "access_review_revoked_exceeds_reviewed",
        "Revoked accounts fit accounts reviewed",
        """
        SELECT id AS record_id, accounts_reviewed AS expected,
        accounts_revoked AS actual
        FROM access_review WHERE accounts_revoked > accounts_reviewed
        """,
    ),
    (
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
    (
        "released_firmware_short_checksum",
        "Released firmware states a verifiable checksum",
        """
        SELECT id AS record_id, 16 AS expected,
        LENGTH(checksum) AS actual
        FROM firmware_release
        WHERE state = 'released' AND LENGTH(checksum) < 16
        """,
    ),
    (
        "timesheet_overtime_exceeds_worked",
        "Overtime fits inside minutes worked",
        """
        SELECT id AS record_id, minutes_worked AS expected,
        overtime_minutes AS actual
        FROM timesheet WHERE overtime_minutes > minutes_worked
        """,
    ),
    (
        "approved_timesheet_without_minutes",
        "Approved timesheets record worked minutes",
        """
        SELECT id AS record_id, 1 AS expected, minutes_worked AS actual
        FROM timesheet
        WHERE state IN ('approved', 'paid') AND minutes_worked <= 0
        """,
    ),
    (
        "reimbursed_expense_without_receipt",
        "Reimbursed expenses state their receipt",
        """
        SELECT id AS record_id, 'receipt_ref' AS expected,
        'missing' AS actual
        FROM expense_claim
        WHERE state = 'reimbursed' AND receipt_ref IS NULL
        """,
    ),
    (
        "active_vehicle_mot_lapsed",
        "Active vehicles have MOT in date",
        """
        SELECT id AS record_id, mot_due_on AS expected, ? AS actual
        FROM vehicle WHERE state = 'active' AND mot_due_on < ?
        """,
        True,
    ),
    (
        "approved_subcontractor_insurance_lapsed",
        "Approved subcontractors hold live insurance",
        """
        SELECT id AS record_id, insurance_expires_on AS expected,
        ? AS actual
        FROM subcontractor
        WHERE state = 'approved' AND insurance_expires_on < ?
        """,
        True,
    ),
    (
        "certificate_period_inverted",
        "Calibration certificates fall due after calibration",
        """
        SELECT id AS record_id, calibrated_on AS expected,
        due_on AS actual
        FROM calibration_certificate WHERE due_on <= calibrated_on
        """,
    ),
    (
        "tool_out_with_lapsed_calibration",
        "Checked-out tools hold calibration in date",
        """
        SELECT id AS record_id, calibration_due_on AS expected,
        ? AS actual
        FROM tool_asset
        WHERE state = 'checked_out' AND calibration_due_on < ?
        """,
        True,
    ),
    (
        "issued_structural_failed_verdict",
        "Issued structural assessments did not fail",
        """
        SELECT id AS record_id, 'pass_or_marginal' AS expected,
        verdict AS actual
        FROM structural_assessment
        WHERE state = 'issued' AND verdict = 'fail'
        """,
    ),
    (
        "lab_test_reported_without_unit",
        "Reported lab tests state their measured unit",
        """
        SELECT id AS record_id, 'unit' AS expected, 'missing' AS actual
        FROM lab_test WHERE state = 'reported' AND TRIM(unit) = ''
        """,
    ),
    (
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
    (
        "biodiversity_completed_without_day",
        "Completed biodiversity actions record delivery day",
        """
        SELECT id AS record_id, 'completed_on' AS expected,
        'missing' AS actual
        FROM biodiversity_action
        WHERE state = 'completed' AND completed_on IS NULL
        """,
    ),
    (
        "issued_habitat_without_species",
        "Issued habitat surveys counted species",
        """
        SELECT id AS record_id, 1 AS expected, species_count AS actual
        FROM habitat_survey
        WHERE state = 'issued' AND species_count <= 0
        """,
    ),
    (
        "aviation_glare_not_failed",
        "Aviation glare minutes earn a fail verdict",
        """
        SELECT id AS record_id, 'fail' AS expected, verdict AS actual
        FROM glare_assessment
        WHERE state = 'reported' AND receptor_kind = 'aviation'
        AND minutes_per_year > 0 AND verdict != 'fail'
        """,
    ),
    (
        "recycling_recovery_exceeds_input",
        "Processed recycling recovers no more than was sent",
        """
        SELECT id AS record_id, mass_in_kg AS expected,
        mass_recovered_kg AS actual
        FROM recycling_batch
        WHERE state = 'processed' AND mass_recovered_kg > mass_in_kg
        """,
    ),
    (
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
    (
        "settled_recovery_without_proceeds",
        "Settled material recovery states proceeds",
        """
        SELECT id AS record_id, 1 AS expected, proceeds_cents AS actual
        FROM material_recovery_record
        WHERE state = 'settled' AND proceeds_cents <= 0
        """,
    ),
    (
        "received_waste_without_destination",
        "Received waste notes name their destination",
        """
        SELECT id AS record_id, 'destination' AS expected,
        'missing' AS actual
        FROM waste_transfer_note
        WHERE state = 'received' AND TRIM(destination) = ''
        """,
    ),
    (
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
    (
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
    (
        "finding_due_before_raised",
        "Audit findings fall due after they are raised",
        """
        SELECT id AS record_id, raised_on AS expected,
        due_on AS actual
        FROM audit_finding WHERE due_on <= raised_on
        """,
    ),
)
