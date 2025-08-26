"""Literal migration DDL, round-eight era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND8: list[Migration] = [
    (
        45,
        (
            entity_table(
                "frequency_response_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "response_ms INTEGER NOT NULL,\n        "
                "limit_ms INTEGER NOT NULL,\n        "
                "delivered_kw INTEGER NOT NULL,\n        "
                "contracted_kw INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "voltage_dip_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "retained_voltage_bp INTEGER NOT NULL,\n        "
                "dip_duration_ms INTEGER NOT NULL,\n        "
                "required_duration_ms INTEGER NOT NULL,\n        "
                "outcome TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "power_quality_measurement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "measured_on TEXT NOT NULL,\n        "
                "voltage_deviation_bp INTEGER NOT NULL,\n        "
                "flicker_x100 INTEGER NOT NULL,\n        "
                "unbalance_bp INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "harmonic_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "thd_bp INTEGER NOT NULL,\n        "
                "limit_bp INTEGER NOT NULL,\n        "
                "dominant_order INTEGER NOT NULL,\n        "
                "mitigation TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        46,
        (
            entity_table(
                "roof_condition_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "covering TEXT NOT NULL,\n        "
                "remaining_life_years INTEGER NOT NULL,\n        "
                "defect_count INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "roof_load_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "dead_load_kg_m2 INTEGER NOT NULL,\n        "
                "snow_load_kg_m2 INTEGER NOT NULL,\n        "
                "capacity_kg_m2 INTEGER NOT NULL,\n        "
                "engineer TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "penetration_detail",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "detail_ref TEXT NOT NULL,\n        "
                "penetration_count INTEGER NOT NULL,\n        "
                "sealed_count INTEGER NOT NULL,\n        "
                "seal_kind TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "membrane_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "blister_count INTEGER NOT NULL,\n        "
                "seam_failures INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        47,
        (
            entity_table(
                "fire_risk_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "risk TEXT NOT NULL,\n        "
                "open_actions INTEGER NOT NULL,\n        "
                "review_due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "dc_isolator_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "isolator_ref TEXT NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "contact_resistance_milliohm INTEGER NOT NULL,\n        "
                "limit_milliohm INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "thermal_runaway_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "battery_kwh INTEGER NOT NULL,\n        "
                "separation_m INTEGER NOT NULL,\n        "
                "required_separation_m INTEGER NOT NULL,\n        "
                "suppression TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "fire_break_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "width_m INTEGER NOT NULL,\n        "
                "required_width_m INTEGER NOT NULL,\n        "
                "obstruction_count INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        48,
        (
            entity_table(
                "power_purchase_agreement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "offtaker TEXT NOT NULL,\n        "
                "price_cents_per_mwh INTEGER NOT NULL,\n        "
                "annual_mwh INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "imbalance_settlement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "period_start TEXT NOT NULL,\n        "
                "contracted_mwh INTEGER NOT NULL,\n        "
                "delivered_mwh INTEGER NOT NULL,\n        "
                "charge_cents INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "guarantee_of_origin",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "registry_ref TEXT NOT NULL,\n        "
                "mwh INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "capacity_bid",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "auction_ref TEXT NOT NULL,\n        "
                "bid_kw INTEGER NOT NULL,\n        "
                "available_kw INTEGER NOT NULL,\n        "
                "price_cents_per_kw INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        49,
        (
            entity_table(
                "carbon_inventory",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "year INTEGER NOT NULL,\n        "
                "scope1_kg INTEGER NOT NULL,\n        "
                "scope2_kg INTEGER NOT NULL,\n        "
                "scope3_kg INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "embodied_carbon_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "batch_ref TEXT NOT NULL,\n        "
                "module_count INTEGER NOT NULL,\n        "
                "kg_per_module INTEGER NOT NULL,\n        "
                "declared_total_kg INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "offset_retirement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "registry_ref TEXT NOT NULL,\n        "
                "tonnes INTEGER NOT NULL,\n        "
                "retired_on TEXT NOT NULL,\n        "
                "beneficiary TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "avoided_emissions_statement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "period_start TEXT NOT NULL,\n        "
                "generation_mwh INTEGER NOT NULL,\n        "
                "grid_factor_kg_per_mwh INTEGER NOT NULL,\n        "
                "avoided_kg INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        50,
        (
            entity_table(
                "complaint_case",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "opened_on TEXT NOT NULL,\n        "
                "category TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "satisfaction_survey",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "sent_on TEXT NOT NULL,\n        "
                "score INTEGER NOT NULL,\n        "
                "responses INTEGER NOT NULL,\n        "
                "invited INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "escalation_record",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "escalated_on TEXT NOT NULL,\n        "
                "level INTEGER NOT NULL,\n        "
                "owner TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "service_credit_note",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "invoice_total_cents INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "reason TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        51,
        (
            entity_table(
                "vehicle_inspection",
                "registration TEXT NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "odometer_km INTEGER NOT NULL,\n        "
                "defect_count INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "fuel_log",
                "registration TEXT NOT NULL,\n        "
                "filled_on TEXT NOT NULL,\n        "
                "litres_x10 INTEGER NOT NULL,\n        "
                "cost_cents INTEGER NOT NULL,\n        "
                "odometer_km INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "driver_licence_check",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "licence_ref TEXT NOT NULL,\n        "
                "checked_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "points INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "vehicle_service_record",
                "registration TEXT NOT NULL,\n        "
                "serviced_on TEXT NOT NULL,\n        "
                "odometer_km INTEGER NOT NULL,\n        "
                "cost_cents INTEGER NOT NULL,\n        "
                "next_due_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        52,
        (
            entity_table(
                "warehouse_location",
                "code TEXT NOT NULL,\n        "
                "zone TEXT NOT NULL,\n        "
                "capacity_pallets INTEGER NOT NULL,\n        "
                "used_pallets INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "cycle_count",
                "location_code TEXT NOT NULL,\n        "
                "counted_on TEXT NOT NULL,\n        "
                "expected_units INTEGER NOT NULL,\n        "
                "counted_units INTEGER NOT NULL,\n        "
                "counter TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "pallet_record",
                "pallet_ref TEXT NOT NULL,\n        "
                "location_code TEXT NOT NULL,\n        "
                "weight_kg INTEGER NOT NULL,\n        "
                "rated_kg INTEGER NOT NULL,\n        "
                "contents TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "goods_issue",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "part_ref TEXT NOT NULL,\n        "
                "quantity INTEGER NOT NULL,\n        "
                "stock_before INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        53,
        (
            entity_table(
                "electrical_design_review",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "drawing_ref TEXT NOT NULL,\n        "
                "revision INTEGER NOT NULL,\n        "
                "open_comments INTEGER NOT NULL,\n        "
                "reviewer TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "cable_schedule",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "circuit_ref TEXT NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "size_mm2_x10 INTEGER NOT NULL,\n        "
                "voltage_drop_bp INTEGER NOT NULL,\n        "
                "limit_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "protection_coordination_study",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "studied_on TEXT NOT NULL,\n        "
                "fault_current_a INTEGER NOT NULL,\n        "
                "breaker_rating_a INTEGER NOT NULL,\n        "
                "grading_margin_ms INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "earthing_design",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "electrode_count INTEGER NOT NULL,\n        "
                "target_milliohm INTEGER NOT NULL,\n        "
                "calculated_milliohm INTEGER NOT NULL,\n        "
                "soil_ref TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        54,
        (
            entity_table(
                "snow_load_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "design_snow_kg_m2 INTEGER NOT NULL,\n        "
                "module_rating_kg_m2 INTEGER NOT NULL,\n        "
                "drift_factor_bp INTEGER NOT NULL,\n        "
                "assessed_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "wind_uplift_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "applied_pa INTEGER NOT NULL,\n        "
                "design_pa INTEGER NOT NULL,\n        "
                "clamp_failures INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "hail_resistance_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "module_ref TEXT NOT NULL,\n        "
                "stone_mm INTEGER NOT NULL,\n        "
                "required_mm INTEGER NOT NULL,\n        "
                "cracked_cells INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "storm_damage_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "storm_on TEXT NOT NULL,\n        "
                "damaged_modules INTEGER NOT NULL,\n        "
                "isolated_strings INTEGER NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        55,
        (
            entity_table(
                "competency_assessment",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "skill TEXT NOT NULL,\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "score_bp INTEGER NOT NULL,\n        "
                "pass_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "apprenticeship_record",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "programme TEXT NOT NULL,\n        "
                "started_on TEXT NOT NULL,\n        "
                "hours_logged INTEGER NOT NULL,\n        "
                "hours_required INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "certification_renewal",
                "staff_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "certification TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "renewed_on TEXT NOT NULL,\n        "
                "new_expires_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "safety_drill",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "drilled_on TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "participants INTEGER NOT NULL,\n        "
                "evacuation_seconds INTEGER NOT NULL,\n        "
                "limit_seconds INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        56,
        (
            entity_table(
                "contract_dispute",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "raised_on TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "grounds TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "settlement_agreement",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "settlement_cents INTEGER NOT NULL,\n        "
                "claimed_cents INTEGER NOT NULL,\n        "
                "signed_on TEXT NOT NULL,\n        "
                "instalments INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "limitation_deadline",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "matter_ref TEXT NOT NULL,\n        "
                "accrued_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "owner TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "legal_notice",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "served_on TEXT NOT NULL,\n        "
                "cure_days INTEGER NOT NULL,\n        "
                "cure_by_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        57,
        (
            entity_table(
                "bank_mandate",
                "bank TEXT NOT NULL,\n        "
                "account_ref TEXT NOT NULL,\n        "
                "signatory_count INTEGER NOT NULL,\n        "
                "required_signatures INTEGER NOT NULL,\n        "
                "review_due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "payment_run",
                "run_on TEXT NOT NULL,\n        "
                "payment_count INTEGER NOT NULL,\n        "
                "total_cents INTEGER NOT NULL,\n        "
                "limit_cents INTEGER NOT NULL,\n        "
                "approved_by TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "fx_hedge",
                "currency_pair TEXT NOT NULL,\n        "
                "notional_cents INTEGER NOT NULL,\n        "
                "hedged_bp INTEGER NOT NULL,\n        "
                "matures_on TEXT NOT NULL,\n        "
                "rate_x10000 INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "credit_facility",
                "lender TEXT NOT NULL,\n        "
                "limit_cents INTEGER NOT NULL,\n        "
                "drawn_cents INTEGER NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "margin_bp INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
]
