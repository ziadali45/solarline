"""Literal migration DDL, round-eight era continued.

Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND8B: list[Migration] = [
    (
        52,
        entity_tables(
            "warehouse_location code:t zone:t capacity_pallets:i used_pallets:i",
            "cycle_count location_code:t counted_on:t expected_units:i counted_units:i counter:t",
            "pallet_record pallet_ref:t location_code:t weight_kg:i rated_kg:i contents:t",
            "goods_issue site_id>site part_ref:t quantity:i stock_before:i issued_on:t",
        ),
    ),
    (
        53,
        entity_tables(
            "electrical_design_review site_id>site drawing_ref:t revision:i open_comments:i "
            "reviewer:t",
            "cable_schedule site_id>site circuit_ref:t length_m:i size_mm2_x10:i "
            "voltage_drop_bp:i limit_bp:i",
            "protection_coordination_study site_id>site studied_on:t fault_current_a:i "
            "breaker_rating_a:i grading_margin_ms:i",
            "earthing_design site_id>site electrode_count:i target_milliohm:i "
            "calculated_milliohm:i soil_ref:t",
        ),
    ),
    (
        54,
        entity_tables(
            "snow_load_assessment site_id>site design_snow_kg_m2:i module_rating_kg_m2:i "
            "drift_factor_bp:i assessed_on:t",
            "wind_uplift_test site_id>site tested_on:t applied_pa:i design_pa:i clamp_failures:i",
            "hail_resistance_record site_id>site module_ref:t stone_mm:i required_mm:i "
            "cracked_cells:i",
            "storm_damage_inspection site_id>site storm_on:t damaged_modules:i "
            "isolated_strings:i inspected_on:t",
        ),
    ),
    (
        55,
        entity_tables(
            "competency_assessment staff_id>staff skill:t assessed_on:t score_bp:i pass_bp:i",
            "apprenticeship_record staff_id>staff programme:t started_on:t hours_logged:i "
            "hours_required:i",
            "certification_renewal staff_id>staff certification:t expires_on:t renewed_on:t "
            "new_expires_on:t",
            "safety_drill site_id>site drilled_on:t kind:t participants:i evacuation_seconds:i "
            "limit_seconds:i",
        ),
    ),
    (
        56,
        entity_tables(
            "contract_dispute customer_id>customer raised_on:t amount_cents:i grounds:t due_on:t",
            "settlement_agreement customer_id>customer settlement_cents:i claimed_cents:i "
            "signed_on:t instalments:i",
            "limitation_deadline customer_id>customer matter_ref:t accrued_on:t expires_on:t "
            "owner:t",
            "legal_notice customer_id>customer kind:t served_on:t cure_days:i cure_by_on:t",
        ),
    ),
    (
        57,
        entity_tables(
            "bank_mandate bank:t account_ref:t signatory_count:i required_signatures:i "
            "review_due_on:t",
            "payment_run run_on:t payment_count:i total_cents:i limit_cents:i approved_by:t",
            "fx_hedge currency_pair:t notional_cents:i hedged_bp:i matures_on:t rate_x10000:i",
            "credit_facility lender:t limit_cents:i drawn_cents:i expires_on:t margin_bp:i",
        ),
    ),
    (
        58,
        entity_tables(
            "shipment_plan site_id>site carrier:t pallet_count:i vehicle_capacity_pallets:i "
            "ship_on:t",
            "customs_entry entry_ref:t commodity_code:t duty_cents:i goods_value_cents:i "
            "cleared_on:t",
            "freight_invoice carrier:t invoice_ref:t amount_cents:i quoted_cents:i tolerance_bp:i",
            "route_survey site_id>site route_ref:t max_vehicle_kg:i bridge_limit_kg:i "
            "tight_turns:i",
        ),
    ),
    (
        59,
        entity_tables(
            "data_logger site_id>site serial:t channel_count:i channels_used:i installed_on:t",
            "alarm_threshold site_id>site metric:t warn_value:i alarm_value:i hysteresis:i",
            "telemetry_gap site_id>site gap_start:t gap_minutes:i backfilled_minutes:i cause:t",
            "scada_point site_id>site point_ref:t kind:t scan_seconds:i deadband_bp:i",
        ),
    ),
    (
        60,
        entity_tables(
            "stakeholder_consultation site_id>site opened_on:t closes_on:t responses:i "
            "support_bp:i",
            "community_benefit_fund site_id>site annual_cents:i disbursed_cents:i year:i "
            "administrator:t",
            "planning_objection site_id>site objector:t received_on:t grounds:t response_due_on:t",
            "neighbour_notification site_id>site sent_on:t households:i radius_m:i method:t",
        ),
    ),
    (
        61,
        entity_tables(
            "mounting_rail site_id>site rail_ref:t length_mm:i span_mm:i max_span_mm:i",
            "clamp_record site_id>site clamp_ref:t torque_nm_x10:i required_torque_nm_x10:i "
            "clamp_count:i",
            "ballast_block site_id>site block_ref:t mass_kg:i required_mass_kg:i block_count:i",
            "tracker_drive site_id>site drive_ref:t rows_driven:i rated_rows:i "
            "backlash_deg_x10:i limit_deg_x10:i",
        ),
    ),
    (
        62,
        entity_tables(
            "derating_event site_id>site event_on:t ambient_c:i derated_bp:i lost_kwh:i",
            "fan_replacement site_id>site inverter_ref:t replaced_on:t run_hours:i rated_hours:i",
            "capacitor_bank site_id>site bank_ref:t capacitance_uf:i minimum_uf:i tested_on:t",
            "firmware_config site_id>site inverter_ref:t parameter:t value_w:i rated_w:i",
        ),
    ),
]
