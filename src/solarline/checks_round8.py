"""Round-eight reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

CHECKS_ROUND8: tuple[Check, ...] = (
    checks_from(
        (
            "accepted_frequency_response_slow",
            "Accepted frequency tests responded inside the limit",
            "SELECT id AS record_id, limit_ms AS expected, response_ms AS actual "
            "FROM frequency_response_test WHERE state = 'accepted' AND "
            "(response_ms > limit_ms OR delivered_kw < contracted_kw)",
        ),
        (
            "accepted_voltage_dip_tripped",
            "Accepted voltage dip tests stayed connected",
            "SELECT id AS record_id, 'stayed_connected' AS expected, outcome AS "
            "actual FROM voltage_dip_test WHERE state = 'accepted' AND outcome != "
            "'stayed_connected'",
        ),
        (
            "reported_power_quality_pass_outside_bands",
            "Reported power quality passes sit inside bands",
            "SELECT id AS record_id, 500 AS expected, voltage_deviation_bp AS "
            "actual FROM power_quality_measurement WHERE state = 'reported' AND "
            "verdict = 'pass' AND (voltage_deviation_bp > 500 OR flicker_x100 > "
            "100 OR unbalance_bp > 200)",
        ),
        (
            "issued_harmonics_over_limit_unmitigated",
            "Issued harmonic assessments over limit state mitigation",
            "SELECT id AS record_id, limit_bp AS expected, thd_bp AS actual FROM "
            "harmonic_assessment WHERE state = 'issued' AND thd_bp > limit_bp AND "
            "mitigation = 'none'",
        ),
        (
            "issued_roof_sound_short_life",
            "Issued sound roofs state fifteen years of life",
            "SELECT id AS record_id, 15 AS expected, remaining_life_years AS "
            "actual FROM roof_condition_survey WHERE state = 'issued' AND verdict "
            "= 'sound' AND remaining_life_years < 15",
        ),
        (
            "approved_roof_over_capacity",
            "Approved roof loads stay inside capacity",
            "SELECT id AS record_id, capacity_kg_m2 AS expected, dead_load_kg_m2 "
            "+ snow_load_kg_m2 AS actual FROM roof_load_assessment WHERE state = "
            "'approved' AND dead_load_kg_m2 + snow_load_kg_m2 > capacity_kg_m2",
        ),
    )
    + field_checks(
        "sealed_penetrations_incomplete|Sealed penetration details seal every hole|"
        "penetration_detail|penetration_count|sealed_count|sealed,inspected|<",
        "closed_membrane_seam_failures|Closed membrane inspections hold no seam failures|"
        "membrane_inspection|0|seam_failures|closed|>",
    )
    + checks_from(
        (
            "issued_fire_high_open_actions",
            "Issued high fire risks hold no open actions",
            "SELECT id AS record_id, 0 AS expected, open_actions AS actual FROM "
            "fire_risk_assessment WHERE state = 'issued' AND risk = 'high' AND "
            "open_actions > 0",
        ),
    )
    + field_checks(
        "passed_isolator_over_limit|Passed isolators were inside resistance limit|"
        "dc_isolator_inspection|limit_milliohm|contact_resistance_milliohm|passed|>",
        "approved_runaway_separation_short|Approved runaway plans meet separation|"
        "thermal_runaway_plan|required_separation_m|separation_m|approved|<",
    )
    + checks_from(
        (
            "closed_fire_break_blocked",
            "Closed fire breaks are wide and clear",
            "SELECT id AS record_id, required_width_m AS expected, width_m AS "
            "actual FROM fire_break_inspection WHERE state = 'closed' AND "
            "(width_m < required_width_m OR obstruction_count > 0)",
        ),
    )
    + field_checks(
        "active_ppa_unordered_dates|Active PPAs end after they start|"
        "power_purchase_agreement|starts_on|ends_on|active|<=",
    )
    + checks_from(
        (
            "settled_imbalance_implausible",
            "Settled imbalances stay near contracted volume",
            "SELECT id AS record_id, contracted_mwh * 2 AS expected, "
            "delivered_mwh AS actual FROM imbalance_settlement WHERE state = "
            "'settled' AND delivered_mwh > contracted_mwh * 2",
        ),
    )
    + field_checks(
        "issued_guarantee_unordered_dates|Issued guarantees expire after issue|"
        "guarantee_of_origin|issued_on|expires_on|issued|<=",
        "submitted_capacity_bid_over_available|"
        "Submitted capacity bids stay inside availability|capacity_bid|available_kw|bid_kw|"
        "submitted,accepted|>",
    )
    + checks_from(
        (
            "verified_carbon_inventory_empty",
            "Verified inventories state emissions",
            "SELECT id AS record_id, 1 AS expected, scope1_kg + scope2_kg + "
            "scope3_kg AS actual FROM carbon_inventory WHERE state IN "
            "('verified','published') AND scope1_kg + scope2_kg + scope3_kg <= 0",
        ),
        (
            "accepted_embodied_carbon_mismatch",
            "Accepted embodied carbon multiplies out",
            "SELECT id AS record_id, module_count * kg_per_module AS expected, "
            "declared_total_kg AS actual FROM embodied_carbon_record WHERE state "
            "= 'accepted' AND module_count * kg_per_module != declared_total_kg",
        ),
        (
            "retired_offset_no_tonnes",
            "Retired offsets state tonnes",
            "SELECT id AS record_id, 1 AS expected, tonnes AS actual FROM "
            "offset_retirement WHERE state = 'retired' AND tonnes <= 0",
        ),
        (
            "issued_avoided_emissions_mismatch",
            "Issued avoided statements multiply out",
            "SELECT id AS record_id, generation_mwh * grid_factor_kg_per_mwh AS "
            "expected, avoided_kg AS actual FROM avoided_emissions_statement "
            "WHERE state = 'issued' AND generation_mwh * grid_factor_kg_per_mwh "
            "!= avoided_kg",
        ),
    )
    + field_checks(
        "resolved_complaint_dates_unordered|Resolved complaints were due after opening|"
        "complaint_case|opened_on|due_on|resolved,closed|<",
    )
    + checks_from(
        (
            "reported_satisfaction_implausible",
            "Reported satisfaction stays plausible",
            "SELECT id AS record_id, 10 AS expected, score AS actual FROM "
            "satisfaction_survey WHERE state = 'reported' AND (score > 10 OR "
            "responses > invited)",
        ),
        (
            "closed_escalation_level_invalid",
            "Closed escalations state a valid level",
            "SELECT id AS record_id, 3 AS expected, level AS actual FROM "
            "escalation_record WHERE state = 'closed' AND (level < 1 OR level > "
            "3)",
        ),
    )
    + field_checks(
        "issued_credit_over_invoice|Issued service credits stay inside invoice totals|"
        "service_credit_note|invoice_total_cents|amount_cents|issued,applied|>",
        "passed_vehicle_defects_open|Passed vehicles hold no open defects|vehicle_inspection|"
        "0|defect_count|passed|>",
    )
    + checks_from(
        (
            "posted_fuel_log_empty",
            "Posted fuel logs state fuel and cost",
            "SELECT id AS record_id, 1 AS expected, litres_x10 AS actual FROM "
            "fuel_log WHERE state = 'posted' AND (litres_x10 <= 0 OR cost_cents "
            "<= 0)",
        ),
        (
            "checked_licence_invalid",
            "Checked licences were valid at check",
            "SELECT id AS record_id, checked_on AS expected, expires_on AS actual "
            "FROM driver_licence_check WHERE state = 'checked' AND (expires_on <= "
            "checked_on OR points >= 12)",
        ),
    )
    + field_checks(
        "closed_vehicle_service_dates_unordered|"
        "Closed services schedule the next after this one|vehicle_service_record|serviced_on|"
        "next_due_on|closed|<=",
        "full_location_below_capacity|Full locations are at capacity|warehouse_location|"
        "capacity_pallets|used_pallets|full|<",
        "reconciled_cycle_count_variance|Reconciled cycle counts match expectation|"
        "cycle_count|expected_units|counted_units|reconciled|!=",
        "picked_pallet_overweight|Picked pallets stay inside rating|pallet_record|rated_kg|"
        "weight_kg|picked,shipped|>",
        "issued_goods_over_stock|Issued goods stayed inside stock|goods_issue|stock_before|"
        "quantity|issued|>",
        "approved_design_comments_open|Approved designs hold no open comments|"
        "electrical_design_review|0|open_comments|approved|>",
        "issued_cable_drop_over_limit|Issued cable schedules stay inside drop limit|"
        "cable_schedule|limit_bp|voltage_drop_bp|issued|>",
    )
    + checks_from(
        (
            "issued_coordination_inadequate",
            "Issued coordination studies are adequate",
            "SELECT id AS record_id, fault_current_a AS expected, "
            "breaker_rating_a AS actual FROM protection_coordination_study WHERE "
            "state = 'issued' AND (breaker_rating_a < fault_current_a OR "
            "grading_margin_ms < 100)",
        ),
    )
    + field_checks(
        "approved_earthing_over_target|Approved earthing designs meet target|earthing_design|"
        "target_milliohm|calculated_milliohm|approved,built|>",
    )
)
