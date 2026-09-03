"""Literal migration DDL, round-ten era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

__all__ = ["MIGRATIONS_ROUND10", "entity_tables"]

MIGRATIONS_ROUND10: list[Migration] = [
    (
        97,
        entity_tables(
            "snow_load_review_record site_id>site load_kg_m2:i load_limit_kg_m2:i assessed_on:t "
            "method:t",
            "snow_clearing_round site_id>site rows_cleared:i rows_planned:i due_on:t cost_cents:i",
            "ice_dam_inspection site_id>site dams_found:i dams_allowed:i inspected_on:t "
            "inspector:t",
            "meltwater_drainage_check site_id>site channels_clear:i channels_total:i "
            "checked_on:t route_ref:t",
            "winter_yield_review site_id>site yield_bp:i yield_floor_bp:i reviewed_on:t "
            "snow_days:i",
        ),
    ),
    (
        98,
        entity_tables(
            "coating_thickness_check site_id>site thickness_um:i minimum_um:i checked_on:t "
            "gauge_ref:t",
            "rust_treatment_batch site_id>site posts_treated:i posts_due:i due_on:t cost_cents:i",
            "galvanising_audit site_id>site samples_passed:i samples_tested:i audited_on:t "
            "lab_ref:t",
            "anode_replacement_record site_id>site anodes_replaced:i anodes_due:i due_on:t "
            "cost_cents:i",
            "corrosion_rate_review site_id>site rate_um_year:i rate_limit_um_year:i "
            "reviewed_on:t coupon_ref:t",
        ),
    ),
    (
        99,
        entity_tables(
            "bird_deterrent_install site_id>site units_installed:i units_planned:i due_on:t "
            "cost_cents:i",
            "nesting_survey site_id>site nests_found:i nests_allowed:i surveyed_on:t ecologist:t",
            "rodent_control_visit site_id>site stations_checked:i stations_total:i visited_on:t "
            "activity_signs:i",
            "cable_gnaw_inspection site_id>site cables_checked:i cables_damaged:i "
            "inspected_on:t inspector:t",
            "pest_treatment_record site_id>site areas_treated:i areas_required:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        100,
        entity_tables(
            "harmonic_survey site_id>site thd_bp:i thd_limit_bp:i surveyed_on:t analyser_ref:t",
            "filter_tuning_record site_id>site filters_tuned:i filters_due:i due_on:t cost_cents:i",
            "flicker_assessment site_id>site flicker_milli:i flicker_limit_milli:i "
            "assessed_on:t meter_ref:t",
            "capacitor_bank_check site_id>site cans_checked:i cans_failed:i checked_on:t "
            "inspector:t",
            "power_quality_report site_id>site events_recorded:i events_allowed:i reported_on:t "
            "report_ref:t",
        ),
    ),
    (
        101,
        entity_tables(
            "insulation_resistance_test site_id>site resistance_mohm:i minimum_mohm:i "
            "tested_on:t tester_ref:t",
            "partial_discharge_survey site_id>site discharge_pc:i discharge_limit_pc:i "
            "surveyed_on:t detector_ref:t",
            "cable_ageing_review site_id>site ageing_bp:i ageing_limit_bp:i reviewed_on:t "
            "cable_years:i",
            "joint_replacement_record site_id>site joints_replaced:i joints_due:i due_on:t "
            "cost_cents:i",
            "sheath_integrity_check site_id>site sections_checked:i sections_failed:i "
            "checked_on:t inspector:t",
        ),
    ),
    (
        102,
        entity_tables(
            "connector_torque_check site_id>site connectors_checked:i connectors_loose:i "
            "checked_on:t inspector:t",
            "mating_audit_record site_id>site pairs_audited:i pairs_mismatched:i audited_on:t "
            "audit_ref:t",
            "connector_replacement_batch site_id>site connectors_replaced:i connectors_due:i "
            "due_on:t cost_cents:i",
            "contact_resistance_survey site_id>site resistance_uohm:i resistance_limit_uohm:i "
            "surveyed_on:t meter_ref:t",
            "crimp_quality_check site_id>site crimps_tested:i crimps_failed:i checked_on:t "
            "lab_ref:t",
        ),
    ),
    (
        103,
        entity_tables(
            "breaker_timing_test site_id>site open_ms:i open_limit_ms:i tested_on:t tester_ref:t",
            "busbar_inspection_record site_id>site joints_checked:i joints_hot:i inspected_on:t "
            "inspector:t",
            "mechanism_service_visit site_id>site mechanisms_serviced:i mechanisms_due:i "
            "due_on:t cost_cents:i",
            "sf6_pressure_check site_id>site pressure_mbar:i minimum_mbar:i checked_on:t "
            "gauge_ref:t",
            "switchgear_cleaning_record site_id>site cubicles_cleaned:i cubicles_planned:i "
            "due_on:t cost_cents:i",
        ),
    ),
    (
        104,
        entity_tables(
            "oil_analysis_record site_id>site moisture_ppm:i moisture_limit_ppm:i sampled_on:t "
            "lab_ref:t",
            "cooling_fan_check site_id>site fans_running:i fans_total:i checked_on:t inspector:t",
            "tap_changer_service site_id>site operations_done:i operations_due:i due_on:t "
            "cost_cents:i",
            "winding_temperature_review site_id>site temp_c:i temp_limit_c:i reviewed_on:t "
            "sensor_ref:t",
            "buchholz_relay_test site_id>site trips_tested:i trips_failed:i tested_on:t "
            "tester_ref:t",
        ),
    ),
    (
        105,
        entity_tables(
            "relay_injection_test site_id>site elements_tested:i elements_failed:i tested_on:t "
            "tester_ref:t",
            "setting_audit_record site_id>site settings_checked:i settings_wrong:i audited_on:t "
            "audit_ref:t",
            "event_record_review site_id>site events_reviewed:i events_total:i reviewed_on:t "
            "reviewer:t",
            "battery_trip_test site_id>site voltage_mv:i minimum_mv:i tested_on:t meter_ref:t",
            "relay_firmware_update site_id>site relays_updated:i relays_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        106,
        entity_tables(
            "fibre_loss_test site_id>site loss_mdb:i loss_limit_mdb:i tested_on:t tester_ref:t",
            "radio_survey_record site_id>site signal_loss_db:i loss_limit_db:i surveyed_on:t "
            "radio_ref:t",
            "network_latency_review site_id>site latency_ms:i latency_limit_ms:i reviewed_on:t "
            "probe_ref:t",
            "antenna_alignment_check site_id>site antennas_checked:i antennas_misaligned:i "
            "checked_on:t inspector:t",
            "comms_cabinet_service site_id>site cabinets_serviced:i cabinets_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        107,
        entity_tables(
            "pyranometer_calibration site_id>site drift_bp:i drift_limit_bp:i calibrated_on:t "
            "lab_ref:t",
            "anemometer_check_record site_id>site reading_kmh:i reference_kmh:i checked_on:t "
            "inspector:t",
            "temperature_sensor_audit site_id>site sensors_checked:i sensors_faulty:i "
            "audited_on:t audit_ref:t",
            "soiling_sensor_cleaning site_id>site sensors_cleaned:i sensors_due:i due_on:t "
            "cost_cents:i",
            "data_logger_service site_id>site loggers_serviced:i loggers_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        108,
        entity_tables(
            "iv_curve_trace site_id>site strings_traced:i strings_failed:i traced_on:t "
            "tracer_ref:t",
            "string_current_comparison site_id>site deviation_bp:i deviation_limit_bp:i "
            "compared_on:t method:t",
            "tracer_calibration_record site_id>site error_bp:i error_limit_bp:i calibrated_on:t "
            "lab_ref:t",
            "bypass_diode_test site_id>site diodes_tested:i diodes_failed:i tested_on:t "
            "inspector:t",
            "module_flash_test_batch site_id>site modules_tested:i modules_below:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        109,
        entity_tables(
            "degradation_rate_review site_id>site rate_bp:i rate_limit_bp:i reviewed_on:t "
            "array_years:i",
            "light_induced_loss_check site_id>site loss_bp:i loss_limit_bp:i checked_on:t method:t",
            "potential_induced_review site_id>site pid_bp:i pid_limit_bp:i reviewed_on:t lab_ref:t",
            "output_warranty_claim site_id>site claim_kwh:i shortfall_kwh:i due_on:t claim_cents:i",
            "module_ageing_sample site_id>site samples_tested:i samples_failed:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        110,
        entity_tables(
            "cctv_camera_check site_id>site cameras_working:i cameras_total:i checked_on:t "
            "inspector:t",
            "intruder_alarm_test site_id>site zones_tested:i zones_failed:i tested_on:t "
            "tester_ref:t",
            "patrol_round_record site_id>site checkpoints_visited:i checkpoints_total:i "
            "due_on:t cost_cents:i",
            "gate_motor_service site_id>site gates_serviced:i gates_due:i due_on:t cost_cents:i",
            "security_lighting_audit site_id>site lights_working:i lights_total:i audited_on:t "
            "audit_ref:t",
        ),
    ),
    (
        111,
        entity_tables(
            "fence_line_inspection site_id>site metres_checked:i metres_damaged:i "
            "inspected_on:t inspector:t",
            "mesh_repair_batch site_id>site panels_repaired:i panels_due:i due_on:t cost_cents:i",
            "post_replacement_record site_id>site posts_replaced:i posts_due:i due_on:t "
            "cost_cents:i",
            "signage_audit_record site_id>site signs_present:i signs_required:i audited_on:t "
            "audit_ref:t",
            "barbed_wire_check site_id>site spans_checked:i spans_broken:i checked_on:t "
            "inspector:t",
        ),
    ),
    (
        112,
        entity_tables(
            "erosion_survey_record site_id>site gullies_found:i gullies_allowed:i surveyed_on:t "
            "surveyor:t",
            "gully_repair_batch site_id>site gullies_repaired:i gullies_due:i due_on:t "
            "cost_cents:i",
            "ground_cover_assessment site_id>site cover_bp:i cover_floor_bp:i assessed_on:t "
            "method:t",
            "sediment_fence_check site_id>site metres_checked:i metres_failed:i checked_on:t "
            "inspector:t",
            "topsoil_restoration_record site_id>site hectares_restored:i hectares_planned:i "
            "due_on:t cost_cents:i",
        ),
    ),
    (
        113,
        entity_tables(
            "room_airflow_check site_id>site airflow_m3h:i minimum_m3h:i checked_on:t meter_ref:t",
            "filter_change_record site_id>site filters_changed:i filters_due:i due_on:t "
            "cost_cents:i",
            "room_temperature_review site_id>site temp_c:i temp_limit_c:i reviewed_on:t "
            "sensor_ref:t",
            "louvre_inspection_record site_id>site louvres_checked:i louvres_blocked:i "
            "inspected_on:t inspector:t",
            "humidity_control_check site_id>site humidity_bp:i humidity_limit_bp:i checked_on:t "
            "sensor_ref:t",
        ),
    ),
    (
        114,
        entity_tables(
            "generator_start_test site_id>site starts_passed:i starts_tested:i tested_on:t "
            "tester_ref:t",
            "fuel_quality_check site_id>site water_ppm:i water_limit_ppm:i checked_on:t lab_ref:t",
            "load_bank_run_record site_id>site load_kw:i rated_kw:i due_on:t cost_cents:i",
            "fuel_tank_inspection site_id>site litres_stored:i litres_capacity:i inspected_on:t "
            "inspector:t",
            "generator_service_visit site_id>site items_serviced:i items_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        115,
        entity_tables(
            "lockout_audit_record site_id>site locks_checked:i locks_missing:i audited_on:t "
            "auditor:t",
            "isolation_verification site_id>site points_verified:i points_required:i "
            "verified_on:t verifier:t",
            "tag_station_check site_id>site stations_stocked:i stations_total:i checked_on:t "
            "inspector:t",
            "hasp_replacement_batch site_id>site hasps_replaced:i hasps_due:i due_on:t "
            "cost_cents:i",
            "stored_energy_review site_id>site sources_checked:i sources_live:i reviewed_on:t "
            "reviewer:t",
        ),
    ),
    (
        116,
        entity_tables(
            "snag_list_record site_id>site snags_open:i snags_total:i listed_on:t inspector:t",
            "defect_closure_batch site_id>site defects_closed:i defects_due:i due_on:t "
            "cost_cents:i",
            "handover_walk_record site_id>site areas_walked:i areas_total:i walked_on:t lead:t",
            "punch_item_review site_id>site items_reviewed:i items_total:i reviewed_on:t "
            "reviewer:t",
            "completion_certificate_check site_id>site conditions_met:i conditions_total:i "
            "due_on:t retention_cents:i",
        ),
    ),
    (
        117,
        entity_tables(
            "data_subject_request customer_id>customer requests_done:i requests_due:i due_on:t "
            "handler:t",
            "retention_review_record site_id>site records_reviewed:i records_due:i "
            "reviewed_on:t reviewer:t",
            "access_audit_record site_id>site accounts_checked:i accounts_stale:i audited_on:t "
            "auditor:t",
            "consent_record_audit customer_id>customer consents_checked:i consents_missing:i "
            "audited_on:t auditor:t",
            "breach_drill_record site_id>site actions_done:i actions_required:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        118,
        entity_tables(
            "import_declaration_record site_id>site lines_declared:i lines_total:i "
            "declared_on:t broker_ref:t",
            "duty_payment_record site_id>site duty_paid_cents:i duty_due_cents:i due_on:t "
            "receipt_ref:t",
            "origin_certificate_check site_id>site certificates_checked:i "
            "certificates_missing:i checked_on:t inspector:t",
            "bonded_warehouse_record site_id>site pallets_stored:i pallets_capacity:i due_on:t "
            "cost_cents:i",
            "tariff_classification_review site_id>site lines_reviewed:i lines_total:i "
            "reviewed_on:t reviewer:t",
        ),
    ),
    (
        119,
        entity_tables(
            "cycle_count_record site_id>site lines_counted:i lines_planned:i counted_on:t "
            "counter:t",
            "variance_review_record site_id>site variance_units:i variance_limit:i "
            "reviewed_on:t reviewer:t",
            "obsolescence_check_record site_id>site lines_checked:i lines_obsolete:i "
            "checked_on:t provision_cents:i",
            "bin_location_audit site_id>site bins_checked:i bins_wrong:i audited_on:t auditor:t",
            "stock_adjustment_record site_id>site adjustments_done:i adjustments_due:i due_on:t "
            "value_cents:i",
        ),
    ),
    (
        120,
        entity_tables(
            "neighbour_notice_record site_id>site notices_sent:i notices_required:i due_on:t "
            "method:t",
            "community_meeting_record site_id>site attendees:i invited:i held_on:t chair:t",
            "complaint_handling_record site_id>site complaints_closed:i complaints_due:i "
            "due_on:t cost_cents:i",
            "stakeholder_visit_record site_id>site visits_done:i visits_planned:i due_on:t host:t",
            "consent_condition_review site_id>site conditions_met:i conditions_total:i "
            "reviewed_on:t reviewer:t",
        ),
    ),
    (
        121,
        entity_tables(
            "panel_recycling_batch site_id>site panels_recycled:i panels_due:i due_on:t "
            "cost_cents:i",
            "packaging_waste_record site_id>site kg_diverted:i kg_total:i weighed_on:t "
            "contractor:t",
            "hazardous_consignment_record site_id>site drums_shipped:i drums_due:i due_on:t "
            "carrier_ref:t",
            "spill_response_drill site_id>site actions_done:i actions_required:i due_on:t lead:t",
            "waste_transfer_audit site_id>site notes_checked:i notes_missing:i audited_on:t "
            "auditor:t",
        ),
    ),
    (
        122,
        entity_tables(
            "authorisation_renewal_record site_id>site renewals_done:i renewals_due:i due_on:t "
            "assessor:t",
            "refresher_training_batch site_id>site staff_trained:i staff_due:i due_on:t "
            "cost_cents:i",
            "competency_assessment_record site_id>site assessed:i passed:i assessed_on:t "
            "assessor:t",
            "permit_holder_audit site_id>site holders_checked:i holders_expired:i audited_on:t "
            "auditor:t",
            "induction_completion_record site_id>site inductions_done:i inductions_due:i "
            "due_on:t trainer:t",
        ),
    ),
    (
        123,
        entity_tables(
            "drawing_register_review site_id>site drawings_checked:i drawings_stale:i "
            "reviewed_on:t reviewer:t",
            "retention_disposal_record site_id>site boxes_disposed:i boxes_due:i due_on:t "
            "cost_cents:i",
            "retrieval_audit_record site_id>site retrievals_done:i retrievals_due:i due_on:t "
            "auditor:t",
            "scan_quality_check site_id>site pages_checked:i pages_illegible:i checked_on:t "
            "inspector:t",
            "handover_pack_audit site_id>site sections_checked:i sections_missing:i "
            "audited_on:t auditor:t",
        ),
    ),
    (
        124,
        entity_tables(
            "lease_obligation_review site_id>site obligations_met:i obligations_total:i "
            "reviewed_on:t reviewer:t",
            "boundary_inspection_record site_id>site markers_checked:i markers_missing:i "
            "inspected_on:t inspector:t",
            "rent_review_record site_id>site rent_agreed_cents:i rent_due_cents:i due_on:t "
            "agent_ref:t",
            "wayleave_audit_record site_id>site agreements_checked:i agreements_expired:i "
            "audited_on:t auditor:t",
            "land_restoration_check site_id>site hectares_restored:i hectares_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        125,
        entity_tables(
            "drainage_inspection_record site_id>site drains_checked:i drains_blocked:i "
            "inspected_on:t inspector:t",
            "abstraction_meter_reading site_id>site kilolitres_used:i kilolitres_licensed:i "
            "read_on:t meter_ref:t",
            "flood_defence_check site_id>site defences_checked:i defences_failed:i checked_on:t "
            "inspector:t",
            "silt_trap_service site_id>site traps_serviced:i traps_due:i due_on:t cost_cents:i",
            "water_sampling_round site_id>site samples_taken:i samples_due:i due_on:t lab_ref:t",
        ),
    ),
    (
        126,
        entity_tables(
            "track_repair_record site_id>site metres_repaired:i metres_due:i due_on:t cost_cents:i",
            "gate_maintenance_record site_id>site gates_serviced:i gates_due:i due_on:t "
            "contractor:t",
            "bridge_inspection_record site_id>site bridges_checked:i bridges_failed:i "
            "inspected_on:t inspector:t",
            "wayfinding_sign_audit site_id>site signs_checked:i signs_missing:i audited_on:t "
            "auditor:t",
            "winter_gritting_round site_id>site routes_gritted:i routes_due:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        127,
        entity_tables(
            "watching_brief_record site_id>site days_covered:i days_required:i due_on:t "
            "archaeologist:t",
            "listed_structure_check site_id>site structures_checked:i structures_damaged:i "
            "checked_on:t inspector:t",
            "finds_processing_record site_id>site finds_processed:i finds_due:i due_on:t "
            "cost_cents:i",
            "heritage_condition_survey site_id>site features_surveyed:i features_at_risk:i "
            "surveyed_on:t surveyor:t",
            "exclusion_zone_audit site_id>site zones_checked:i zones_breached:i audited_on:t "
            "auditor:t",
        ),
    ),
    (
        128,
        entity_tables(
            "acoustic_survey_record site_id>site decibels_measured:i decibels_limit:i "
            "surveyed_on:t consultant:t",
            "noise_complaint_investigation site_id>site complaints_investigated:i "
            "complaints_due:i due_on:t cost_cents:i",
            "acoustic_barrier_check site_id>site panels_checked:i panels_damaged:i checked_on:t "
            "inspector:t",
            "inverter_hum_audit site_id>site units_checked:i units_noisy:i audited_on:t auditor:t",
            "night_noise_monitoring site_id>site nights_monitored:i nights_due:i due_on:t method:t",
        ),
    ),
    (
        129,
        entity_tables(
            "glint_assessment_record site_id>site receptors_assessed:i receptors_affected:i "
            "assessed_on:t consultant:t",
            "screening_planting_round site_id>site plants_set:i plants_due:i due_on:t cost_cents:i",
            "receptor_complaint_review site_id>site complaints_reviewed:i complaints_due:i "
            "due_on:t handler:t",
            "screening_fence_check site_id>site panels_checked:i panels_damaged:i checked_on:t "
            "inspector:t",
            "aviation_glare_notice site_id>site notices_sent:i notices_required:i due_on:t "
            "method:t",
        ),
    ),
]
