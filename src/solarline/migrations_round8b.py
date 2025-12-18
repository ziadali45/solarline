"""Literal migration DDL, round-eight era continued.

Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND8B: list[Migration] = [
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
    (
        58,
        (
            entity_table(
                "shipment_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "carrier TEXT NOT NULL,\n        "
                "pallet_count INTEGER NOT NULL,\n        "
                "vehicle_capacity_pallets INTEGER NOT NULL,\n        "
                "ship_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "customs_entry",
                "entry_ref TEXT NOT NULL,\n        "
                "commodity_code TEXT NOT NULL,\n        "
                "duty_cents INTEGER NOT NULL,\n        "
                "goods_value_cents INTEGER NOT NULL,\n        "
                "cleared_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "freight_invoice",
                "carrier TEXT NOT NULL,\n        "
                "invoice_ref TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "quoted_cents INTEGER NOT NULL,\n        "
                "tolerance_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "route_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "route_ref TEXT NOT NULL,\n        "
                "max_vehicle_kg INTEGER NOT NULL,\n        "
                "bridge_limit_kg INTEGER NOT NULL,\n        "
                "tight_turns INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        59,
        (
            entity_table(
                "data_logger",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "serial TEXT NOT NULL,\n        "
                "channel_count INTEGER NOT NULL,\n        "
                "channels_used INTEGER NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "alarm_threshold",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "metric TEXT NOT NULL,\n        "
                "warn_value INTEGER NOT NULL,\n        "
                "alarm_value INTEGER NOT NULL,\n        "
                "hysteresis INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "telemetry_gap",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "gap_start TEXT NOT NULL,\n        "
                "gap_minutes INTEGER NOT NULL,\n        "
                "backfilled_minutes INTEGER NOT NULL,\n        "
                "cause TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "scada_point",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "point_ref TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "scan_seconds INTEGER NOT NULL,\n        "
                "deadband_bp INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        60,
        (
            entity_table(
                "stakeholder_consultation",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "opened_on TEXT NOT NULL,\n        "
                "closes_on TEXT NOT NULL,\n        "
                "responses INTEGER NOT NULL,\n        "
                "support_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "community_benefit_fund",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "annual_cents INTEGER NOT NULL,\n        "
                "disbursed_cents INTEGER NOT NULL,\n        "
                "year INTEGER NOT NULL,\n        "
                "administrator TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "planning_objection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "objector TEXT NOT NULL,\n        "
                "received_on TEXT NOT NULL,\n        "
                "grounds TEXT NOT NULL,\n        "
                "response_due_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "neighbour_notification",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "sent_on TEXT NOT NULL,\n        "
                "households INTEGER NOT NULL,\n        "
                "radius_m INTEGER NOT NULL,\n        "
                "method TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        61,
        (
            entity_table(
                "mounting_rail",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "rail_ref TEXT NOT NULL,\n        "
                "length_mm INTEGER NOT NULL,\n        "
                "span_mm INTEGER NOT NULL,\n        "
                "max_span_mm INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "clamp_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "clamp_ref TEXT NOT NULL,\n        "
                "torque_nm_x10 INTEGER NOT NULL,\n        "
                "required_torque_nm_x10 INTEGER NOT NULL,\n        "
                "clamp_count INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "ballast_block",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "block_ref TEXT NOT NULL,\n        "
                "mass_kg INTEGER NOT NULL,\n        "
                "required_mass_kg INTEGER NOT NULL,\n        "
                "block_count INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "tracker_drive",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "drive_ref TEXT NOT NULL,\n        "
                "rows_driven INTEGER NOT NULL,\n        "
                "rated_rows INTEGER NOT NULL,\n        "
                "backlash_deg_x10 INTEGER NOT NULL,\n        "
                "limit_deg_x10 INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        62,
        (
            entity_table(
                "derating_event",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "event_on TEXT NOT NULL,\n        "
                "ambient_c INTEGER NOT NULL,\n        "
                "derated_bp INTEGER NOT NULL,\n        "
                "lost_kwh INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "fan_replacement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inverter_ref TEXT NOT NULL,\n        "
                "replaced_on TEXT NOT NULL,\n        "
                "run_hours INTEGER NOT NULL,\n        "
                "rated_hours INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "capacitor_bank",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "bank_ref TEXT NOT NULL,\n        "
                "capacitance_uf INTEGER NOT NULL,\n        "
                "minimum_uf INTEGER NOT NULL,\n        "
                "tested_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "firmware_config",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inverter_ref TEXT NOT NULL,\n        "
                "parameter TEXT NOT NULL,\n        "
                "value_w INTEGER NOT NULL,\n        "
                "rated_w INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        63,
        (
            entity_table(
                "hedgerow_planting",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "length_m INTEGER NOT NULL,\n        "
                "plants INTEGER NOT NULL,\n        "
                "survival_bp INTEGER NOT NULL,\n        "
                "planted_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "pond_creation",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "area_m2 INTEGER NOT NULL,\n        "
                "depth_mm INTEGER NOT NULL,\n        "
                "liner_mm INTEGER NOT NULL,\n        "
                "dug_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "bat_box",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "box_ref TEXT NOT NULL,\n        "
                "height_m_x10 INTEGER NOT NULL,\n        "
                "minimum_height_m_x10 INTEGER NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "wildflower_strip",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "area_m2 INTEGER NOT NULL,\n        "
                "species_count INTEGER NOT NULL,\n        "
                "minimum_species INTEGER NOT NULL,\n        "
                "sown_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        64,
        (
            entity_table(
                "direct_debit_mandate",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "mandate_ref TEXT NOT NULL,\n        "
                "signed_on TEXT NOT NULL,\n        "
                "max_amount_cents INTEGER NOT NULL,\n        "
                "typical_cents INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "late_payment_charge",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "overdue_cents INTEGER NOT NULL,\n        "
                "days_late INTEGER NOT NULL,\n        "
                "rate_bp INTEGER NOT NULL,\n        "
                "charge_cents INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "refund_record",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "paid_cents INTEGER NOT NULL,\n        "
                "refunded_on TEXT NOT NULL,\n        "
                "reason TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "write_off",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "age_days INTEGER NOT NULL,\n        "
                "minimum_age_days INTEGER NOT NULL,\n        "
                "approved_by TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        65,
        (
            entity_table(
                "access_track_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "rut_depth_mm INTEGER NOT NULL,\n        "
                "limit_mm INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "drainage_ditch_clearance",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "cleared_on TEXT NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "planned_m INTEGER NOT NULL,\n        "
                "cost_cents INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "fence_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "breaches INTEGER NOT NULL,\n        "
                "posts_checked INTEGER NOT NULL,\n        "
                "condition TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "grazing_agreement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "grazer TEXT NOT NULL,\n        "
                "sheep_count INTEGER NOT NULL,\n        "
                "max_sheep INTEGER NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        66,
        (
            entity_table(
                "outage_notice",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "starts_on TEXT NOT NULL,\n        "
                "duration_hours INTEGER NOT NULL,\n        "
                "notice_days INTEGER NOT NULL,\n        "
                "minimum_notice_days INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "switching_order",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "circuit_ref TEXT NOT NULL,\n        "
                "scheduled_on TEXT NOT NULL,\n        "
                "steps INTEGER NOT NULL,\n        "
                "checked_steps INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "protection_setting",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "relay_ref TEXT NOT NULL,\n        "
                "pickup_a INTEGER NOT NULL,\n        "
                "rating_a INTEGER NOT NULL,\n        "
                "set_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "metering_point",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "mpan_ref TEXT NOT NULL,\n        "
                "capacity_kw INTEGER NOT NULL,\n        "
                "export_kw INTEGER NOT NULL,\n        "
                "registered_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        67,
        (
            entity_table(
                "soiling_measurement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "measured_on TEXT NOT NULL,\n        "
                "loss_bp INTEGER NOT NULL,\n        "
                "clean_threshold_bp INTEGER NOT NULL,\n        "
                "action TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "hotspot_scan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "scanned_on TEXT NOT NULL,\n        "
                "hotspots INTEGER NOT NULL,\n        "
                "modules_scanned INTEGER NOT NULL,\n        "
                "replaced INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "connector_inspection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "inspected_on TEXT NOT NULL,\n        "
                "checked INTEGER NOT NULL,\n        "
                "failed INTEGER NOT NULL,\n        "
                "remade INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "string_balance_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "spread_bp INTEGER NOT NULL,\n        "
                "limit_bp INTEGER NOT NULL,\n        "
                "strings INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        68,
        (
            entity_table(
                "permit_audit",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "audited_on TEXT NOT NULL,\n        "
                "permits_checked INTEGER NOT NULL,\n        "
                "findings INTEGER NOT NULL,\n        "
                "findings_closed INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "lifting_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "load_ref TEXT NOT NULL,\n        "
                "load_kg INTEGER NOT NULL,\n        "
                "crane_capacity_kg INTEGER NOT NULL,\n        "
                "lift_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "confined_space_entry",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "space_ref TEXT NOT NULL,\n        "
                "entered_on TEXT NOT NULL,\n        "
                "oxygen_bp INTEGER NOT NULL,\n        "
                "minimum_oxygen_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "incident_action",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "action_ref TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "closed_on TEXT NOT NULL,\n        "
                "status TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        69,
        (
            entity_table(
                "tender_bid",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "tender_ref TEXT NOT NULL,\n        "
                "bid_cents INTEGER NOT NULL,\n        "
                "floor_cents INTEGER NOT NULL,\n        "
                "submitted_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "framework_agreement",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "framework_ref TEXT NOT NULL,\n        "
                "ceiling_cents INTEGER NOT NULL,\n        "
                "committed_cents INTEGER NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "rebate_claim",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "claimed_cents INTEGER NOT NULL,\n        "
                "eligible_cents INTEGER NOT NULL,\n        "
                "claimed_on TEXT NOT NULL,\n        "
                "scheme TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "price_review",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "increase_bp INTEGER NOT NULL,\n        "
                "cap_bp INTEGER NOT NULL,\n        "
                "effective_on TEXT NOT NULL,\n        "
                "basis TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        70,
        (
            entity_table(
                "battery_cycle_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "recorded_on TEXT NOT NULL,\n        "
                "cycles INTEGER NOT NULL,\n        "
                "warranty_cycles INTEGER NOT NULL,\n        "
                "depth_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "battery_thermal_check",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "checked_on TEXT NOT NULL,\n        "
                "max_temp_c INTEGER NOT NULL,\n        "
                "limit_c INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "state_of_health_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "health_bp INTEGER NOT NULL,\n        "
                "minimum_bp INTEGER NOT NULL,\n        "
                "capacity_kwh INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "battery_augmentation",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "added_kwh INTEGER NOT NULL,\n        "
                "required_kwh INTEGER NOT NULL,\n        "
                "cost_cents INTEGER NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        71,
        (
            entity_table(
                "charger_uptime_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "recorded_on TEXT NOT NULL,\n        "
                "uptime_bp INTEGER NOT NULL,\n        "
                "target_bp INTEGER NOT NULL,\n        "
                "faults INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "session_dispute",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "charged_cents INTEGER NOT NULL,\n        "
                "correct_cents INTEGER NOT NULL,\n        "
                "raised_on TEXT NOT NULL,\n        "
                "reason TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "roaming_settlement",
                "partner TEXT NOT NULL,\n        "
                "gross_cents INTEGER NOT NULL,\n        "
                "fee_bp INTEGER NOT NULL,\n        "
                "net_cents INTEGER NOT NULL,\n        "
                "period_end_on TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "load_management_event",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "event_on TEXT NOT NULL,\n        "
                "capped_kw INTEGER NOT NULL,\n        "
                "limit_kw INTEGER NOT NULL,\n        "
                "sessions INTEGER NOT NULL,\n        ",
            ),
        ),
    ),
    (
        72,
        (
            entity_table(
                "wash_water_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "washed_on TEXT NOT NULL,\n        "
                "litres INTEGER NOT NULL,\n        "
                "permitted_litres INTEGER NOT NULL,\n        "
                "modules INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "borehole_abstraction",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "recorded_on TEXT NOT NULL,\n        "
                "cubic_metres INTEGER NOT NULL,\n        "
                "limit_m3 INTEGER NOT NULL,\n        "
                "meter_ref TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "runoff_sample",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "sampled_on TEXT NOT NULL,\n        "
                "sediment_mg_l INTEGER NOT NULL,\n        "
                "limit_mg_l INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "water_tank_level",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "measured_on TEXT NOT NULL,\n        "
                "level_bp INTEGER NOT NULL,\n        "
                "minimum_bp INTEGER NOT NULL,\n        "
                "tank_ref TEXT NOT NULL,\n        ",
            ),
        ),
    ),
    (
        73,
        (
            entity_table(
                "insurance_valuation",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "value_cents INTEGER NOT NULL,\n        "
                "insured_cents INTEGER NOT NULL,\n        "
                "valued_on TEXT NOT NULL,\n        "
                "valuer TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "spares_audit",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "audited_on TEXT NOT NULL,\n        "
                "lines_counted INTEGER NOT NULL,\n        "
                "lines_expected INTEGER NOT NULL,\n        "
                "variances INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "tool_calibration",
                "tool_ref TEXT NOT NULL,\n        "
                "calibrated_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "error_bp INTEGER NOT NULL,\n        "
                "limit_bp INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "vehicle_replacement",
                "vehicle_ref TEXT NOT NULL,\n        "
                "mileage_km INTEGER NOT NULL,\n        "
                "threshold_km INTEGER NOT NULL,\n        "
                "budget_cents INTEGER NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        ",
            ),
        ),
    ),
]
