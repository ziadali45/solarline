"""Round-eight reconciliation checks registry continued."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND8B: tuple[Check, ...] = checks_from(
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
    (
        "established_hedgerow_survival_low",
        "Established hedgerows survived adequately",
        "SELECT id AS record_id, 7000 AS expected, survival_bp AS actual FROM "
        "hedgerow_planting WHERE state = 'established' AND survival_bp < 7000",
    ),
    (
        "filled_pond_too_shallow",
        "Filled ponds meet habitat depth",
        "SELECT id AS record_id, 600 AS expected, depth_mm AS actual FROM "
        "pond_creation WHERE state IN ('filled','monitored') AND depth_mm < "
        "600",
    ),
    (
        "inspected_bat_box_low",
        "Inspected bat boxes meet height",
        "SELECT id AS record_id, minimum_height_m_x10 AS expected, "
        "height_m_x10 AS actual FROM bat_box WHERE state IN "
        "('inspected','occupied') AND height_m_x10 < minimum_height_m_x10",
    ),
    (
        "flowering_wildflower_species_low",
        "Flowering strips met species minimum",
        "SELECT id AS record_id, minimum_species AS expected, species_count "
        "AS actual FROM wildflower_strip WHERE state = 'flowering' AND "
        "species_count < minimum_species",
    ),
    (
        "active_mandate_typical_over_max",
        "Active mandates cover typical collections",
        "SELECT id AS record_id, max_amount_cents AS expected, typical_cents "
        "AS actual FROM direct_debit_mandate WHERE state = 'active' AND "
        "typical_cents > max_amount_cents",
    ),
    (
        "applied_late_charge_invalid",
        "Applied late charges follow real lateness",
        "SELECT id AS record_id, 1 AS expected, days_late AS actual FROM "
        "late_payment_charge WHERE state = 'applied' AND (days_late <= 0 OR "
        "charge_cents > overdue_cents)",
    ),
    (
        "approved_refund_over_paid",
        "Approved refunds stay inside payments",
        "SELECT id AS record_id, paid_cents AS expected, amount_cents AS "
        "actual FROM refund_record WHERE state IN ('approved','paid') AND "
        "amount_cents > paid_cents",
    ),
    (
        "approved_write_off_too_young",
        "Approved write-offs waited minimum age",
        "SELECT id AS record_id, minimum_age_days AS expected, age_days AS "
        "actual FROM write_off WHERE state IN ('approved','posted') AND "
        "age_days < minimum_age_days",
    ),
    (
        "closed_track_pass_over_limit",
        "Closed track passes sit inside rut limit",
        "SELECT id AS record_id, limit_mm AS expected, rut_depth_mm AS actual "
        "FROM access_track_inspection WHERE state = 'closed' AND verdict = "
        "'pass' AND rut_depth_mm > limit_mm",
    ),
    (
        "verified_ditch_short",
        "Verified ditch clearances met planned length",
        "SELECT id AS record_id, planned_m AS expected, length_m AS actual "
        "FROM drainage_ditch_clearance WHERE state = 'verified' AND length_m "
        "< planned_m",
    ),
    (
        "closed_fence_intact_breached",
        "Closed intact fences record no breaches",
        "SELECT id AS record_id, 0 AS expected, breaches AS actual FROM "
        "fence_inspection WHERE state = 'closed' AND condition = 'intact' AND "
        "breaches > 0",
    ),
    (
        "active_grazing_over_max",
        "Active grazing stays inside stocking maximum",
        "SELECT id AS record_id, max_sheep AS expected, sheep_count AS actual "
        "FROM grazing_agreement WHERE state = 'active' AND sheep_count > "
        "max_sheep",
    ),
    (
        "acknowledged_outage_short_notice",
        "Acknowledged outages met minimum notice",
        "SELECT id AS record_id, minimum_notice_days AS expected, notice_days "
        "AS actual FROM outage_notice WHERE state IN "
        "('acknowledged','completed') AND notice_days < minimum_notice_days",
    ),
    (
        "approved_switching_unchecked",
        "Approved switching orders checked every step",
        "SELECT id AS record_id, steps AS expected, checked_steps AS actual "
        "FROM switching_order WHERE state IN ('approved','executed') AND "
        "checked_steps < steps",
    ),
    (
        "applied_protection_over_rating",
        "Applied protection settings sit inside rating",
        "SELECT id AS record_id, rating_a AS expected, pickup_a AS actual "
        "FROM protection_setting WHERE state = 'applied' AND pickup_a > "
        "rating_a",
    ),
    (
        "registered_metering_over_capacity",
        "Registered metering export sits inside capacity",
        "SELECT id AS record_id, capacity_kw AS expected, export_kw AS actual "
        "FROM metering_point WHERE state = 'registered' AND export_kw > "
        "capacity_kw",
    ),
    (
        "closed_soiling_monitor_over",
        "Closed soiling monitors sit below threshold",
        "SELECT id AS record_id, clean_threshold_bp AS expected, loss_bp AS "
        "actual FROM soiling_measurement WHERE state = 'closed' AND action = "
        "'monitor' AND loss_bp > clean_threshold_bp",
    ),
    (
        "closed_hotspot_unreplaced",
        "Closed hot-spot scans replaced every find",
        "SELECT id AS record_id, hotspots AS expected, replaced AS actual "
        "FROM hotspot_scan WHERE state = 'closed' AND replaced < hotspots",
    ),
    (
        "closed_connector_unremade",
        "Closed connector inspections remade failures",
        "SELECT id AS record_id, failed AS expected, remade AS actual FROM "
        "connector_inspection WHERE state = 'closed' AND remade < failed",
    ),
    (
        "accepted_string_spread_over",
        "Accepted string balance sits inside spread limit",
        "SELECT id AS record_id, limit_bp AS expected, spread_bp AS actual "
        "FROM string_balance_test WHERE state = 'accepted' AND spread_bp > "
        "limit_bp",
    ),
    (
        "closed_permit_audit_open",
        "Closed permit audits closed every finding",
        "SELECT id AS record_id, findings AS expected, findings_closed AS "
        "actual FROM permit_audit WHERE state = 'closed' AND findings_closed "
        "< findings",
    ),
    (
        "approved_lift_over_capacity",
        "Approved lifts sit inside crane capacity",
        "SELECT id AS record_id, crane_capacity_kg AS expected, load_kg AS "
        "actual FROM lifting_plan WHERE state IN ('approved','completed') AND "
        "load_kg > crane_capacity_kg",
    ),
    (
        "entered_confined_oxygen_low",
        "Confined entries met oxygen minimum",
        "SELECT id AS record_id, minimum_oxygen_bp AS expected, oxygen_bp AS "
        "actual FROM confined_space_entry WHERE state IN ('entered','exited') "
        "AND oxygen_bp < minimum_oxygen_bp",
    ),
    (
        "verified_incident_action_late",
        "Verified incident actions closed by due date",
        "SELECT id AS record_id, due_on AS expected, closed_on AS actual FROM "
        "incident_action WHERE state IN ('verified','closed') AND status = "
        "'done' AND closed_on > due_on",
    ),
    (
        "submitted_bid_below_floor",
        "Submitted bids sit at or above floor",
        "SELECT id AS record_id, floor_cents AS expected, bid_cents AS actual "
        "FROM tender_bid WHERE state IN ('submitted','decided') AND bid_cents "
        "< floor_cents",
    ),
    (
        "active_framework_over_ceiling",
        "Active frameworks sit inside ceiling",
        "SELECT id AS record_id, ceiling_cents AS expected, committed_cents "
        "AS actual FROM framework_agreement WHERE state = 'active' AND "
        "committed_cents > ceiling_cents",
    ),
    (
        "submitted_rebate_over",
        "Submitted rebates sit inside eligibility",
        "SELECT id AS record_id, eligible_cents AS expected, claimed_cents AS "
        "actual FROM rebate_claim WHERE state IN ('submitted','paid') AND "
        "claimed_cents > eligible_cents",
    ),
    (
        "agreed_price_over_cap",
        "Agreed price reviews sit inside cap",
        "SELECT id AS record_id, cap_bp AS expected, increase_bp AS actual "
        "FROM price_review WHERE state IN ('agreed','applied') AND "
        "increase_bp > cap_bp",
    ),
    (
        "reviewed_battery_cycles_over",
        "Reviewed cycle records sit inside warranty",
        "SELECT id AS record_id, warranty_cycles AS expected, cycles AS "
        "actual FROM battery_cycle_record WHERE state IN "
        "('reviewed','closed') AND cycles > warranty_cycles",
    ),
    (
        "closed_thermal_pass_over",
        "Closed thermal passes sit inside limit",
        "SELECT id AS record_id, limit_c AS expected, max_temp_c AS actual "
        "FROM battery_thermal_check WHERE state = 'closed' AND verdict = "
        "'pass' AND max_temp_c > limit_c",
    ),
    (
        "accepted_health_below",
        "Accepted health tests met minimum",
        "SELECT id AS record_id, minimum_bp AS expected, health_bp AS actual "
        "FROM state_of_health_test WHERE state = 'accepted' AND health_bp < "
        "minimum_bp",
    ),
    (
        "approved_augmentation_short",
        "Approved augmentation met requirement",
        "SELECT id AS record_id, required_kwh AS expected, added_kwh AS "
        "actual FROM battery_augmentation WHERE state IN "
        "('approved','installed') AND added_kwh < required_kwh",
    ),
    (
        "reviewed_uptime_below",
        "Reviewed uptime met target",
        "SELECT id AS record_id, target_bp AS expected, uptime_bp AS actual "
        "FROM charger_uptime_record WHERE state IN ('reviewed','closed') AND "
        "uptime_bp < target_bp",
    ),
    (
        "resolved_dispute_over",
        "Resolved disputes corrected downwards",
        "SELECT id AS record_id, charged_cents AS expected, correct_cents AS "
        "actual FROM session_dispute WHERE state IN ('resolved','closed') AND "
        "correct_cents > charged_cents",
    ),
    (
        "agreed_roaming_net_over",
        "Agreed roaming net sits inside gross",
        "SELECT id AS record_id, gross_cents AS expected, net_cents AS actual "
        "FROM roaming_settlement WHERE state IN ('agreed','paid') AND "
        "net_cents > gross_cents",
    ),
    (
        "active_load_cap_over",
        "Active load caps sit inside limit",
        "SELECT id AS record_id, limit_kw AS expected, capped_kw AS actual "
        "FROM load_management_event WHERE state IN ('active','completed') AND "
        "capped_kw > limit_kw",
    ),
    (
        "verified_wash_over",
        "Verified wash water sat inside permit",
        "SELECT id AS record_id, permitted_litres AS expected, litres AS "
        "actual FROM wash_water_record WHERE state IN ('verified','closed') "
        "AND litres > permitted_litres",
    ),
    (
        "reported_abstraction_over",
        "Reported abstraction sat inside limit",
        "SELECT id AS record_id, limit_m3 AS expected, cubic_metres AS actual "
        "FROM borehole_abstraction WHERE state IN ('reported','closed') AND "
        "cubic_metres > limit_m3",
    ),
    (
        "reported_runoff_pass_over",
        "Reported runoff passes sat inside limit",
        "SELECT id AS record_id, limit_mg_l AS expected, sediment_mg_l AS "
        "actual FROM runoff_sample WHERE state = 'reported' AND verdict = "
        "'pass' AND sediment_mg_l > limit_mg_l",
    ),
    (
        "reviewed_tank_low",
        "Reviewed tank levels met minimum",
        "SELECT id AS record_id, minimum_bp AS expected, level_bp AS actual "
        "FROM water_tank_level WHERE state IN ('reviewed','closed') AND "
        "level_bp < minimum_bp",
    ),
    (
        "agreed_under_insured",
        "Agreed valuations are fully insured",
        "SELECT id AS record_id, value_cents AS expected, insured_cents AS "
        "actual FROM insurance_valuation WHERE state IN ('agreed','filed') "
        "AND insured_cents < value_cents",
    ),
    (
        "closed_spares_short",
        "Closed spares audits counted every line",
        "SELECT id AS record_id, lines_expected AS expected, lines_counted AS "
        "actual FROM spares_audit WHERE state = 'closed' AND lines_counted < "
        "lines_expected",
    ),
    (
        "calibrated_tool_over",
        "Calibrated tools sat inside error limit",
        "SELECT id AS record_id, limit_bp AS expected, error_bp AS actual "
        "FROM tool_calibration WHERE state IN ('calibrated','returned') AND "
        "error_bp > limit_bp",
    ),
    (
        "approved_replacement_early",
        "Approved replacements passed threshold",
        "SELECT id AS record_id, threshold_km AS expected, mileage_km AS "
        "actual FROM vehicle_replacement WHERE state IN "
        "('approved','ordered') AND mileage_km < threshold_km",
    ),
)
