"""Literal migration DDL, round-seven era continued.

Split from migrations_round7 at the module size guard.  Shipped
DDL is never edited; a correction is a new migration appended
after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND7B: list[Migration] = [
    (
        38,
        entity_tables(
            "drone_flight site_id>site pilot:t airframe_serial:t flown_on:t duration_minutes:i "
            "wind_ms_x10:i ~",
            "thermography_survey site_id>site flight_id>drone_flight surveyed_on:t "
            "coverage_bp:i modules_scanned:i hot_spots:i ~",
            "defect_finding survey_id>thermography_survey defect_kind:t severity:t "
            "module_count:i location_ref:t ~",
            "imagery_delivery survey_id>thermography_survey recipient:t delivered_on:t "
            "file_count:i checksum:t ~",
        ),
    ),
    (
        39,
        entity_tables(
            "obsolescence_notice part_ref:t manufacturer:t notice_on:t last_order_on:t "
            "severity:t ~",
            "last_time_buy notice_id>obsolescence_notice quantity:i unit_cost_cents:i "
            "order_by_on:t cover_years:i ~",
            "spare_forecast part_ref:t installed_base:i annual_failure_bp:i stock_on_hand:i "
            "horizon_years:i ~",
            "supersession old_part_ref:t new_part_ref:t compatibility:t effective_on:t notes:t ~",
        ),
    ),
    (
        40,
        entity_tables(
            "access_track site_id>site name:t length_m:i load_rating_kg:i surface:t "
            "inspected_on:t ~",
            "laydown_area site_id>site name:t capacity_m2:i used_m2:i available_from:t "
            "available_until:t ~",
            "traffic_management_plan site_id>site max_movements_per_day:i max_vehicle_kg:i "
            "route_ref:t approved_on:t ~",
            "delivery_booking site_id>site supplier:t booked_on:t vehicle_kg:i load_ref:t ~",
            "abnormal_load site_id>site load_ref:t mass_kg:i length_m:i movement_on:t "
            "escort_ref:t? ~",
        ),
    ),
    (
        41,
        entity_tables(
            "flood_risk_assessment site_id>site assessed_on:t design_event_years:i "
            "peak_depth_mm:i verdict:t ~",
            "drainage_plan site_id>site impermeable_area_m2:i design_rainfall_mm:i "
            "attenuation_m3:i discharge_limit_lps:i ~",
            "watercourse_consent site_id>site watercourse:t consent_ref:t granted_on:t "
            "expires_on:t ~",
            "silt_control site_id>site kind:t location_ref:t installed_on:t inspection_due_on:t ~",
            "water_quality_sample site_id>site sampled_on:t turbidity_ntu_x10:i ph_x100:i "
            "verdict:t ~",
        ),
    ),
    (
        42,
        entity_tables(
            "curtailment_instruction site_id>site instruction_ref:t starts_on:t ends_on:t "
            "export_cap_w:i reason:t ~",
            "flexibility_offer site_id>site market:t delivery_on:t capacity_w:i "
            "price_cents_per_mwh:i duration_minutes:i ~",
            "balancing_action site_id>site action_on:t direction:t instructed_wh:i "
            "delivered_wh:i settlement_cents:i ~",
            "export_limit site_id>site limit_w:i effective_from:t effective_until:t "
            "agreement_ref:t ~",
            "ancillary_contract site_id>site service:t capacity_w:i "
            "availability_cents_per_mw_month:i starts_on:t ends_on:t ~",
        ),
    ),
    (
        43,
        entity_tables(
            "repowering_assessment site_id>site assessed_on:t current_capacity_w:i "
            "proposed_capacity_w:i current_yield_kwh:i projected_yield_kwh:i ~",
            "module_replacement_programme site_id>site modules_planned:i modules_replaced:i "
            "starts_on:t finishes_on:t budget_cents:i ~",
            "inverter_upgrade site_id>site old_model:t new_model:t old_capacity_w:i "
            "new_capacity_w:i upgraded_on:t ~",
            "yield_uplift_record site_id>site measured_from:t measured_until:t baseline_kwh:i "
            "actual_kwh:i ~",
        ),
    ),
    (
        44,
        entity_tables(
            "lightning_protection site_id>site protection_class:t air_terminal_count:i "
            "installed_on:t inspection_due_on:t ~",
            "earthing_test site_id>site tested_on:t resistance_milliohm:i limit_milliohm:i "
            "verdict:t ~",
            "surge_device site_id>site location_ref:t device_type:t rating_ka:i installed_on:t "
            "replacement_due_on:t ~",
            "arc_flash_study site_id>site studied_on:t incident_energy_cal_x100:i "
            "working_distance_mm:i ppe_category:t ~",
        ),
    ),
]
