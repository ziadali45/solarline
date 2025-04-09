"""Literal migration DDL, round-seven era: entity depth areas.

New tables carry real foreign-key references where they point at an
entity.  Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND7: list[Migration] = [
    (
        30,
        (
            entity_table(
                "land_lease",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "landlord TEXT NOT NULL,\n        "
                "parcel_ref TEXT NOT NULL,\n        "
                "annual_rent_cents INTEGER NOT NULL,\n        "
                "indexation_bp INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "break_on TEXT,",
            ),
            entity_table(
                "easement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "beneficiary TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "width_mm INTEGER NOT NULL,\n        "
                "granted_on TEXT NOT NULL,\n        "
                "expires_on TEXT,",
            ),
            entity_table(
                "rent_review",
                "lease_id TEXT NOT NULL REFERENCES land_lease(id),\n        "
                "review_on TEXT NOT NULL,\n        "
                "current_rent_cents INTEGER NOT NULL,\n        "
                "proposed_rent_cents INTEGER NOT NULL,\n        "
                "agreed_rent_cents INTEGER,",
            ),
            entity_table(
                "reinstatement_bond",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "provider TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        31,
        (
            entity_table(
                "insurance_policy",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "insurer TEXT NOT NULL,\n        "
                "policy_number TEXT NOT NULL,\n        "
                "cover_kind TEXT NOT NULL,\n        "
                "sum_insured_cents INTEGER NOT NULL,\n        "
                "deductible_cents INTEGER NOT NULL,\n        "
                "premium_cents INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,",
            ),
            entity_table(
                "policy_endorsement",
                "policy_id TEXT NOT NULL REFERENCES insurance_policy(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "effective_on TEXT NOT NULL,\n        "
                "premium_delta_cents INTEGER NOT NULL,\n        "
                "new_sum_insured_cents INTEGER,\n        "
                "summary TEXT NOT NULL,",
            ),
            entity_table(
                "claim_notice",
                "policy_id TEXT NOT NULL REFERENCES insurance_policy(id),\n        "
                "incident_on TEXT NOT NULL,\n        "
                "notified_on TEXT NOT NULL,\n        "
                "reserve_cents INTEGER NOT NULL,\n        "
                "description TEXT NOT NULL,",
            ),
            entity_table(
                "claim_payment",
                "claim_id TEXT NOT NULL REFERENCES claim_notice(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "paid_on TEXT,",
            ),
        ),
    ),
    (
        32,
        (
            entity_table(
                "firmware_release",
                "device_kind TEXT NOT NULL,\n        "
                "version TEXT NOT NULL,\n        "
                "released_on TEXT NOT NULL,\n        "
                "checksum TEXT NOT NULL,\n        "
                "critical INTEGER NOT NULL,",
            ),
            entity_table(
                "patch_campaign",
                "release_id TEXT NOT NULL REFERENCES firmware_release(id),\n        "
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "scheduled_on TEXT NOT NULL,\n        "
                "window_minutes INTEGER NOT NULL,\n        "
                "devices_total INTEGER NOT NULL,\n        "
                "devices_patched INTEGER NOT NULL,",
            ),
            entity_table(
                "access_review",
                "system TEXT NOT NULL,\n        "
                "reviewer_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "due_on TEXT NOT NULL,\n        "
                "accounts_reviewed INTEGER NOT NULL,\n        "
                "accounts_revoked INTEGER NOT NULL,",
            ),
            entity_table(
                "vendor_risk_assessment",
                "supplier_id TEXT NOT NULL REFERENCES supplier(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "score_bp INTEGER NOT NULL,\n        "
                "tier TEXT NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        33,
        (
            entity_table(
                "subcontractor",
                "name TEXT NOT NULL,\n        "
                "trade TEXT NOT NULL,\n        "
                "contact_email TEXT NOT NULL,\n        "
                "insurance_expires_on TEXT NOT NULL,\n        "
                "day_rate_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "timesheet",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "project_id TEXT REFERENCES project(id),\n        "
                "week_starting TEXT NOT NULL,\n        "
                "minutes_worked INTEGER NOT NULL,\n        "
                "overtime_minutes INTEGER NOT NULL,",
            ),
            entity_table(
                "expense_claim",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "category TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "incurred_on TEXT NOT NULL,\n        "
                "receipt_ref TEXT,",
            ),
            entity_table(
                "vehicle",
                "registration TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "odometer_km INTEGER NOT NULL,\n        "
                "mot_due_on TEXT NOT NULL,\n        "
                "insured_until TEXT NOT NULL,",
            ),
        ),
    ),
    (
        34,
        (
            entity_table(
                "calibration_certificate",
                "instrument TEXT NOT NULL,\n        "
                "serial TEXT NOT NULL,\n        "
                "calibrated_on TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "lab TEXT NOT NULL,\n        "
                "result TEXT NOT NULL,",
            ),
            entity_table(
                "lab_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "sample_ref TEXT NOT NULL,\n        "
                "test_kind TEXT NOT NULL,\n        "
                "tested_on TEXT NOT NULL,\n        "
                "measured_value INTEGER NOT NULL,\n        "
                "unit TEXT NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "structural_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "structure_kind TEXT NOT NULL,\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "design_load_pa INTEGER NOT NULL,\n        "
                "reserve_bp INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "tool_asset",
                "name TEXT NOT NULL,\n        "
                "serial TEXT NOT NULL,\n        "
                "category TEXT NOT NULL,\n        "
                "calibration_due_on TEXT NOT NULL,\n        "
                "location TEXT NOT NULL,",
            ),
        ),
    ),
    (
        35,
        (
            entity_table(
                "habitat_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "habitat_kind TEXT NOT NULL,\n        "
                "condition_bp INTEGER NOT NULL,\n        "
                "species_count INTEGER NOT NULL,",
            ),
            entity_table(
                "biodiversity_action",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "action_kind TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "area_m2 INTEGER NOT NULL,\n        "
                "completed_on TEXT,",
            ),
            entity_table(
                "noise_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "receptor TEXT NOT NULL,\n        "
                "measured_db_x10 INTEGER NOT NULL,\n        "
                "limit_db_x10 INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "glare_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "receptor_kind TEXT NOT NULL,\n        "
                "minutes_per_year INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
        ),
    ),
    (
        36,
        (
            entity_table(
                "decommissioning_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "planned_start_on TEXT NOT NULL,\n        "
                "restoration_due_on TEXT NOT NULL,\n        "
                "panel_count INTEGER NOT NULL,\n        "
                "estimated_mass_kg INTEGER NOT NULL,\n        "
                "estimated_cost_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "recycling_batch",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "material TEXT NOT NULL,\n        "
                "mass_in_kg INTEGER NOT NULL,\n        "
                "mass_recovered_kg INTEGER NOT NULL,\n        "
                "processor TEXT NOT NULL,\n        "
                "sent_on TEXT NOT NULL,",
            ),
            entity_table(
                "waste_transfer_note",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "note_ref TEXT NOT NULL,\n        "
                "carrier TEXT NOT NULL,\n        "
                "destination TEXT NOT NULL,\n        "
                "mass_kg INTEGER NOT NULL,\n        "
                "collected_on TEXT NOT NULL,",
            ),
            entity_table(
                "material_recovery_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "material TEXT NOT NULL,\n        "
                "mass_kg INTEGER NOT NULL,\n        "
                "proceeds_cents INTEGER NOT NULL,\n        "
                "sold_on TEXT NOT NULL,\n        "
                "buyer TEXT NOT NULL,",
            ),
        ),
    ),
    (
        37,
        (
            entity_table(
                "audit_programme",
                "standard TEXT NOT NULL,\n        "
                "year INTEGER NOT NULL,\n        "
                "auditor TEXT NOT NULL,\n        "
                "planned_on TEXT NOT NULL,",
            ),
            entity_table(
                "audit_finding",
                "programme_id TEXT NOT NULL REFERENCES audit_programme(id),\n        "
                "severity TEXT NOT NULL,\n        "
                "clause TEXT NOT NULL,\n        "
                "summary TEXT NOT NULL,\n        "
                "raised_on TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,",
            ),
            entity_table(
                "corrective_action",
                "finding_id TEXT NOT NULL REFERENCES audit_finding(id),\n        "
                "owner TEXT NOT NULL,\n        "
                "action TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "evidence_ref TEXT,",
            ),
            entity_table(
                "compliance_obligation",
                "title TEXT NOT NULL,\n        "
                "source TEXT NOT NULL,\n        "
                "owner TEXT NOT NULL,\n        "
                "review_on TEXT NOT NULL,\n        "
                "review_interval_days INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        38,
        (
            entity_table(
                "drone_flight",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "pilot TEXT NOT NULL,\n        "
                "airframe_serial TEXT NOT NULL,\n        "
                "flown_on TEXT NOT NULL,\n        "
                "duration_minutes INTEGER NOT NULL,\n        "
                "wind_ms_x10 INTEGER NOT NULL,",
            ),
            entity_table(
                "thermography_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "flight_id TEXT NOT NULL REFERENCES drone_flight(id),\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "coverage_bp INTEGER NOT NULL,\n        "
                "modules_scanned INTEGER NOT NULL,\n        "
                "hot_spots INTEGER NOT NULL,",
            ),
            entity_table(
                "defect_finding",
                "survey_id TEXT NOT NULL REFERENCES thermography_survey(id),\n        "
                "defect_kind TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,\n        "
                "module_count INTEGER NOT NULL,\n        "
                "location_ref TEXT NOT NULL,",
            ),
            entity_table(
                "imagery_delivery",
                "survey_id TEXT NOT NULL REFERENCES thermography_survey(id),\n        "
                "recipient TEXT NOT NULL,\n        "
                "delivered_on TEXT NOT NULL,\n        "
                "file_count INTEGER NOT NULL,\n        "
                "checksum TEXT NOT NULL,",
            ),
        ),
    ),
    (
        39,
        (
            entity_table(
                "obsolescence_notice",
                "part_ref TEXT NOT NULL,\n        "
                "manufacturer TEXT NOT NULL,\n        "
                "notice_on TEXT NOT NULL,\n        "
                "last_order_on TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,",
            ),
            entity_table(
                "last_time_buy",
                "notice_id TEXT NOT NULL REFERENCES obsolescence_notice(id),\n        "
                "quantity INTEGER NOT NULL,\n        "
                "unit_cost_cents INTEGER NOT NULL,\n        "
                "order_by_on TEXT NOT NULL,\n        "
                "cover_years INTEGER NOT NULL,",
            ),
            entity_table(
                "spare_forecast",
                "part_ref TEXT NOT NULL,\n        "
                "installed_base INTEGER NOT NULL,\n        "
                "annual_failure_bp INTEGER NOT NULL,\n        "
                "stock_on_hand INTEGER NOT NULL,\n        "
                "horizon_years INTEGER NOT NULL,",
            ),
            entity_table(
                "supersession",
                "old_part_ref TEXT NOT NULL,\n        "
                "new_part_ref TEXT NOT NULL,\n        "
                "compatibility TEXT NOT NULL,\n        "
                "effective_on TEXT NOT NULL,\n        "
                "notes TEXT NOT NULL,",
            ),
        ),
    ),
    (
        40,
        (
            entity_table(
                "access_track",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "name TEXT NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "load_rating_kg INTEGER NOT NULL,\n        "
                "surface TEXT NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,",
            ),
            entity_table(
                "laydown_area",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "name TEXT NOT NULL,\n        "
                "capacity_m2 INTEGER NOT NULL,\n        "
                "used_m2 INTEGER NOT NULL,\n        "
                "available_from TEXT NOT NULL,\n        "
                "available_until TEXT NOT NULL,",
            ),
            entity_table(
                "traffic_management_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "max_movements_per_day INTEGER NOT NULL,\n        "
                "max_vehicle_kg INTEGER NOT NULL,\n        "
                "route_ref TEXT NOT NULL,\n        "
                "approved_on TEXT NOT NULL,",
            ),
            entity_table(
                "delivery_booking",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "supplier TEXT NOT NULL,\n        "
                "booked_on TEXT NOT NULL,\n        "
                "vehicle_kg INTEGER NOT NULL,\n        "
                "load_ref TEXT NOT NULL,",
            ),
            entity_table(
                "abnormal_load",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "load_ref TEXT NOT NULL,\n        "
                "mass_kg INTEGER NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "movement_on TEXT NOT NULL,\n        "
                "escort_ref TEXT,",
            ),
        ),
    ),
    (
        41,
        (
            entity_table(
                "flood_risk_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "design_event_years INTEGER NOT NULL,\n        "
                "peak_depth_mm INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "drainage_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "impermeable_area_m2 INTEGER NOT NULL,\n        "
                "design_rainfall_mm INTEGER NOT NULL,\n        "
                "attenuation_m3 INTEGER NOT NULL,\n        "
                "discharge_limit_lps INTEGER NOT NULL,",
            ),
            entity_table(
                "watercourse_consent",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "watercourse TEXT NOT NULL,\n        "
                "consent_ref TEXT NOT NULL,\n        "
                "granted_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,",
            ),
            entity_table(
                "silt_control",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "location_ref TEXT NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        "
                "inspection_due_on TEXT NOT NULL,",
            ),
            entity_table(
                "water_quality_sample",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "sampled_on TEXT NOT NULL,\n        "
                "turbidity_ntu_x10 INTEGER NOT NULL,\n        "
                "ph_x100 INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
        ),
    ),
    (
        42,
        (
            entity_table(
                "curtailment_instruction",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "instruction_ref TEXT NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "export_cap_w INTEGER NOT NULL,\n        "
                "reason TEXT NOT NULL,",
            ),
            entity_table(
                "flexibility_offer",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "market TEXT NOT NULL,\n        "
                "delivery_on TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "price_cents_per_mwh INTEGER NOT NULL,\n        "
                "duration_minutes INTEGER NOT NULL,",
            ),
            entity_table(
                "balancing_action",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "action_on TEXT NOT NULL,\n        "
                "direction TEXT NOT NULL,\n        "
                "instructed_wh INTEGER NOT NULL,\n        "
                "delivered_wh INTEGER NOT NULL,\n        "
                "settlement_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "export_limit",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "limit_w INTEGER NOT NULL,\n        "
                "effective_from TEXT NOT NULL,\n        "
                "effective_until TEXT NOT NULL,\n        "
                "agreement_ref TEXT NOT NULL,",
            ),
            entity_table(
                "ancillary_contract",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "service TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "availability_cents_per_mw_month INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,",
            ),
        ),
    ),
]
