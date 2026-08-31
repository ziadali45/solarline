"""Round-ten reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

__all__ = ["CHECKS_ROUND10", "checks_from", "field_checks"]

CHECKS_ROUND10: tuple[Check, ...] = field_checks(
    "accepted_snow_load_over|Accepted snow loads sat inside limit|"
    "snow_load_review_record|load_limit_kg_m2|load_kg_m2|accepted,filed|>",
    "completed_snow_clearing_short|Completed clearing rounds covered planned rows|"
    "snow_clearing_round|rows_planned|rows_cleared|completed,closed|<",
    "passed_ice_dams_over|Passed ice dam inspections sat inside allowance|"
    "ice_dam_inspection|dams_allowed|dams_found|passed,closed|>",
    "verified_meltwater_blocked|Verified meltwater checks cleared every channel|"
    "meltwater_drainage_check|channels_total|channels_clear|verified,closed|<",
    "accepted_winter_yield_low|Accepted winter yields met the floor|winter_yield_review|"
    "yield_floor_bp|yield_bp|accepted,filed|<",
    "verified_coating_thin|Verified coatings met thickness minimum|"
    "coating_thickness_check|minimum_um|thickness_um|verified,closed|<",
    "completed_rust_treatment_short|Completed rust batches covered due posts|"
    "rust_treatment_batch|posts_due|posts_treated|completed,closed|<",
    "passed_galvanising_failed|Passed galvanising audits passed every sample|"
    "galvanising_audit|samples_tested|samples_passed|passed,closed|<",
    "completed_anode_short|Completed anode records covered due anodes|"
    "anode_replacement_record|anodes_due|anodes_replaced|completed,closed|<",
    "accepted_corrosion_rate_over|Accepted corrosion rates sat inside limit|"
    "corrosion_rate_review|rate_limit_um_year|rate_um_year|accepted,filed|>",
    "completed_deterrent_short|Completed deterrent installs covered planned units|"
    "bird_deterrent_install|units_planned|units_installed|completed,closed|<",
    "reviewed_nests_over|Reviewed nesting surveys sat inside allowance|nesting_survey|"
    "nests_allowed|nests_found|reviewed,closed|>",
    "completed_rodent_visit_short|Completed rodent visits checked every station|"
    "rodent_control_visit|stations_total|stations_checked|completed,closed|<",
    "passed_gnaw_damage_over|Passed gnaw inspections damaged fewer than checked|"
    "cable_gnaw_inspection|cables_checked|cables_damaged|passed,closed|>",
    "verified_pest_treatment_short|Verified pest treatments covered required areas|"
    "pest_treatment_record|areas_required|areas_treated|verified,closed|<",
    "reviewed_thd_over|Reviewed harmonic surveys sat inside limit|harmonic_survey|"
    "thd_limit_bp|thd_bp|reviewed,closed|>",
    "completed_filter_tuning_short|Completed filter tuning covered due filters|"
    "filter_tuning_record|filters_due|filters_tuned|completed,closed|<",
    "accepted_flicker_over|Accepted flicker assessments sat inside limit|"
    "flicker_assessment|flicker_limit_milli|flicker_milli|accepted,filed|>",
    "passed_capacitor_failures_over|Passed capacitor checks failed fewer than checked|"
    "capacitor_bank_check|cans_checked|cans_failed|passed,closed|>",
    "accepted_pq_events_over|Accepted power quality reports sat inside allowance|"
    "power_quality_report|events_allowed|events_recorded|accepted,filed|>",
    "passed_insulation_below_minimum|Passed insulation tests met resistance minimum|"
    "insulation_resistance_test|minimum_mohm|resistance_mohm|passed,closed|<",
    "reviewed_discharge_over|Reviewed discharge surveys sat inside limit|"
    "partial_discharge_survey|discharge_limit_pc|discharge_pc|reviewed,closed|>",
    "accepted_cable_ageing_over|Accepted cable ageing sat inside limit|"
    "cable_ageing_review|ageing_limit_bp|ageing_bp|accepted,filed|>",
    "completed_joint_short|Completed joint records covered due joints|"
    "joint_replacement_record|joints_due|joints_replaced|completed,closed|<",
    "passed_sheath_failures_over|Passed sheath checks failed fewer than checked|"
    "sheath_integrity_check|sections_checked|sections_failed|passed,closed|>",
    "passed_loose_connectors_over|Passed torque checks loosened fewer than checked|"
    "connector_torque_check|connectors_checked|connectors_loose|passed,closed|>",
    "reviewed_mismatched_over|Reviewed mating audits mismatched fewer than audited|"
    "mating_audit_record|pairs_audited|pairs_mismatched|reviewed,closed|>",
    "completed_connector_short|Completed connector batches covered due connectors|"
    "connector_replacement_batch|connectors_due|connectors_replaced|completed,closed|<",
    "reviewed_contact_resistance_over|Reviewed contact surveys sat inside limit|"
    "contact_resistance_survey|resistance_limit_uohm|resistance_uohm|reviewed,closed|>",
    "passed_crimp_failures_over|Passed crimp checks failed fewer than tested|"
    "crimp_quality_check|crimps_tested|crimps_failed|passed,closed|>",
    "passed_breaker_slow|Passed breaker tests beat timing limit|breaker_timing_test|"
    "open_limit_ms|open_ms|passed,closed|>",
    "passed_hot_joints_over|Passed busbar inspections heated fewer than checked|"
    "busbar_inspection_record|joints_checked|joints_hot|passed,closed|>",
    "completed_mechanism_short|Completed mechanism visits covered due mechanisms|"
    "mechanism_service_visit|mechanisms_due|mechanisms_serviced|completed,closed|<",
    "verified_sf6_low|Verified sf6 checks met pressure minimum|sf6_pressure_check|"
    "minimum_mbar|pressure_mbar|verified,closed|<",
    "completed_cubicle_short|Completed cleaning records covered planned cubicles|"
    "switchgear_cleaning_record|cubicles_planned|cubicles_cleaned|completed,closed|<",
    "reviewed_oil_moisture_over|Reviewed oil analyses sat inside limit|"
    "oil_analysis_record|moisture_limit_ppm|moisture_ppm|reviewed,closed|>",
    "verified_cooling_fans_short|Verified fan checks ran every fan|cooling_fan_check|"
    "fans_total|fans_running|verified,closed|<",
    "completed_tap_changer_short|Completed tap services covered due operations|"
    "tap_changer_service|operations_due|operations_done|completed,closed|<",
    "accepted_winding_temp_over|Accepted winding reviews sat inside limit|"
    "winding_temperature_review|temp_limit_c|temp_c|accepted,filed|>",
    "passed_buchholz_failures_over|Passed buchholz tests failed fewer than tested|"
    "buchholz_relay_test|trips_tested|trips_failed|passed,closed|>",
    "passed_relay_failures_over|Passed relay tests failed fewer than tested|"
    "relay_injection_test|elements_tested|elements_failed|passed,closed|>",
    "reviewed_wrong_settings_over|Reviewed setting audits wronged fewer than checked|"
    "setting_audit_record|settings_checked|settings_wrong|reviewed,closed|>",
    "accepted_event_review_short|Accepted event reviews covered every event|"
    "event_record_review|events_total|events_reviewed|accepted,filed|<",
    "passed_trip_voltage_low|Passed trip tests met voltage minimum|battery_trip_test|"
    "minimum_mv|voltage_mv|passed,closed|<",
    "completed_relay_update_short|Completed firmware updates covered due relays|"
    "relay_firmware_update|relays_due|relays_updated|completed,closed|<",
    "passed_fibre_loss_over|Passed fibre tests sat inside loss limit|fibre_loss_test|"
    "loss_limit_mdb|loss_mdb|passed,closed|>",
    "reviewed_radio_signal_low|Reviewed radio surveys sat inside loss limit|"
    "radio_survey_record|loss_limit_db|signal_loss_db|reviewed,closed|>",
    "accepted_latency_over|Accepted latency reviews sat inside limit|"
    "network_latency_review|latency_limit_ms|latency_ms|accepted,filed|>",
    "passed_misaligned_over|Passed alignment checks misaligned fewer than checked|"
    "antenna_alignment_check|antennas_checked|antennas_misaligned|passed,closed|>",
    "completed_cabinet_short|Completed cabinet services covered due cabinets|"
    "comms_cabinet_service|cabinets_due|cabinets_serviced|completed,closed|<",
    "passed_sensor_drift_over|Passed calibrations sat inside drift limit|"
    "pyranometer_calibration|drift_limit_bp|drift_bp|passed,closed|>",
    "verified_anemometer_over|Verified anemometers read inside reference|"
    "anemometer_check_record|reference_kmh|reading_kmh|verified,closed|>",
    "reviewed_faulty_sensors_over|Reviewed sensor audits faulted fewer than checked|"
    "temperature_sensor_audit|sensors_checked|sensors_faulty|reviewed,closed|>",
    "completed_sensor_cleaning_short|Completed sensor cleaning covered due sensors|"
    "soiling_sensor_cleaning|sensors_due|sensors_cleaned|completed,closed|<",
    "completed_logger_short|Completed logger services covered due loggers|"
    "data_logger_service|loggers_due|loggers_serviced|completed,closed|<",
    "passed_iv_failures_over|Passed IV traces failed fewer than traced|iv_curve_trace|"
    "strings_traced|strings_failed|passed,closed|>",
    "reviewed_string_deviation_over|Reviewed comparisons sat inside deviation limit|"
    "string_current_comparison|deviation_limit_bp|deviation_bp|reviewed,closed|>",
    "passed_tracer_error_over|Passed tracer calibrations sat inside error limit|"
    "tracer_calibration_record|error_limit_bp|error_bp|passed,closed|>",
    "passed_diode_failures_over|Passed diode tests failed fewer than tested|"
    "bypass_diode_test|diodes_tested|diodes_failed|passed,closed|>",
    "completed_flash_below_over|Completed flash batches below fewer than tested|"
    "module_flash_test_batch|modules_tested|modules_below|completed,closed|>",
    "accepted_degradation_over|Accepted degradation rates sat inside limit|"
    "degradation_rate_review|rate_limit_bp|rate_bp|accepted,filed|>",
    "verified_lid_loss_over|Verified light loss sat inside limit|"
    "light_induced_loss_check|loss_limit_bp|loss_bp|verified,closed|>",
    "accepted_pid_over|Accepted potential reviews sat inside limit|"
    "potential_induced_review|pid_limit_bp|pid_bp|accepted,filed|>",
    "settled_claim_over_shortfall|Settled claims sat inside measured shortfall|"
    "output_warranty_claim|shortfall_kwh|claim_kwh|settled,closed|>",
    "completed_ageing_failed_over|Completed ageing samples failed fewer than tested|"
    "module_ageing_sample|samples_tested|samples_failed|completed,closed|>",
    "verified_cameras_offline|Verified camera checks worked every camera|"
    "cctv_camera_check|cameras_total|cameras_working|verified,closed|<",
    "passed_alarm_failures_over|Passed alarm tests failed fewer than tested|"
    "intruder_alarm_test|zones_tested|zones_failed|passed,closed|>",
    "completed_patrol_short|Completed patrol rounds visited every checkpoint|"
    "patrol_round_record|checkpoints_total|checkpoints_visited|completed,closed|<",
    "completed_gate_short|Completed gate services covered due gates|gate_motor_service|"
    "gates_due|gates_serviced|completed,closed|<",
    "reviewed_security_lights_out|Reviewed lighting audits worked every light|"
    "security_lighting_audit|lights_total|lights_working|reviewed,closed|<",
    "passed_fence_damage_over|Passed fence inspections damaged fewer than checked|"
    "fence_line_inspection|metres_checked|metres_damaged|passed,closed|>",
    "completed_mesh_short|Completed mesh batches covered due panels|mesh_repair_batch|"
    "panels_due|panels_repaired|completed,closed|<",
    "completed_fence_post_short|Completed post records covered due posts|"
    "post_replacement_record|posts_due|posts_replaced|completed,closed|<",
    "reviewed_signage_missing|Reviewed signage audits presented every sign|"
    "access_signage_audit|signs_required|signs_present|reviewed,closed|<",
    "passed_broken_spans_over|Passed wire checks broke fewer than checked|"
    "barbed_wire_check|spans_checked|spans_broken|passed,closed|>",
    "reviewed_gullies_over|Reviewed erosion surveys sat inside allowance|"
    "erosion_survey_record|gullies_allowed|gullies_found|reviewed,closed|>",
    "completed_gully_short|Completed gully batches covered due gullies|"
    "gully_repair_batch|gullies_due|gullies_repaired|completed,closed|<",
    "accepted_ground_cover_low|Accepted cover assessments met the floor|"
    "ground_cover_assessment|cover_floor_bp|cover_bp|accepted,filed|<",
    "passed_sediment_failed_over|Passed sediment checks failed fewer than checked|"
    "sediment_fence_check|metres_checked|metres_failed|passed,closed|>",
    "completed_topsoil_short|Completed restoration covered planned hectares|"
    "topsoil_restoration_record|hectares_planned|hectares_restored|completed,closed|<",
    "verified_room_airflow_low|Verified airflow checks met the minimum|"
    "room_airflow_check|minimum_m3h|airflow_m3h|verified,closed|<",
    "completed_filter_change_short|Completed filter changes covered due filters|"
    "filter_change_record|filters_due|filters_changed|completed,closed|<",
    "accepted_room_temp_over|Accepted temperature reviews sat inside limit|"
    "room_temperature_review|temp_limit_c|temp_c|accepted,filed|>",
    "passed_blocked_louvres_over|Passed louvre inspections blocked fewer than checked|"
    "louvre_inspection_record|louvres_checked|louvres_blocked|passed,closed|>",
    "verified_humidity_over|Verified humidity checks sat inside limit|"
    "humidity_control_check|humidity_limit_bp|humidity_bp|verified,closed|>",
    "passed_generator_starts_failed|Passed start tests passed every start|"
    "generator_start_test|starts_tested|starts_passed|passed,closed|<",
    "verified_fuel_water_over|Verified fuel checks sat inside water limit|"
    "fuel_quality_check|water_limit_ppm|water_ppm|verified,closed|>",
    "completed_load_bank_over|Completed load runs sat inside rating|load_bank_run_record|"
    "rated_kw|load_kw|completed,closed|>",
    "passed_fuel_over_capacity|Passed tank inspections sat inside capacity|"
    "fuel_tank_inspection|litres_capacity|litres_stored|passed,closed|>",
    "completed_generator_short|Completed generator visits covered due items|"
    "generator_service_visit|items_due|items_serviced|completed,closed|<",
    "reviewed_missing_locks_over|Reviewed lockout audits missed fewer than checked|"
    "lockout_audit_record|locks_checked|locks_missing|reviewed,closed|>",
    "accepted_isolation_short|Accepted isolations verified every point|"
    "isolation_verification|points_required|points_verified|accepted,filed|<",
    "verified_tag_stations_empty|Verified tag stations stocked every station|"
    "tag_station_check|stations_total|stations_stocked|verified,closed|<",
    "completed_hasp_short|Completed hasp batches covered due hasps|"
    "hasp_replacement_batch|hasps_due|hasps_replaced|completed,closed|<",
    "accepted_live_sources_over|Accepted energy reviews lived fewer than checked|"
    "stored_energy_review|sources_checked|sources_live|accepted,filed|>",
    "accepted_open_snags_over|Accepted snag lists opened fewer than total|"
    "snag_list_record|snags_total|snags_open|accepted,filed|>",
    "completed_defect_short|Completed closure batches covered due defects|"
    "defect_closure_batch|defects_due|defects_closed|completed,closed|<",
    "completed_handover_short|Completed handover walks covered every area|"
    "handover_walk_record|areas_total|areas_walked|completed,closed|<",
    "accepted_punch_review_short|Accepted punch reviews covered every item|"
    "punch_item_review|items_total|items_reviewed|accepted,filed|<",
    "verified_completion_short|Verified certificates met every condition|"
    "completion_certificate_check|conditions_total|conditions_met|verified,closed|<",
    "completed_subject_request_short|Completed subject requests covered due requests|"
    "data_subject_request|requests_due|requests_done|completed,closed|<",
    "accepted_retention_short|Accepted retention reviews covered due records|"
    "retention_review_record|records_due|records_reviewed|accepted,filed|<",
    "reviewed_stale_accounts_over|Reviewed access audits staled fewer than checked|"
    "access_audit_record|accounts_checked|accounts_stale|reviewed,closed|>",
    "reviewed_missing_consents_over|Reviewed consent audits missed fewer than checked|"
    "consent_record_audit|consents_checked|consents_missing|reviewed,closed|>",
    "completed_breach_drill_short|Completed breach drills covered required actions|"
    "breach_drill_record|actions_required|actions_done|completed,closed|<",
    "accepted_declaration_short|Accepted declarations covered every line|"
    "import_declaration_record|lines_total|lines_declared|accepted,filed|<",
    "settled_duty_short|Settled duty payments covered duty due|duty_payment_record|"
    "duty_due_cents|duty_paid_cents|settled,closed|<",
    "verified_missing_certificates_over|Verified origin checks missed fewer than checked|"
    "origin_certificate_check|certificates_checked|certificates_missing|verified,closed|"
    ">",
    "completed_pallets_over_capacity|Completed warehouse records sat inside capacity|"
    "bonded_warehouse_record|pallets_capacity|pallets_stored|completed,closed|>",
    "accepted_classification_short|Accepted classification reviews covered every line|"
    "tariff_classification_review|lines_total|lines_reviewed|accepted,filed|<",
    "completed_cycle_count_short|Completed cycle counts covered planned lines|"
    "cycle_count_record|lines_planned|lines_counted|completed,closed|<",
    "accepted_variance_over|Accepted variance reviews sat inside limit|"
    "variance_review_record|variance_limit|variance_units|accepted,filed|>",
    "verified_obsolete_over|Verified obsolescence checks obsoleted fewer than checked|"
    "obsolescence_check_record|lines_checked|lines_obsolete|verified,closed|>",
    "reviewed_wrong_bins_over|Reviewed bin audits wronged fewer than checked|"
    "bin_location_audit|bins_checked|bins_wrong|reviewed,closed|>",
    "completed_adjustment_short|Completed adjustments covered due adjustments|"
    "stock_adjustment_record|adjustments_due|adjustments_done|completed,closed|<",
    "completed_notice_short|Completed notice rounds covered required notices|"
    "neighbour_notice_record|notices_required|notices_sent|completed,closed|<",
    "completed_attendees_over|Completed meetings attended fewer than invited|"
    "community_meeting_record|invited|attendees|completed,closed|>",
    "completed_complaint_short|Completed complaint handling covered due complaints|"
    "complaint_handling_record|complaints_due|complaints_closed|completed,closed|<",
    "completed_visit_short|Completed stakeholder visits covered planned visits|"
    "stakeholder_visit_record|visits_planned|visits_done|completed,closed|<",
    "accepted_consent_short|Accepted consent reviews met every condition|"
    "consent_condition_review|conditions_total|conditions_met|accepted,filed|<",
    "completed_panel_recycling_short|Completed recycling batches covered due panels|"
    "panel_recycling_batch|panels_due|panels_recycled|completed,closed|<",
    "reviewed_diverted_over|Reviewed waste records diverted within total|"
    "packaging_waste_record|kg_total|kg_diverted|reviewed,closed|>",
    "completed_consignment_short|Completed consignments covered due drums|"
    "hazardous_consignment_record|drums_due|drums_shipped|completed,closed|<",
    "completed_spill_drill_short|Completed spill drills covered required actions|"
    "spill_response_drill|actions_required|actions_done|completed,closed|<",
    "reviewed_transfer_notes_over|Reviewed transfer audits missed fewer than checked|"
    "waste_transfer_audit|notes_checked|notes_missing|reviewed,closed|>",
    "completed_renewal_short|Completed renewals covered due authorisations|"
    "authorisation_renewal_record|renewals_due|renewals_done|completed,closed|<",
    "completed_refresher_short|Completed refresher batches covered due staff|"
    "refresher_training_batch|staff_due|staff_trained|completed,closed|<",
    "reviewed_passed_over|Reviewed assessments passed within assessed|"
    "competency_assessment_record|assessed|passed|reviewed,closed|>",
    "reviewed_expired_over|Reviewed permit audits expired fewer than checked|"
    "permit_holder_audit|holders_checked|holders_expired|reviewed,closed|>",
    "completed_induction_short|Completed inductions covered due starters|"
    "induction_completion_record|inductions_due|inductions_done|completed,closed|<",
    "accepted_stale_drawings_over|Accepted register reviews staled fewer than checked|"
    "drawing_register_review|drawings_checked|drawings_stale|accepted,filed|>",
    "completed_disposal_short|Completed disposals covered due boxes|"
    "retention_disposal_record|boxes_due|boxes_disposed|completed,closed|<",
    "completed_retrieval_short|Completed retrievals covered due requests|"
    "retrieval_audit_record|retrievals_due|retrievals_done|completed,closed|<",
    "verified_illegible_over|Verified scan checks illegible fewer than checked|"
    "scan_quality_check|pages_checked|pages_illegible|verified,closed|>",
    "reviewed_pack_sections_over|Reviewed handover packs missed fewer than checked|"
    "handover_pack_audit|sections_checked|sections_missing|reviewed,closed|>",
    "accepted_lease_obligations_short|Accepted lease reviews met every obligation|"
    "lease_obligation_review|obligations_total|obligations_met|accepted,filed|<",
    "verified_markers_over|Verified boundary inspections missed fewer than checked|"
    "boundary_inspection_record|markers_checked|markers_missing|verified,closed|>",
    "settled_rent_review_short|Settled rent reviews covered rent due|rent_review_record|"
    "rent_due_cents|rent_agreed_cents|settled,closed|<",
    "reviewed_wayleaves_over|Reviewed wayleave audits expired fewer than checked|"
    "wayleave_audit_record|agreements_checked|agreements_expired|reviewed,closed|>",
    "completed_restoration_short|Completed restoration covered due hectares|"
    "land_restoration_check|hectares_due|hectares_restored|completed,closed|<",
    "verified_drains_over|Verified drainage inspections blocked fewer than checked|"
    "drainage_inspection_record|drains_checked|drains_blocked|verified,closed|>",
    "reviewed_abstraction_over|Reviewed abstraction readings stayed inside licence|"
    "abstraction_meter_reading|kilolitres_licensed|kilolitres_used|reviewed,closed|>",
    "passed_flood_defences_over|Passed flood checks failed fewer than checked|"
    "flood_defence_check|defences_checked|defences_failed|passed,closed|>",
    "completed_silt_trap_short|Completed silt trap rounds covered due traps|"
    "silt_trap_service|traps_due|traps_serviced|completed,closed|<",
    "completed_water_sample_short|Completed sampling rounds covered due samples|"
    "water_sampling_round|samples_due|samples_taken|completed,closed|<",
    "completed_track_repair_short|Completed track repairs covered due metres|"
    "track_repair_record|metres_due|metres_repaired|completed,closed|<",
    "completed_gate_maintenance_short|Completed gate rounds covered due gates|"
    "gate_maintenance_record|gates_due|gates_serviced|completed,closed|<",
    "passed_bridge_failures_over|Passed bridge inspections failed fewer than checked|"
    "bridge_inspection_record|bridges_checked|bridges_failed|passed,closed|>",
    "reviewed_signs_over|Reviewed signage audits missed fewer than checked|"
    "wayfinding_sign_audit|signs_checked|signs_missing|reviewed,closed|>",
    "completed_gritting_short|Completed gritting rounds covered due routes|"
    "winter_gritting_round|routes_due|routes_gritted|completed,closed|<",
    "completed_watching_brief_short|Completed watching briefs covered required days|"
    "watching_brief_record|days_required|days_covered|completed,closed|<",
    "verified_structures_over|Verified structure checks damaged fewer than checked|"
    "listed_structure_check|structures_checked|structures_damaged|verified,closed|>",
    "completed_finds_short|Completed finds processing covered due finds|"
    "finds_processing_record|finds_due|finds_processed|completed,closed|<",
    "reviewed_heritage_over|Reviewed heritage surveys risked fewer than surveyed|"
    "heritage_condition_survey|features_surveyed|features_at_risk|reviewed,closed|>",
    "reviewed_zones_over|Reviewed exclusion audits breached fewer than checked|"
    "exclusion_zone_audit|zones_checked|zones_breached|reviewed,closed|>",
    "reviewed_noise_over|Reviewed acoustic surveys stayed inside limit|"
    "acoustic_survey_record|decibels_limit|decibels_measured|reviewed,closed|>",
    "completed_noise_complaint_short|Completed investigations covered due complaints|"
    "noise_complaint_investigation|complaints_due|complaints_investigated|"
    "completed,closed|<",
    "verified_barrier_over|Verified barrier checks damaged fewer than checked|"
    "acoustic_barrier_check|panels_checked|panels_damaged|verified,closed|>",
    "reviewed_hum_over|Reviewed hum audits noised fewer than checked|inverter_hum_audit|"
    "units_checked|units_noisy|reviewed,closed|>",
    "completed_night_noise_short|Completed monitoring covered due nights|"
    "night_noise_monitoring|nights_due|nights_monitored|completed,closed|<",
    "reviewed_glare_over|Reviewed glint assessments affected fewer than assessed|"
    "glint_assessment_record|receptors_assessed|receptors_affected|reviewed,closed|>",
    "completed_screening_short|Completed planting rounds covered due plants|"
    "screening_planting_round|plants_due|plants_set|completed,closed|<",
    "completed_glare_complaint_short|Completed complaint reviews covered due complaints|"
    "receptor_complaint_review|complaints_due|complaints_reviewed|completed,closed|<",
    "verified_screening_over|Verified screening checks damaged fewer than checked|"
    "screening_fence_check|panels_checked|panels_damaged|verified,closed|>",
    "completed_aviation_notice_short|Completed notice rounds covered required notices|"
    "aviation_glare_notice|notices_required|notices_sent|completed,closed|<",
)
