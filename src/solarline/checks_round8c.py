"""Round-eight reconciliation checks registry continued."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND8C: tuple[Check, ...] = checks_from(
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
