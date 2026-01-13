"""Literal migration DDL, round-seven era: entity depth areas.

New tables carry real foreign-key references where they point at an
entity.  Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND7: list[Migration] = [
    (
        30,
        entity_tables(
            "land_lease site_id>site landlord:t parcel_ref:t annual_rent_cents:i "
            "indexation_bp:i starts_on:t ends_on:t break_on:t? ~",
            "easement site_id>site beneficiary:t kind:t width_mm:i granted_on:t expires_on:t? ~",
            "rent_review lease_id>land_lease review_on:t current_rent_cents:i "
            "proposed_rent_cents:i agreed_rent_cents:i? ~",
            "reinstatement_bond site_id>site provider:t amount_cents:i issued_on:t expires_on:t ~",
        ),
    ),
    (
        31,
        entity_tables(
            "insurance_policy site_id>site insurer:t policy_number:t cover_kind:t "
            "sum_insured_cents:i deductible_cents:i premium_cents:i starts_on:t ends_on:t ~",
            "policy_endorsement policy_id>insurance_policy kind:t effective_on:t "
            "premium_delta_cents:i new_sum_insured_cents:i? summary:t ~",
            "claim_notice policy_id>insurance_policy incident_on:t notified_on:t "
            "reserve_cents:i description:t ~",
            "claim_payment claim_id>claim_notice kind:t amount_cents:i paid_on:t? ~",
        ),
    ),
    (
        32,
        entity_tables(
            "firmware_release device_kind:t version:t released_on:t checksum:t critical:i ~",
            "patch_campaign release_id>firmware_release site_id>site scheduled_on:t "
            "window_minutes:i devices_total:i devices_patched:i ~",
            "access_review system:t reviewer_id>staff due_on:t accounts_reviewed:i "
            "accounts_revoked:i ~",
            "vendor_risk_assessment supplier_id>supplier assessed_on:t score_bp:i tier:t "
            "next_due_on:t ~",
        ),
    ),
    (
        33,
        entity_tables(
            "subcontractor name:t trade:t contact_email:t insurance_expires_on:t "
            "day_rate_cents:i ~",
            "timesheet staff_id>staff project_id>?project week_starting:t minutes_worked:i "
            "overtime_minutes:i ~",
            "expense_claim staff_id>staff category:t amount_cents:i incurred_on:t receipt_ref:t? ~",
            "vehicle registration:t kind:t odometer_km:i mot_due_on:t insured_until:t ~",
        ),
    ),
    (
        34,
        entity_tables(
            "calibration_certificate instrument:t serial:t calibrated_on:t due_on:t lab:t "
            "result:t ~",
            "lab_test site_id>site sample_ref:t test_kind:t tested_on:t measured_value:i unit:t "
            "verdict:t ~",
            "structural_assessment site_id>site structure_kind:t assessed_on:t design_load_pa:i "
            "reserve_bp:i verdict:t ~",
            "tool_asset name:t serial:t category:t calibration_due_on:t location:t ~",
        ),
    ),
    (
        35,
        entity_tables(
            "habitat_survey site_id>site surveyed_on:t habitat_kind:t condition_bp:i "
            "species_count:i ~",
            "biodiversity_action site_id>site action_kind:t due_on:t area_m2:i completed_on:t? ~",
            "noise_assessment site_id>site assessed_on:t receptor:t measured_db_x10:i "
            "limit_db_x10:i verdict:t ~",
            "glare_assessment site_id>site assessed_on:t receptor_kind:t minutes_per_year:i "
            "verdict:t ~",
        ),
    ),
    (
        36,
        entity_tables(
            "decommissioning_plan site_id>site planned_start_on:t restoration_due_on:t "
            "panel_count:i estimated_mass_kg:i estimated_cost_cents:i ~",
            "recycling_batch site_id>site material:t mass_in_kg:i mass_recovered_kg:i "
            "processor:t sent_on:t ~",
            "waste_transfer_note site_id>site note_ref:t carrier:t destination:t mass_kg:i "
            "collected_on:t ~",
            "material_recovery_record site_id>site material:t mass_kg:i proceeds_cents:i "
            "sold_on:t buyer:t ~",
        ),
    ),
    (
        37,
        entity_tables(
            "audit_programme standard:t year:i auditor:t planned_on:t ~",
            "audit_finding programme_id>audit_programme severity:t clause:t summary:t "
            "raised_on:t due_on:t ~",
            "corrective_action finding_id>audit_finding owner:t action:t due_on:t "
            "evidence_ref:t? ~",
            "compliance_obligation title:t source:t owner:t review_on:t review_interval_days:i ~",
        ),
    ),
]
