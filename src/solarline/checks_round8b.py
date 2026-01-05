"""Round-eight reconciliation checks registry continued."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

CHECKS_ROUND8B: tuple[Check, ...] = (
    checks_from(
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
    )
    + field_checks(
        "passed_competency_below_pass|Passed competencies met the pass mark|"
        "competency_assessment|pass_bp|score_bp|passed|<",
        "completed_apprenticeship_hours_short|"
        "Completed apprenticeships logged required hours|apprenticeship_record|"
        "hours_required|hours_logged|completed|<",
        "renewed_certification_not_extended|Renewed certifications extend expiry|"
        "certification_renewal|expires_on|new_expires_on|renewed|<=",
        "closed_drill_over_limit|Closed drills evacuated inside limit|safety_drill|"
        "limit_seconds|evacuation_seconds|closed|>",
    )
    + checks_from(
        (
            "settled_dispute_no_amount",
            "Settled disputes state an amount",
            "SELECT id AS record_id, 1 AS expected, amount_cents AS actual FROM "
            "contract_dispute WHERE state = 'settled' AND amount_cents <= 0",
        ),
    )
    + field_checks(
        "signed_settlement_over_claim|Signed settlements stay inside claims|"
        "settlement_agreement|claimed_cents|settlement_cents|signed,performed|>",
        "protected_limitation_unordered|Protected limitations expire after accrual|"
        "limitation_deadline|accrued_on|expires_on|protected|<=",
        "served_notice_terms_invalid|Served notices state a cure period|legal_notice|"
        "served_on|cure_by_on|served,cured,escalated|<=",
    )
    + checks_from(
        (
            "active_mandate_signatures_invalid",
            "Active mandates can be signed as required",
            "SELECT id AS record_id, signatory_count AS expected, "
            "required_signatures AS actual FROM bank_mandate WHERE state = "
            "'active' AND (required_signatures > signatory_count OR "
            "required_signatures < 1)",
        ),
    )
    + field_checks(
        "approved_payment_run_over_limit|Approved payment runs stay inside limit|payment_run|"
        "limit_cents|total_cents|approved,executed|>",
    )
    + checks_from(
        (
            "settled_hedge_terms_invalid",
            "Settled hedges state valid terms",
            "SELECT id AS record_id, 10000 AS expected, hedged_bp AS actual FROM "
            "fx_hedge WHERE state = 'settled' AND (hedged_bp > 10000 OR "
            "notional_cents <= 0)",
        ),
    )
    + field_checks(
        "active_facility_overdrawn|Active facilities stay inside limit|credit_facility|"
        "limit_cents|drawn_cents|active|>",
        "booked_shipment_over_capacity|Booked shipments fit the vehicle|shipment_plan|"
        "vehicle_capacity_pallets|pallet_count|booked,shipped,delivered|>",
        "cleared_customs_duty_over_value|Cleared customs duty stays inside value|"
        "customs_entry|goods_value_cents|duty_cents|cleared|>",
    )
    + checks_from(
        (
            "approved_freight_over_quote",
            "Approved freight stays inside quote tolerance",
            "SELECT id AS record_id, quoted_cents AS expected, amount_cents AS "
            "actual FROM freight_invoice WHERE state = 'approved' AND "
            "amount_cents * 10000 > quoted_cents * (10000 + tolerance_bp)",
        ),
    )
    + field_checks(
        "approved_route_over_bridge|Approved routes stay inside bridge limits|route_survey|"
        "bridge_limit_kg|max_vehicle_kg|approved|>",
        "active_logger_channels_over|Active loggers stay inside channel capacity|data_logger|"
        "channel_count|channels_used|active|>",
        "active_threshold_unordered|Active thresholds warn before alarm|alarm_threshold|"
        "alarm_value|warn_value|active|>=",
        "accepted_gap_not_backfilled|Accepted gaps were fully backfilled|telemetry_gap|"
        "gap_minutes|backfilled_minutes|accepted|<",
    )
    + checks_from(
        (
            "active_scada_point_invalid",
            "Active SCADA points scan sensibly",
            "SELECT id AS record_id, 1 AS expected, scan_seconds AS actual FROM "
            "scada_point WHERE state = 'active' AND (scan_seconds <= 0 OR "
            "deadband_bp > 1000)",
        ),
    )
    + field_checks(
        "closed_consultation_terms_invalid|Closed consultations ran a valid window|"
        "stakeholder_consultation|opened_on|closes_on|closed,reported|<=",
        "disbursing_benefit_over_fund|Benefit funds disburse inside the annual amount|"
        "community_benefit_fund|annual_cents|disbursed_cents|disbursing|>",
        "responded_objection_dates_unordered|Responded objections were due after receipt|"
        "planning_objection|received_on|response_due_on|responded|<",
    )
    + checks_from(
        (
            "sent_notification_empty",
            "Sent notifications reached households",
            "SELECT id AS record_id, 1 AS expected, households AS actual FROM "
            "neighbour_notification WHERE state IN ('sent','acknowledged') AND "
            "(households <= 0 OR radius_m <= 0)",
        ),
    )
    + field_checks(
        "inspected_rail_span_over|Inspected rails stay inside span limit|mounting_rail|"
        "max_span_mm|span_mm|inspected|>",
        "verified_clamp_torque_low|Verified clamps met torque|clamp_record|"
        "required_torque_nm_x10|torque_nm_x10|verified|<",
        "accepted_ballast_light|Accepted ballast met required mass|ballast_block|"
        "required_mass_kg|mass_kg|accepted|<",
    )
    + checks_from(
        (
            "active_tracker_overloaded",
            "Active tracker drives stay inside rating",
            "SELECT id AS record_id, rated_rows AS expected, rows_driven AS "
            "actual FROM tracker_drive WHERE state = 'active' AND (rows_driven > "
            "rated_rows OR backlash_deg_x10 > limit_deg_x10)",
        ),
    )
    + field_checks(
        "closed_derating_implausible|Closed derating events state plausible shares|"
        "derating_event|10000|derated_bp|closed|>",
    )
    + checks_from(
        (
            "verified_fan_hours_invalid",
            "Verified fan replacements state run hours",
            "SELECT id AS record_id, 1 AS expected, run_hours AS actual FROM "
            "fan_replacement WHERE state = 'verified' AND run_hours <= 0",
        ),
    )
    + field_checks(
        "accepted_capacitance_low|Accepted capacitor banks met minimum|capacitor_bank|"
        "minimum_uf|capacitance_uf|accepted|<",
        "verified_config_over_rating|Verified firmware config stays inside rating|"
        "firmware_config|rated_w|value_w|verified|>",
        "established_hedgerow_survival_low|Established hedgerows survived adequately|"
        "hedgerow_planting|7000|survival_bp|established|<",
        "filled_pond_too_shallow|Filled ponds meet habitat depth|pond_creation|600|depth_mm|"
        "filled,monitored|<",
        "inspected_bat_box_low|Inspected bat boxes meet height|bat_box|minimum_height_m_x10|"
        "height_m_x10|inspected,occupied|<",
        "flowering_wildflower_species_low|Flowering strips met species minimum|"
        "wildflower_strip|minimum_species|species_count|flowering|<",
        "active_mandate_typical_over_max|Active mandates cover typical collections|"
        "direct_debit_mandate|max_amount_cents|typical_cents|active|>",
    )
)
