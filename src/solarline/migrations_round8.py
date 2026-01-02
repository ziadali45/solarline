"""Literal migration DDL, round-eight era.

Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND8: list[Migration] = [
    (
        45,
        entity_tables(
            "frequency_response_test site_id>site tested_on:t response_ms:i limit_ms:i "
            "delivered_kw:i contracted_kw:i",
            "voltage_dip_test site_id>site tested_on:t retained_voltage_bp:i dip_duration_ms:i "
            "required_duration_ms:i outcome:t",
            "power_quality_measurement site_id>site measured_on:t voltage_deviation_bp:i "
            "flicker_x100:i unbalance_bp:i verdict:t",
            "harmonic_assessment site_id>site assessed_on:t thd_bp:i limit_bp:i "
            "dominant_order:i mitigation:t",
        ),
    ),
    (
        46,
        entity_tables(
            "roof_condition_survey site_id>site surveyed_on:t covering:t remaining_life_years:i "
            "defect_count:i verdict:t",
            "roof_load_assessment site_id>site dead_load_kg_m2:i snow_load_kg_m2:i "
            "capacity_kg_m2:i engineer:t",
            "penetration_detail site_id>site detail_ref:t penetration_count:i sealed_count:i "
            "seal_kind:t",
            "membrane_inspection site_id>site inspected_on:t blister_count:i seam_failures:i "
            "next_due_on:t",
        ),
    ),
    (
        47,
        entity_tables(
            "fire_risk_assessment site_id>site assessed_on:t risk:t open_actions:i review_due_on:t",
            "dc_isolator_inspection site_id>site isolator_ref:t inspected_on:t "
            "contact_resistance_milliohm:i limit_milliohm:i next_due_on:t",
            "thermal_runaway_plan site_id>site battery_kwh:i separation_m:i "
            "required_separation_m:i suppression:t",
            "fire_break_inspection site_id>site inspected_on:t width_m:i required_width_m:i "
            "obstruction_count:i next_due_on:t",
        ),
    ),
    (
        48,
        entity_tables(
            "power_purchase_agreement site_id>site offtaker:t price_cents_per_mwh:i "
            "annual_mwh:i starts_on:t ends_on:t",
            "imbalance_settlement site_id>site period_start:t contracted_mwh:i delivered_mwh:i "
            "charge_cents:i",
            "guarantee_of_origin site_id>site registry_ref:t mwh:i issued_on:t expires_on:t",
            "capacity_bid site_id>site auction_ref:t bid_kw:i available_kw:i price_cents_per_kw:i",
        ),
    ),
    (
        49,
        entity_tables(
            "carbon_inventory site_id>site year:i scope1_kg:i scope2_kg:i scope3_kg:i",
            "embodied_carbon_record site_id>site batch_ref:t module_count:i kg_per_module:i "
            "declared_total_kg:i",
            "offset_retirement site_id>site registry_ref:t tonnes:i retired_on:t beneficiary:t",
            "avoided_emissions_statement site_id>site period_start:t generation_mwh:i "
            "grid_factor_kg_per_mwh:i avoided_kg:i",
        ),
    ),
    (
        50,
        entity_tables(
            "complaint_case customer_id>customer opened_on:t category:t severity:t due_on:t",
            "satisfaction_survey customer_id>customer sent_on:t score:i responses:i invited:i",
            "escalation_record customer_id>customer escalated_on:t level:i owner:t due_on:t",
            "service_credit_note customer_id>customer amount_cents:i invoice_total_cents:i "
            "issued_on:t reason:t",
        ),
    ),
    (
        51,
        entity_tables(
            "vehicle_inspection registration:t inspected_on:t odometer_km:i defect_count:i "
            "next_due_on:t",
            "fuel_log registration:t filled_on:t litres_x10:i cost_cents:i odometer_km:i",
            "driver_licence_check staff_id>staff licence_ref:t checked_on:t expires_on:t points:i",
            "vehicle_service_record registration:t serviced_on:t odometer_km:i cost_cents:i "
            "next_due_on:t",
        ),
    ),
]
