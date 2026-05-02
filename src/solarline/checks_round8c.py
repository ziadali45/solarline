"""Round-eight reconciliation checks registry continued."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

CHECKS_ROUND8C: tuple[Check, ...] = (
    checks_from(
        (
            "applied_late_charge_invalid",
            "Applied late charges follow real lateness",
            "SELECT id AS record_id, 1 AS expected, days_late AS actual FROM "
            "late_payment_charge WHERE state = 'applied' AND (days_late <= 0 OR "
            "charge_cents > overdue_cents)",
        ),
    )
    + field_checks(
        "approved_refund_over_paid|Approved refunds stay inside payments|refund_record|"
        "paid_cents|amount_cents|approved,paid|>",
        "approved_write_off_too_young|Approved write-offs waited minimum age|write_off|"
        "minimum_age_days|age_days|approved,posted|<",
    )
    + checks_from(
        (
            "closed_track_pass_over_limit",
            "Closed track passes sit inside rut limit",
            "SELECT id AS record_id, limit_mm AS expected, rut_depth_mm AS actual "
            "FROM access_track_inspection WHERE state = 'closed' AND verdict = "
            "'pass' AND rut_depth_mm > limit_mm",
        ),
    )
    + field_checks(
        "verified_ditch_short|Verified ditch clearances met planned length|"
        "drainage_ditch_clearance|planned_m|length_m|verified|<",
    )
    + checks_from(
        (
            "closed_fence_intact_breached",
            "Closed intact fences record no breaches",
            "SELECT id AS record_id, 0 AS expected, breaches AS actual FROM "
            "fence_inspection WHERE state = 'closed' AND condition = 'intact' AND "
            "breaches > 0",
        ),
    )
    + field_checks(
        "active_grazing_over_max|Active grazing stays inside stocking maximum|"
        "grazing_agreement|max_sheep|sheep_count|active|>",
        "acknowledged_outage_short_notice|Acknowledged outages met minimum notice|"
        "outage_notice|minimum_notice_days|notice_days|acknowledged,completed|<",
        "approved_switching_unchecked|Approved switching orders checked every step|"
        "switching_order|steps|checked_steps|approved,executed|<",
        "applied_protection_over_rating|Applied protection settings sit inside rating|"
        "protection_setting|rating_a|pickup_a|applied|>",
        "registered_metering_over_capacity|Registered metering export sits inside capacity|"
        "metering_point|capacity_kw|export_kw|registered|>",
    )
    + checks_from(
        (
            "closed_soiling_monitor_over",
            "Closed soiling monitors sit below threshold",
            "SELECT id AS record_id, clean_threshold_bp AS expected, loss_bp AS "
            "actual FROM soiling_measurement WHERE state = 'closed' AND action = "
            "'monitor' AND loss_bp > clean_threshold_bp",
        ),
    )
    + field_checks(
        "closed_hotspot_unreplaced|Closed hot-spot scans replaced every find|hotspot_scan|"
        "hotspots|replaced|closed|<",
        "closed_connector_unremade|Closed connector inspections remade failures|"
        "connector_inspection|failed|remade|closed|<",
        "accepted_string_spread_over|Accepted string balance sits inside spread limit|"
        "string_balance_test|limit_bp|spread_bp|accepted|>",
        "closed_permit_audit_open|Closed permit audits closed every finding|permit_audit|"
        "findings|findings_closed|closed|<",
        "approved_lift_over_capacity|Approved lifts sit inside crane capacity|lifting_plan|"
        "crane_capacity_kg|load_kg|approved,completed|>",
        "entered_confined_oxygen_low|Confined entries met oxygen minimum|"
        "confined_space_entry|minimum_oxygen_bp|oxygen_bp|entered,exited|<",
    )
    + checks_from(
        (
            "verified_incident_action_late",
            "Verified incident actions closed by due date",
            "SELECT id AS record_id, due_on AS expected, closed_on AS actual FROM "
            "incident_action WHERE state IN ('verified','closed') AND status = "
            "'done' AND closed_on > due_on",
        ),
    )
    + field_checks(
        "submitted_bid_below_floor|Submitted bids sit at or above floor|tender_bid|"
        "floor_cents|bid_cents|submitted,decided|<",
        "active_framework_over_ceiling|Active frameworks sit inside ceiling|"
        "framework_agreement|ceiling_cents|committed_cents|active|>",
        "submitted_rebate_over|Submitted rebates sit inside eligibility|rebate_claim|"
        "eligible_cents|claimed_cents|submitted,paid|>",
        "agreed_price_over_cap|Agreed price reviews sit inside cap|price_review|cap_bp|"
        "increase_bp|agreed,applied|>",
        "reviewed_battery_cycles_over|Reviewed cycle records sit inside warranty|"
        "battery_cycle_record|warranty_cycles|cycles|reviewed,closed|>",
    )
    + checks_from(
        (
            "closed_thermal_pass_over",
            "Closed thermal passes sit inside limit",
            "SELECT id AS record_id, limit_c AS expected, max_temp_c AS actual "
            "FROM battery_thermal_check WHERE state = 'closed' AND verdict = "
            "'pass' AND max_temp_c > limit_c",
        ),
    )
    + field_checks(
        "accepted_health_below|Accepted health tests met minimum|state_of_health_test|"
        "minimum_bp|health_bp|accepted|<",
        "approved_augmentation_short|Approved augmentation met requirement|"
        "battery_augmentation|required_kwh|added_kwh|approved,installed|<",
        "reviewed_uptime_below|Reviewed uptime met target|charger_uptime_record|target_bp|"
        "uptime_bp|reviewed,closed|<",
        "resolved_dispute_over|Resolved disputes corrected downwards|session_dispute|"
        "charged_cents|correct_cents|resolved,closed|>",
        "agreed_roaming_net_over|Agreed roaming net sits inside gross|roaming_settlement|"
        "gross_cents|net_cents|agreed,paid|>",
        "active_load_cap_over|Active load caps sit inside limit|load_management_event|"
        "limit_kw|capped_kw|active,completed|>",
        "verified_wash_over|Verified wash water sat inside permit|wash_water_record|"
        "permitted_litres|litres|verified,closed|>",
        "reported_abstraction_over|Reported abstraction sat inside limit|"
        "borehole_abstraction|limit_m3|cubic_metres|reported,closed|>",
    )
    + checks_from(
        (
            "reported_runoff_pass_over",
            "Reported runoff passes sat inside limit",
            "SELECT id AS record_id, limit_mg_l AS expected, sediment_mg_l AS "
            "actual FROM runoff_sample WHERE state = 'reported' AND verdict = "
            "'pass' AND sediment_mg_l > limit_mg_l",
        ),
    )
    + field_checks(
        "reviewed_tank_low|Reviewed tank levels met minimum|water_tank_level|minimum_bp|"
        "level_bp|reviewed,closed|<",
        "agreed_under_insured|Agreed valuations are fully insured|insurance_valuation|"
        "value_cents|insured_cents|agreed,filed|<",
        "closed_spares_short|Closed spares audits counted every line|spares_audit|"
        "lines_expected|lines_counted|closed|<",
        "calibrated_tool_over|Calibrated tools sat inside error limit|tool_calibration|"
        "limit_bp|error_bp|calibrated,returned|>",
        "approved_replacement_early|Approved replacements passed threshold|"
        "vehicle_replacement|threshold_km|mileage_km|approved,ordered|<",
    )
)
