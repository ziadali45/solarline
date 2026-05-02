"""Literal migration DDL, round-eight era continued.

Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND8C: list[Migration] = [
    (
        63,
        entity_tables(
            "hedgerow_planting site_id>site length_m:i plants:i survival_bp:i planted_on:t",
            "pond_creation site_id>site area_m2:i depth_mm:i liner_mm:i dug_on:t",
            "bat_box site_id>site box_ref:t height_m_x10:i minimum_height_m_x10:i installed_on:t",
            "wildflower_strip site_id>site area_m2:i species_count:i minimum_species:i sown_on:t",
        ),
    ),
    (
        64,
        entity_tables(
            "direct_debit_mandate customer_id>customer mandate_ref:t signed_on:t "
            "max_amount_cents:i typical_cents:i",
            "late_payment_charge customer_id>customer overdue_cents:i days_late:i rate_bp:i "
            "charge_cents:i",
            "refund_record customer_id>customer amount_cents:i paid_cents:i refunded_on:t reason:t",
            "write_off customer_id>customer amount_cents:i age_days:i minimum_age_days:i "
            "approved_by:t",
        ),
    ),
    (
        65,
        entity_tables(
            "access_track_inspection site_id>site inspected_on:t rut_depth_mm:i limit_mm:i "
            "verdict:t",
            "drainage_ditch_clearance site_id>site cleared_on:t length_m:i planned_m:i "
            "cost_cents:i",
            "fence_inspection site_id>site inspected_on:t breaches:i posts_checked:i condition:t",
            "grazing_agreement site_id>site grazer:t sheep_count:i max_sheep:i expires_on:t",
        ),
    ),
    (
        66,
        entity_tables(
            "outage_notice site_id>site starts_on:t duration_hours:i notice_days:i "
            "minimum_notice_days:i",
            "switching_order site_id>site circuit_ref:t scheduled_on:t steps:i checked_steps:i",
            "protection_setting site_id>site relay_ref:t pickup_a:i rating_a:i set_on:t",
            "metering_point site_id>site mpan_ref:t capacity_kw:i export_kw:i registered_on:t",
        ),
    ),
    (
        67,
        entity_tables(
            "soiling_measurement site_id>site measured_on:t loss_bp:i clean_threshold_bp:i "
            "action:t",
            "hotspot_scan site_id>site scanned_on:t hotspots:i modules_scanned:i replaced:i",
            "connector_inspection site_id>site inspected_on:t checked:i failed:i remade:i",
            "string_balance_test site_id>site tested_on:t spread_bp:i limit_bp:i strings:i",
        ),
    ),
    (
        68,
        entity_tables(
            "permit_audit site_id>site audited_on:t permits_checked:i findings:i findings_closed:i",
            "lifting_plan site_id>site load_ref:t load_kg:i crane_capacity_kg:i lift_on:t",
            "confined_space_entry site_id>site space_ref:t entered_on:t oxygen_bp:i "
            "minimum_oxygen_bp:i",
            "incident_action site_id>site action_ref:t due_on:t closed_on:t status:t",
        ),
    ),
    (
        69,
        entity_tables(
            "tender_bid customer_id>customer tender_ref:t bid_cents:i floor_cents:i submitted_on:t",
            "framework_agreement customer_id>customer framework_ref:t ceiling_cents:i "
            "committed_cents:i expires_on:t",
            "rebate_claim customer_id>customer claimed_cents:i eligible_cents:i claimed_on:t "
            "scheme:t",
            "price_review customer_id>customer increase_bp:i cap_bp:i effective_on:t basis:t",
        ),
    ),
    (
        70,
        entity_tables(
            "battery_cycle_record site_id>site recorded_on:t cycles:i warranty_cycles:i depth_bp:i",
            "battery_thermal_check site_id>site checked_on:t max_temp_c:i limit_c:i verdict:t",
            "state_of_health_test site_id>site tested_on:t health_bp:i minimum_bp:i capacity_kwh:i",
            "battery_augmentation site_id>site added_kwh:i required_kwh:i cost_cents:i due_on:t",
        ),
    ),
    (
        71,
        entity_tables(
            "charger_uptime_record site_id>site recorded_on:t uptime_bp:i target_bp:i faults:i",
            "session_dispute customer_id>customer charged_cents:i correct_cents:i raised_on:t "
            "reason:t",
            "roaming_settlement partner:t gross_cents:i fee_bp:i net_cents:i period_end_on:t",
            "load_management_event site_id>site event_on:t capped_kw:i limit_kw:i sessions:i",
        ),
    ),
    (
        72,
        entity_tables(
            "wash_water_record site_id>site washed_on:t litres:i permitted_litres:i modules:i",
            "borehole_abstraction site_id>site recorded_on:t cubic_metres:i limit_m3:i meter_ref:t",
            "runoff_sample site_id>site sampled_on:t sediment_mg_l:i limit_mg_l:i verdict:t",
            "water_tank_level site_id>site measured_on:t level_bp:i minimum_bp:i tank_ref:t",
        ),
    ),
    (
        73,
        entity_tables(
            "insurance_valuation site_id>site value_cents:i insured_cents:i valued_on:t valuer:t",
            "spares_audit site_id>site audited_on:t lines_counted:i lines_expected:i variances:i",
            "tool_calibration tool_ref:t calibrated_on:t expires_on:t error_bp:i limit_bp:i",
            "vehicle_replacement vehicle_ref:t mileage_km:i threshold_km:i budget_cents:i due_on:t",
        ),
    ),
]
