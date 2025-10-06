"""Round-eight reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND8: tuple[Check, ...] = checks_from(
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
    (
        "sealed_penetrations_incomplete",
        "Sealed penetration details seal every hole",
        "SELECT id AS record_id, penetration_count AS expected, sealed_count "
        "AS actual FROM penetration_detail WHERE state IN "
        "('sealed','inspected') AND sealed_count < penetration_count",
    ),
    (
        "closed_membrane_seam_failures",
        "Closed membrane inspections hold no seam failures",
        "SELECT id AS record_id, 0 AS expected, seam_failures AS actual FROM "
        "membrane_inspection WHERE state = 'closed' AND seam_failures > 0",
    ),
    (
        "issued_fire_high_open_actions",
        "Issued high fire risks hold no open actions",
        "SELECT id AS record_id, 0 AS expected, open_actions AS actual FROM "
        "fire_risk_assessment WHERE state = 'issued' AND risk = 'high' AND "
        "open_actions > 0",
    ),
    (
        "passed_isolator_over_limit",
        "Passed isolators were inside resistance limit",
        "SELECT id AS record_id, limit_milliohm AS expected, "
        "contact_resistance_milliohm AS actual FROM dc_isolator_inspection "
        "WHERE state = 'passed' AND contact_resistance_milliohm > "
        "limit_milliohm",
    ),
    (
        "approved_runaway_separation_short",
        "Approved runaway plans meet separation",
        "SELECT id AS record_id, required_separation_m AS expected, "
        "separation_m AS actual FROM thermal_runaway_plan WHERE state = "
        "'approved' AND separation_m < required_separation_m",
    ),
    (
        "closed_fire_break_blocked",
        "Closed fire breaks are wide and clear",
        "SELECT id AS record_id, required_width_m AS expected, width_m AS "
        "actual FROM fire_break_inspection WHERE state = 'closed' AND "
        "(width_m < required_width_m OR obstruction_count > 0)",
    ),
    (
        "active_ppa_unordered_dates",
        "Active PPAs end after they start",
        "SELECT id AS record_id, starts_on AS expected, ends_on AS actual "
        "FROM power_purchase_agreement WHERE state = 'active' AND ends_on <= "
        "starts_on",
    ),
    (
        "settled_imbalance_implausible",
        "Settled imbalances stay near contracted volume",
        "SELECT id AS record_id, contracted_mwh * 2 AS expected, "
        "delivered_mwh AS actual FROM imbalance_settlement WHERE state = "
        "'settled' AND delivered_mwh > contracted_mwh * 2",
    ),
    (
        "issued_guarantee_unordered_dates",
        "Issued guarantees expire after issue",
        "SELECT id AS record_id, issued_on AS expected, expires_on AS actual "
        "FROM guarantee_of_origin WHERE state = 'issued' AND expires_on <= "
        "issued_on",
    ),
    (
        "submitted_capacity_bid_over_available",
        "Submitted capacity bids stay inside availability",
        "SELECT id AS record_id, available_kw AS expected, bid_kw AS actual "
        "FROM capacity_bid WHERE state IN ('submitted','accepted') AND bid_kw "
        "> available_kw",
    ),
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
    (
        "resolved_complaint_dates_unordered",
        "Resolved complaints were due after opening",
        "SELECT id AS record_id, opened_on AS expected, due_on AS actual FROM "
        "complaint_case WHERE state IN ('resolved','closed') AND due_on < "
        "opened_on",
    ),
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
    (
        "issued_credit_over_invoice",
        "Issued service credits stay inside invoice totals",
        "SELECT id AS record_id, invoice_total_cents AS expected, "
        "amount_cents AS actual FROM service_credit_note WHERE state IN "
        "('issued','applied') AND amount_cents > invoice_total_cents",
    ),
    (
        "passed_vehicle_defects_open",
        "Passed vehicles hold no open defects",
        "SELECT id AS record_id, 0 AS expected, defect_count AS actual FROM "
        "vehicle_inspection WHERE state = 'passed' AND defect_count > 0",
    ),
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
    (
        "closed_vehicle_service_dates_unordered",
        "Closed services schedule the next after this one",
        "SELECT id AS record_id, serviced_on AS expected, next_due_on AS "
        "actual FROM vehicle_service_record WHERE state = 'closed' AND "
        "next_due_on <= serviced_on",
    ),
    (
        "full_location_below_capacity",
        "Full locations are at capacity",
        "SELECT id AS record_id, capacity_pallets AS expected, used_pallets "
        "AS actual FROM warehouse_location WHERE state = 'full' AND "
        "used_pallets < capacity_pallets",
    ),
    (
        "reconciled_cycle_count_variance",
        "Reconciled cycle counts match expectation",
        "SELECT id AS record_id, expected_units AS expected, counted_units AS "
        "actual FROM cycle_count WHERE state = 'reconciled' AND counted_units "
        "!= expected_units",
    ),
    (
        "picked_pallet_overweight",
        "Picked pallets stay inside rating",
        "SELECT id AS record_id, rated_kg AS expected, weight_kg AS actual "
        "FROM pallet_record WHERE state IN ('picked','shipped') AND weight_kg "
        "> rated_kg",
    ),
    (
        "issued_goods_over_stock",
        "Issued goods stayed inside stock",
        "SELECT id AS record_id, stock_before AS expected, quantity AS actual "
        "FROM goods_issue WHERE state = 'issued' AND quantity > stock_before",
    ),
    (
        "approved_design_comments_open",
        "Approved designs hold no open comments",
        "SELECT id AS record_id, 0 AS expected, open_comments AS actual FROM "
        "electrical_design_review WHERE state = 'approved' AND open_comments "
        "> 0",
    ),
    (
        "issued_cable_drop_over_limit",
        "Issued cable schedules stay inside drop limit",
        "SELECT id AS record_id, limit_bp AS expected, voltage_drop_bp AS "
        "actual FROM cable_schedule WHERE state = 'issued' AND "
        "voltage_drop_bp > limit_bp",
    ),
    (
        "issued_coordination_inadequate",
        "Issued coordination studies are adequate",
        "SELECT id AS record_id, fault_current_a AS expected, "
        "breaker_rating_a AS actual FROM protection_coordination_study WHERE "
        "state = 'issued' AND (breaker_rating_a < fault_current_a OR "
        "grading_margin_ms < 100)",
    ),
    (
        "approved_earthing_over_target",
        "Approved earthing designs meet target",
        "SELECT id AS record_id, target_milliohm AS expected, "
        "calculated_milliohm AS actual FROM earthing_design WHERE state IN "
        "('approved','built') AND calculated_milliohm > target_milliohm",
    ),
    (
        "issued_snow_over_rating",
        "Issued snow assessments stay inside rating",
        "SELECT id AS record_id, module_rating_kg_m2 * 10000 AS expected, "
        "design_snow_kg_m2 * drift_factor_bp AS actual FROM "
        "snow_load_assessment WHERE state = 'issued' AND design_snow_kg_m2 * "
        "drift_factor_bp > module_rating_kg_m2 * 10000",
    ),
    (
        "passed_wind_uplift_failed",
        "Passed wind tests met design pressure",
        "SELECT id AS record_id, design_pa AS expected, applied_pa AS actual "
        "FROM wind_uplift_test WHERE state = 'passed' AND (applied_pa < "
        "design_pa OR clamp_failures > 0)",
    ),
    (
        "verified_hail_failed",
        "Verified hail records met stone size",
        "SELECT id AS record_id, required_mm AS expected, stone_mm AS actual "
        "FROM hail_resistance_record WHERE state = 'verified' AND (stone_mm < "
        "required_mm OR cracked_cells > 0)",
    ),
    (
        "cleared_storm_not_isolated",
        "Cleared storm damage was isolated",
        "SELECT id AS record_id, 1 AS expected, isolated_strings AS actual "
        "FROM storm_damage_inspection WHERE state = 'cleared' AND "
        "damaged_modules > 0 AND isolated_strings = 0",
    ),
    (
        "passed_competency_below_pass",
        "Passed competencies met the pass mark",
        "SELECT id AS record_id, pass_bp AS expected, score_bp AS actual FROM "
        "competency_assessment WHERE state = 'passed' AND score_bp < pass_bp",
    ),
    (
        "completed_apprenticeship_hours_short",
        "Completed apprenticeships logged required hours",
        "SELECT id AS record_id, hours_required AS expected, hours_logged AS "
        "actual FROM apprenticeship_record WHERE state = 'completed' AND "
        "hours_logged < hours_required",
    ),
    (
        "renewed_certification_not_extended",
        "Renewed certifications extend expiry",
        "SELECT id AS record_id, expires_on AS expected, new_expires_on AS "
        "actual FROM certification_renewal WHERE state = 'renewed' AND "
        "new_expires_on <= expires_on",
    ),
    (
        "closed_drill_over_limit",
        "Closed drills evacuated inside limit",
        "SELECT id AS record_id, limit_seconds AS expected, "
        "evacuation_seconds AS actual FROM safety_drill WHERE state = "
        "'closed' AND evacuation_seconds > limit_seconds",
    ),
    (
        "settled_dispute_no_amount",
        "Settled disputes state an amount",
        "SELECT id AS record_id, 1 AS expected, amount_cents AS actual FROM "
        "contract_dispute WHERE state = 'settled' AND amount_cents <= 0",
    ),
    (
        "signed_settlement_over_claim",
        "Signed settlements stay inside claims",
        "SELECT id AS record_id, claimed_cents AS expected, settlement_cents "
        "AS actual FROM settlement_agreement WHERE state IN "
        "('signed','performed') AND settlement_cents > claimed_cents",
    ),
    (
        "protected_limitation_unordered",
        "Protected limitations expire after accrual",
        "SELECT id AS record_id, accrued_on AS expected, expires_on AS actual "
        "FROM limitation_deadline WHERE state = 'protected' AND expires_on <= "
        "accrued_on",
    ),
    (
        "served_notice_terms_invalid",
        "Served notices state a cure period",
        "SELECT id AS record_id, served_on AS expected, cure_by_on AS actual "
        "FROM legal_notice WHERE state IN ('served','cured','escalated') AND "
        "cure_by_on <= served_on",
    ),
    (
        "active_mandate_signatures_invalid",
        "Active mandates can be signed as required",
        "SELECT id AS record_id, signatory_count AS expected, "
        "required_signatures AS actual FROM bank_mandate WHERE state = "
        "'active' AND (required_signatures > signatory_count OR "
        "required_signatures < 1)",
    ),
    (
        "approved_payment_run_over_limit",
        "Approved payment runs stay inside limit",
        "SELECT id AS record_id, limit_cents AS expected, total_cents AS "
        "actual FROM payment_run WHERE state IN ('approved','executed') AND "
        "total_cents > limit_cents",
    ),
    (
        "settled_hedge_terms_invalid",
        "Settled hedges state valid terms",
        "SELECT id AS record_id, 10000 AS expected, hedged_bp AS actual FROM "
        "fx_hedge WHERE state = 'settled' AND (hedged_bp > 10000 OR "
        "notional_cents <= 0)",
    ),
    (
        "active_facility_overdrawn",
        "Active facilities stay inside limit",
        "SELECT id AS record_id, limit_cents AS expected, drawn_cents AS "
        "actual FROM credit_facility WHERE state = 'active' AND drawn_cents > "
        "limit_cents",
    ),
    (
        "booked_shipment_over_capacity",
        "Booked shipments fit the vehicle",
        "SELECT id AS record_id, vehicle_capacity_pallets AS expected, "
        "pallet_count AS actual FROM shipment_plan WHERE state IN "
        "('booked','shipped','delivered') AND pallet_count > "
        "vehicle_capacity_pallets",
    ),
    (
        "cleared_customs_duty_over_value",
        "Cleared customs duty stays inside value",
        "SELECT id AS record_id, goods_value_cents AS expected, duty_cents AS "
        "actual FROM customs_entry WHERE state = 'cleared' AND duty_cents > "
        "goods_value_cents",
    ),
    (
        "approved_freight_over_quote",
        "Approved freight stays inside quote tolerance",
        "SELECT id AS record_id, quoted_cents AS expected, amount_cents AS "
        "actual FROM freight_invoice WHERE state = 'approved' AND "
        "amount_cents * 10000 > quoted_cents * (10000 + tolerance_bp)",
    ),
    (
        "approved_route_over_bridge",
        "Approved routes stay inside bridge limits",
        "SELECT id AS record_id, bridge_limit_kg AS expected, max_vehicle_kg "
        "AS actual FROM route_survey WHERE state = 'approved' AND "
        "max_vehicle_kg > bridge_limit_kg",
    ),
    (
        "active_logger_channels_over",
        "Active loggers stay inside channel capacity",
        "SELECT id AS record_id, channel_count AS expected, channels_used AS "
        "actual FROM data_logger WHERE state = 'active' AND channels_used > "
        "channel_count",
    ),
    (
        "active_threshold_unordered",
        "Active thresholds warn before alarm",
        "SELECT id AS record_id, alarm_value AS expected, warn_value AS "
        "actual FROM alarm_threshold WHERE state = 'active' AND warn_value >= "
        "alarm_value",
    ),
    (
        "accepted_gap_not_backfilled",
        "Accepted gaps were fully backfilled",
        "SELECT id AS record_id, gap_minutes AS expected, backfilled_minutes "
        "AS actual FROM telemetry_gap WHERE state = 'accepted' AND "
        "backfilled_minutes < gap_minutes",
    ),
    (
        "active_scada_point_invalid",
        "Active SCADA points scan sensibly",
        "SELECT id AS record_id, 1 AS expected, scan_seconds AS actual FROM "
        "scada_point WHERE state = 'active' AND (scan_seconds <= 0 OR "
        "deadband_bp > 1000)",
    ),
    (
        "closed_consultation_terms_invalid",
        "Closed consultations ran a valid window",
        "SELECT id AS record_id, opened_on AS expected, closes_on AS actual "
        "FROM stakeholder_consultation WHERE state IN ('closed','reported') "
        "AND closes_on <= opened_on",
    ),
    (
        "disbursing_benefit_over_fund",
        "Benefit funds disburse inside the annual amount",
        "SELECT id AS record_id, annual_cents AS expected, disbursed_cents AS "
        "actual FROM community_benefit_fund WHERE state = 'disbursing' AND "
        "disbursed_cents > annual_cents",
    ),
    (
        "responded_objection_dates_unordered",
        "Responded objections were due after receipt",
        "SELECT id AS record_id, received_on AS expected, response_due_on AS "
        "actual FROM planning_objection WHERE state = 'responded' AND "
        "response_due_on < received_on",
    ),
    (
        "sent_notification_empty",
        "Sent notifications reached households",
        "SELECT id AS record_id, 1 AS expected, households AS actual FROM "
        "neighbour_notification WHERE state IN ('sent','acknowledged') AND "
        "(households <= 0 OR radius_m <= 0)",
    ),
    (
        "inspected_rail_span_over",
        "Inspected rails stay inside span limit",
        "SELECT id AS record_id, max_span_mm AS expected, span_mm AS actual "
        "FROM mounting_rail WHERE state = 'inspected' AND span_mm > "
        "max_span_mm",
    ),
    (
        "verified_clamp_torque_low",
        "Verified clamps met torque",
        "SELECT id AS record_id, required_torque_nm_x10 AS expected, "
        "torque_nm_x10 AS actual FROM clamp_record WHERE state = 'verified' "
        "AND torque_nm_x10 < required_torque_nm_x10",
    ),
    (
        "accepted_ballast_light",
        "Accepted ballast met required mass",
        "SELECT id AS record_id, required_mass_kg AS expected, mass_kg AS "
        "actual FROM ballast_block WHERE state = 'accepted' AND mass_kg < "
        "required_mass_kg",
    ),
    (
        "active_tracker_overloaded",
        "Active tracker drives stay inside rating",
        "SELECT id AS record_id, rated_rows AS expected, rows_driven AS "
        "actual FROM tracker_drive WHERE state = 'active' AND (rows_driven > "
        "rated_rows OR backlash_deg_x10 > limit_deg_x10)",
    ),
    (
        "closed_derating_implausible",
        "Closed derating events state plausible shares",
        "SELECT id AS record_id, 10000 AS expected, derated_bp AS actual FROM "
        "derating_event WHERE state = 'closed' AND derated_bp > 10000",
    ),
    (
        "verified_fan_hours_invalid",
        "Verified fan replacements state run hours",
        "SELECT id AS record_id, 1 AS expected, run_hours AS actual FROM "
        "fan_replacement WHERE state = 'verified' AND run_hours <= 0",
    ),
    (
        "accepted_capacitance_low",
        "Accepted capacitor banks met minimum",
        "SELECT id AS record_id, minimum_uf AS expected, capacitance_uf AS "
        "actual FROM capacitor_bank WHERE state = 'accepted' AND "
        "capacitance_uf < minimum_uf",
    ),
    (
        "verified_config_over_rating",
        "Verified firmware config stays inside rating",
        "SELECT id AS record_id, rated_w AS expected, value_w AS actual FROM "
        "firmware_config WHERE state = 'verified' AND value_w > rated_w",
    ),
)
