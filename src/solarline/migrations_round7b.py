"""Literal migration DDL, round-seven era continued.

Split from migrations_round7 at the module size guard.  Shipped
DDL is never edited; a correction is a new migration appended
after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND7B: list[Migration] = [
    (
        38,
        (
            entity_table(
                "drone_flight",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "pilot TEXT NOT NULL,\n        "
                "airframe_serial TEXT NOT NULL,\n        "
                "flown_on TEXT NOT NULL,\n        "
                "duration_minutes INTEGER NOT NULL,\n        "
                "wind_ms_x10 INTEGER NOT NULL,",
            ),
            entity_table(
                "thermography_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "flight_id TEXT NOT NULL REFERENCES drone_flight(id),\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "coverage_bp INTEGER NOT NULL,\n        "
                "modules_scanned INTEGER NOT NULL,\n        "
                "hot_spots INTEGER NOT NULL,",
            ),
            entity_table(
                "defect_finding",
                "survey_id TEXT NOT NULL REFERENCES thermography_survey(id),\n        "
                "defect_kind TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,\n        "
                "module_count INTEGER NOT NULL,\n        "
                "location_ref TEXT NOT NULL,",
            ),
            entity_table(
                "imagery_delivery",
                "survey_id TEXT NOT NULL REFERENCES thermography_survey(id),\n        "
                "recipient TEXT NOT NULL,\n        "
                "delivered_on TEXT NOT NULL,\n        "
                "file_count INTEGER NOT NULL,\n        "
                "checksum TEXT NOT NULL,",
            ),
        ),
    ),
    (
        39,
        (
            entity_table(
                "obsolescence_notice",
                "part_ref TEXT NOT NULL,\n        "
                "manufacturer TEXT NOT NULL,\n        "
                "notice_on TEXT NOT NULL,\n        "
                "last_order_on TEXT NOT NULL,\n        "
                "severity TEXT NOT NULL,",
            ),
            entity_table(
                "last_time_buy",
                "notice_id TEXT NOT NULL REFERENCES obsolescence_notice(id),\n        "
                "quantity INTEGER NOT NULL,\n        "
                "unit_cost_cents INTEGER NOT NULL,\n        "
                "order_by_on TEXT NOT NULL,\n        "
                "cover_years INTEGER NOT NULL,",
            ),
            entity_table(
                "spare_forecast",
                "part_ref TEXT NOT NULL,\n        "
                "installed_base INTEGER NOT NULL,\n        "
                "annual_failure_bp INTEGER NOT NULL,\n        "
                "stock_on_hand INTEGER NOT NULL,\n        "
                "horizon_years INTEGER NOT NULL,",
            ),
            entity_table(
                "supersession",
                "old_part_ref TEXT NOT NULL,\n        "
                "new_part_ref TEXT NOT NULL,\n        "
                "compatibility TEXT NOT NULL,\n        "
                "effective_on TEXT NOT NULL,\n        "
                "notes TEXT NOT NULL,",
            ),
        ),
    ),
    (
        40,
        (
            entity_table(
                "access_track",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "name TEXT NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "load_rating_kg INTEGER NOT NULL,\n        "
                "surface TEXT NOT NULL,\n        "
                "inspected_on TEXT NOT NULL,",
            ),
            entity_table(
                "laydown_area",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "name TEXT NOT NULL,\n        "
                "capacity_m2 INTEGER NOT NULL,\n        "
                "used_m2 INTEGER NOT NULL,\n        "
                "available_from TEXT NOT NULL,\n        "
                "available_until TEXT NOT NULL,",
            ),
            entity_table(
                "traffic_management_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "max_movements_per_day INTEGER NOT NULL,\n        "
                "max_vehicle_kg INTEGER NOT NULL,\n        "
                "route_ref TEXT NOT NULL,\n        "
                "approved_on TEXT NOT NULL,",
            ),
            entity_table(
                "delivery_booking",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "supplier TEXT NOT NULL,\n        "
                "booked_on TEXT NOT NULL,\n        "
                "vehicle_kg INTEGER NOT NULL,\n        "
                "load_ref TEXT NOT NULL,",
            ),
            entity_table(
                "abnormal_load",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "load_ref TEXT NOT NULL,\n        "
                "mass_kg INTEGER NOT NULL,\n        "
                "length_m INTEGER NOT NULL,\n        "
                "movement_on TEXT NOT NULL,\n        "
                "escort_ref TEXT,",
            ),
        ),
    ),
    (
        41,
        (
            entity_table(
                "flood_risk_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "design_event_years INTEGER NOT NULL,\n        "
                "peak_depth_mm INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "drainage_plan",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "impermeable_area_m2 INTEGER NOT NULL,\n        "
                "design_rainfall_mm INTEGER NOT NULL,\n        "
                "attenuation_m3 INTEGER NOT NULL,\n        "
                "discharge_limit_lps INTEGER NOT NULL,",
            ),
            entity_table(
                "watercourse_consent",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "watercourse TEXT NOT NULL,\n        "
                "consent_ref TEXT NOT NULL,\n        "
                "granted_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,",
            ),
            entity_table(
                "silt_control",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "location_ref TEXT NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        "
                "inspection_due_on TEXT NOT NULL,",
            ),
            entity_table(
                "water_quality_sample",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "sampled_on TEXT NOT NULL,\n        "
                "turbidity_ntu_x10 INTEGER NOT NULL,\n        "
                "ph_x100 INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
        ),
    ),
    (
        42,
        (
            entity_table(
                "curtailment_instruction",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "instruction_ref TEXT NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "export_cap_w INTEGER NOT NULL,\n        "
                "reason TEXT NOT NULL,",
            ),
            entity_table(
                "flexibility_offer",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "market TEXT NOT NULL,\n        "
                "delivery_on TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "price_cents_per_mwh INTEGER NOT NULL,\n        "
                "duration_minutes INTEGER NOT NULL,",
            ),
            entity_table(
                "balancing_action",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "action_on TEXT NOT NULL,\n        "
                "direction TEXT NOT NULL,\n        "
                "instructed_wh INTEGER NOT NULL,\n        "
                "delivered_wh INTEGER NOT NULL,\n        "
                "settlement_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "export_limit",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "limit_w INTEGER NOT NULL,\n        "
                "effective_from TEXT NOT NULL,\n        "
                "effective_until TEXT NOT NULL,\n        "
                "agreement_ref TEXT NOT NULL,",
            ),
            entity_table(
                "ancillary_contract",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "service TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "availability_cents_per_mw_month INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        43,
        (
            entity_table(
                "repowering_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "current_capacity_w INTEGER NOT NULL,\n        "
                "proposed_capacity_w INTEGER NOT NULL,\n        "
                "current_yield_kwh INTEGER NOT NULL,\n        "
                "projected_yield_kwh INTEGER NOT NULL,",
            ),
            entity_table(
                "module_replacement_programme",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "modules_planned INTEGER NOT NULL,\n        "
                "modules_replaced INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "finishes_on TEXT NOT NULL,\n        "
                "budget_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "inverter_upgrade",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "old_model TEXT NOT NULL,\n        "
                "new_model TEXT NOT NULL,\n        "
                "old_capacity_w INTEGER NOT NULL,\n        "
                "new_capacity_w INTEGER NOT NULL,\n        "
                "upgraded_on TEXT NOT NULL,",
            ),
            entity_table(
                "yield_uplift_record",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "measured_from TEXT NOT NULL,\n        "
                "measured_until TEXT NOT NULL,\n        "
                "baseline_kwh INTEGER NOT NULL,\n        "
                "actual_kwh INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        44,
        (
            entity_table(
                "lightning_protection",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "protection_class TEXT NOT NULL,\n        "
                "air_terminal_count INTEGER NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        "
                "inspection_due_on TEXT NOT NULL,",
            ),
            entity_table(
                "earthing_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "resistance_milliohm INTEGER NOT NULL,\n        "
                "limit_milliohm INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,",
            ),
            entity_table(
                "surge_device",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "location_ref TEXT NOT NULL,\n        "
                "device_type TEXT NOT NULL,\n        "
                "rating_ka INTEGER NOT NULL,\n        "
                "installed_on TEXT NOT NULL,\n        "
                "replacement_due_on TEXT NOT NULL,",
            ),
            entity_table(
                "arc_flash_study",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "studied_on TEXT NOT NULL,\n        "
                "incident_energy_cal_x100 INTEGER NOT NULL,\n        "
                "working_distance_mm INTEGER NOT NULL,\n        "
                "ppe_category TEXT NOT NULL,",
            ),
        ),
    ),
]
