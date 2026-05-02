"""Literal migration DDL, round-nine era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

__all__ = ["MIGRATIONS_ROUND9", "entity_tables"]

MIGRATIONS_ROUND9: list[Migration] = [
    (
        74,
        entity_tables(
            "thermal_scan site_id>site hotspots:i hotspot_limit:i scanned_on:t camera_ref:t",
            "cooling_check site_id>site airflow_bp:i minimum_airflow_bp:i checked_on:t method:t",
            "heat_derating_review site_id>site derating_bp:i derating_limit_bp:i reviewed_on:t "
            "ambient_c:i",
            "junction_box_inspection site_id>site boxes_checked:i boxes_failed:i inspected_on:t "
            "inspector:t",
            "thermal_remediation site_id>site actions_done:i actions_required:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        75,
        entity_tables(
            "tracker_stow_test site_id>site stow_seconds:i stow_limit_seconds:i tested_on:t "
            "wind_ref:t",
            "tracker_drive_check site_id>site drives_checked:i drives_faulty:i checked_on:t "
            "availability_bp:i",
            "backtracking_review site_id>site shading_saved_bp:i shading_target_bp:i "
            "reviewed_on:t rows:i",
            "tracker_battery_swap site_id>site batteries_swapped:i batteries_due:i due_on:t "
            "cost_cents:i",
            "tracker_angle_audit site_id>site angle_error_mdeg:i angle_limit_mdeg:i "
            "audited_on:t tool_ref:t",
        ),
    ),
    (
        76,
        entity_tables(
            "insulation_test site_id>site resistance_mohm:i minimum_mohm:i tested_on:t "
            "circuit_ref:t",
            "trench_inspection site_id>site depth_mm:i minimum_depth_mm:i inspected_on:t "
            "route_ref:t",
            "cable_joint_record site_id>site joints_made:i joints_tested:i jointed_on:t jointer:t",
            "cable_route_survey site_id>site length_m:i planned_length_m:i surveyed_on:t "
            "deviation_bp:i",
            "cable_replacement site_id>site metres_replaced:i metres_required:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        77,
        entity_tables(
            "earth_resistance_test site_id>site resistance_milliohm:i limit_milliohm:i "
            "tested_on:t electrode_ref:t",
            "electrode_inspection site_id>site electrodes_checked:i electrodes_failed:i "
            "inspected_on:t inspector:t",
            "bonding_audit site_id>site bonds_checked:i bonds_missing:i audited_on:t coverage_bp:i",
            "lightning_down_conductor_check site_id>site conductors_checked:i "
            "conductors_damaged:i checked_on:t route_ref:t",
            "earth_grid_extension site_id>site metres_added:i metres_planned:i due_on:t "
            "cost_cents:i",
        ),
    ),
    (
        78,
        entity_tables(
            "strike_counter_reading site_id>site strikes:i strike_limit:i read_on:t counter_ref:t",
            "surge_device_check site_id>site devices_checked:i devices_failed:i checked_on:t "
            "device_ref:t",
            "air_terminal_audit site_id>site terminals_checked:i terminals_damaged:i "
            "audited_on:t coverage_bp:i",
            "surge_replacement site_id>site devices_replaced:i devices_due:i due_on:t cost_cents:i",
            "lightning_risk_review site_id>site risk_bp:i risk_limit_bp:i reviewed_on:t "
            "standard_ref:t",
        ),
    ),
    (
        79,
        entity_tables(
            "drainage_check site_id>site channels_checked:i channels_blocked:i checked_on:t "
            "route_ref:t",
            "bund_inspection site_id>site bund_volume_l:i required_volume_l:i inspected_on:t "
            "bund_ref:t",
            "flood_plan_review site_id>site actions_done:i actions_required:i reviewed_on:t "
            "plan_ref:t",
            "culvert_clearance site_id>site culverts_cleared:i culverts_due:i due_on:t "
            "cost_cents:i",
            "water_level_sensor_check site_id>site sensors_checked:i sensors_faulty:i "
            "checked_on:t availability_bp:i",
        ),
    ),
    (
        80,
        entity_tables(
            "anchorage_check site_id>site anchors_checked:i anchors_loose:i checked_on:t "
            "zone_ref:t",
            "racking_seismic_review site_id>site capacity_bp:i demand_bp:i reviewed_on:t "
            "standard_ref:t",
            "post_event_inspection site_id>site rows_inspected:i rows_damaged:i inspected_on:t "
            "magnitude_milli:i",
            "anchor_retorque site_id>site anchors_torqued:i anchors_due:i due_on:t cost_cents:i",
            "foundation_movement_survey site_id>site movement_mm:i movement_limit_mm:i "
            "surveyed_on:t survey_ref:t",
        ),
    ),
    (
        81,
        entity_tables(
            "anemometer_check site_id>site reading_error_bp:i error_limit_bp:i checked_on:t "
            "sensor_ref:t",
            "uplift_review site_id>site resistance_bp:i uplift_demand_bp:i reviewed_on:t "
            "zone_ref:t",
            "storm_securing site_id>site items_secured:i items_required:i due_on:t storm_ref:t",
            "wind_damage_survey site_id>site panels_checked:i panels_damaged:i surveyed_on:t "
            "gust_kmh:i",
            "clamp_replacement site_id>site clamps_replaced:i clamps_due:i due_on:t cost_cents:i",
        ),
    ),
    (
        82,
        entity_tables(
            "hail_assessment site_id>site modules_checked:i modules_cracked:i assessed_on:t "
            "stone_mm:i",
            "glass_integrity_check site_id>site panels_tested:i panels_failed:i checked_on:t "
            "method:t",
            "hail_protection_review site_id>site cover_bp:i cover_target_bp:i reviewed_on:t "
            "insurer_ref:t",
            "cracked_module_swap site_id>site modules_swapped:i modules_due:i due_on:t "
            "cost_cents:i",
            "hail_sensor_check site_id>site hail_sensors_checked:i "
            "hail_sensors_faulty:i checked_on:t availability_bp:i",
        ),
    ),
    (
        83,
        entity_tables(
            "wash_cycle site_id>site rows_washed:i rows_planned:i washed_on:t water_litres:i",
            "soiling_recovery_check site_id>site recovery_bp:i recovery_target_bp:i "
            "checked_on:t method:t",
            "cleaning_water_account site_id>site litres_used:i litres_budget:i accounted_on:t "
            "cost_cents:i",
            "robot_cleaner_service site_id>site robots_serviced:i robots_due:i due_on:t "
            "cost_cents:i",
            "cleaning_contract_review customer_id>customer saving_bp:i saving_target_bp:i "
            "reviewed_on:t value_cents:i",
        ),
    ),
    (
        84,
        entity_tables(
            "array_mowing_round site_id>site hectares_mown:i hectares_planned:i due_on:t "
            "mowing_cost_cents:i",
            "sheep_grazing_rotation site_id>site ewes_grazing:i ewes_agreed:i rotation_on:t "
            "paddock_ref:t",
            "herbicide_application_record site_id>site litres_applied:i litres_permitted:i "
            "sprayed_on:t chemical_ref:t",
            "vegetation_shading_survey site_id>site shading_loss_bp:i shading_allowance_bp:i "
            "surveyed_on:t rows_affected:i",
            "firebreak_clearance site_id>site firebreak_metres:i firebreak_required_m:i "
            "cleared_on:t clearance_cost_cents:i",
            "invasive_species_treatment site_id>site plants_treated:i plants_found:i "
            "treated_on:t species_ref:t",
            "hedgerow_trimming site_id>site hedge_metres_trimmed:i hedge_metres_due:i "
            "trim_due_on:t trimming_cost_cents:i",
            "tree_canopy_assessment site_id>site canopy_height_cm:i canopy_limit_cm:i "
            "assessed_on:t tree_ref:t",
            "ground_cover_sowing site_id>site cover_established_bp:i cover_target_bp:i "
            "sown_on:t seed_kg:i",
            "erosion_control_works site_id>site gullies_repaired:i gullies_identified:i "
            "repair_due_on:t erosion_cost_cents:i",
        ),
    ),
    (
        85,
        entity_tables(
            "drone_survey_flight site_id>site flight_minutes:i flight_limit_minutes:i "
            "flown_on:t pilot_ref:t",
            "orthomosaic_delivery site_id>site tiles_delivered:i tiles_expected:i due_on:t "
            "processing_cost_cents:i",
            "defect_annotation_batch site_id>site defects_annotated:i defects_detected:i "
            "annotated_on:t annotation_confidence_bp:i",
            "image_georeferencing_run site_id>site georef_error_cm:i georef_tolerance_cm:i "
            "processed_on:t datum_ref:t",
            "camera_calibration_record site_id>site lens_drift_units:i lens_drift_limit:i "
            "calibrated_on:t lens_type:t",
            "flight_permission_grant site_id>site permissions_granted:i permissions_requested:i "
            "granted_on:t authority_ref:t",
            "imagery_archive_transfer site_id>site gigabytes_archived:i gigabytes_captured:i "
            "archived_on:t storage_cost_cents:i",
            "panel_defect_classification site_id>site classification_accuracy_bp:i "
            "accuracy_target_bp:i classified_on:t modules_classified:i",
            "drone_battery_rotation site_id>site batteries_rotated:i batteries_available:i "
            "rotated_on:t charger_ref:t",
            "aerial_shading_capture site_id>site shade_images_captured:i shade_images_planned:i "
            "capture_due_on:t altitude_m:i",
        ),
    ),
    (
        86,
        entity_tables(
            "scada_alarm_triage site_id>site alarms_triaged:i alarms_raised:i triaged_on:t "
            "shift_ref:t",
            "historian_data_backfill site_id>site records_backfilled:i records_missing:i "
            "backfilled_on:t backfill_completeness_bp:i",
            "rtu_polling_audit site_id>site rtus_polled:i rtus_registered:i polled_on:t "
            "failed_polls:i",
            "scada_time_sync_check site_id>site clock_drift_ms:i drift_limit_ms:i synced_on:t "
            "ntp_ref:t",
            "tag_mapping_review site_id>site mapping_errors:i mapping_error_limit:i "
            "reviewed_on:t plant_ref:t",
            "network_latency_probe site_id>site latency_ms:i latency_limit_ms:i probed_on:t "
            "link_ref:t",
            "data_completeness_report site_id>site completeness_score_bp:i "
            "completeness_target_bp:i reported_on:t tags_reported:i",
            "inverter_control_command site_id>site commands_acknowledged:i commands_issued:i "
            "commanded_on:t command_type:t",
            "scada_access_review site_id>site accounts_reviewed:i accounts_due_review:i "
            "due_on:t access_audit_cost_cents:i",
            "alarm_threshold_tuning site_id>site threshold_changes:i changes_approved:i "
            "tuned_on:t engineer_ref:t",
        ),
    ),
    (
        87,
        entity_tables(
            "metered_generation_settlement customer_id>customer megawatt_hours_settled:i "
            "megawatt_hours_metered:i settled_on:t settlement_value_cents:i",
            "imbalance_charge_review customer_id>customer imbalance_kwh:i "
            "imbalance_allowance_kwh:i reviewed_on:t imbalance_cost_cents:i",
            "ppa_invoice_run customer_id>customer invoices_issued:i invoices_due:i due_on:t "
            "invoiced_total_cents:i",
            "curtailment_compensation_claim customer_id>customer curtailed_mwh:i "
            "compensable_mwh:i claimed_on:t compensation_cents:i",
            "availability_payment_calculation customer_id>customer availability_score_bp:i "
            "availability_threshold_bp:i calculated_on:t availability_payment_cents:i",
            "deemed_generation_estimate site_id>site deemed_mwh:i deemed_cap_mwh:i "
            "estimated_on:t method_ref:t",
            "tariff_rate_application customer_id>customer tariff_uplift_bp:i uplift_cap_bp:i "
            "applied_on:t tariff_revenue_cents:i",
            "settlement_reconciliation customer_id>customer entries_reconciled:i "
            "entries_posted:i reconciled_on:t variance_count:i",
            "credit_note_issuance customer_id>customer credit_notes_issued:i "
            "credit_notes_approved:i issued_on:t credit_total_cents:i",
            "payment_run_authorisation customer_id>customer payments_authorised:i "
            "payments_scheduled:i authorised_on:t payment_total_cents:i",
        ),
    ),
    (
        88,
        entity_tables(
            "export_meter_reading site_id>site export_kwh:i export_capacity_kwh:i read_on:t "
            "meter_ref:t",
            "curtailment_instruction_log site_id>site instructions_followed:i "
            "instructions_received:i instructed_on:t curtailed_kw:i",
            "grid_compliance_certificate site_id>site compliance_score_bp:i "
            "compliance_minimum_bp:i certified_on:t standard_ref:t",
            "reactive_power_dispatch site_id>site reactive_kvar:i reactive_limit_kvar:i "
            "dispatched_on:t power_mode:t",
            "frequency_response_event site_id>site response_seconds:i "
            "response_deadline_seconds:i responded_on:t frequency_millihertz:i",
            "export_limit_breach_review site_id>site peak_export_kw:i export_limit_kw:i "
            "reviewed_on:t feeder_ref:t",
            "connection_agreement_renewal customer_id>customer clauses_agreed:i "
            "clauses_required:i due_on:t legal_cost_cents:i",
            "outage_notification_dispatch customer_id>customer notices_sent:i "
            "notices_required:i notified_on:t channel_ref:t",
            "ramp_rate_assessment site_id>site ramp_kw_per_minute:i ramp_limit_kw_per_minute:i "
            "assessed_on:t ramp_compliance_bp:i",
            "power_quality_survey site_id>site harmonic_distortion_bp:i distortion_limit_bp:i "
            "measured_on:t analyser_ref:t",
        ),
    ),
    (
        89,
        entity_tables(
            "nameplate_capacity_audit site_id>site declared_kw:i nameplate_kw:i audited_on:t "
            "plate_ref:t",
            "export_capacity_test site_id>site export_kw:i connection_kw:i tested_on:t "
            "headroom_bp:i",
            "availability_capacity_claim customer_id>customer available_bp:i contracted_bp:i "
            "claimed_on:t claim_cents:i",
            "curtailment_capacity_notice site_id>site curtailed_kw:i instructed_kw:i "
            "noticed_on:t operator_ref:t",
            "capacity_upgrade_plan site_id>site added_kw:i planned_kw:i due_on:t upgrade_cents:i",
            "inverter_loading_balance site_id>site dc_kw:i dc_limit_kw:i balanced_on:t "
            "string_count:i",
            "capacity_factor_review site_id>site factor_bp:i forecast_bp:i reviewed_on:t "
            "revenue_cents:i",
            "grid_capacity_reservation site_id>site reserved_kw:i offered_kw:i reserved_on:t "
            "reservation_cents:i",
            "peak_capacity_dispatch site_id>site dispatched_kw:i committed_kw:i dispatched_on:t "
            "market_ref:t",
            "capacity_shortfall_notice site_id>site shortfall_kw:i tolerance_kw:i notified_on:t "
            "surcharge_bp:i",
        ),
    ),
    (
        90,
        entity_tables(
            "spare_module_reserve site_id>site modules_held:i modules_required:i counted_on:t "
            "store_ref:t",
            "inverter_spare_stock site_id>site units_held:i units_minimum:i stocked_on:t "
            "stock_cents:i",
            "battery_reserve_hold site_id>site charge_bp:i reserve_floor_bp:i held_on:t mwh_held:i",
            "contingency_reserve_fund site_id>site fund_cents:i target_cents:i funded_on:t "
            "account_ref:t",
            "reserve_capacity_bid site_id>site bid_kw:i qualified_kw:i bid_on:t bid_cents:i",
            "genset_fuel_reserve site_id>site litres_held:i litres_minimum:i gauged_on:t "
            "tank_ref:t",
            "cleaning_water_reserve site_id>site tank_litres:i reserve_litres:i measured_on:t "
            "level_bp:i",
            "crew_reserve_roster site_id>site technicians_on_call:i technicians_required:i "
            "rostered_on:t region_ref:t",
            "reserve_replacement_schedule site_id>site units_scheduled:i units_due:i due_on:t "
            "schedule_cents:i",
            "insurance_reserve_estimate site_id>site reserve_cents:i exposure_cents:i "
            "estimated_on:t confidence_bp:i",
        ),
    ),
    (
        91,
        entity_tables(
            "frequency_response_delivery site_id>site response_kw:i contracted_kw:i "
            "delivered_on:t accuracy_bp:i",
            "reactive_power_support site_id>site kvar_supplied:i kvar_required:i supplied_on:t "
            "feeder_ref:t",
            "voltage_control_service site_id>site deviation_bp:i deviation_limit_bp:i "
            "controlled_on:t tap_changes:i",
            "black_start_drill site_id>site start_seconds:i start_limit_seconds:i drilled_on:t "
            "genset_ref:t",
            "inertia_emulation_setting site_id>site emulated_bp:i required_bp:i set_on:t "
            "inverter_ref:t",
            "ancillary_service_offer site_id>site offered_mw:i cap_mw:i offered_on:t offer_cents:i",
            "fast_frequency_reserve site_id>site deployed_kw:i instructed_kw:i deployed_on:t "
            "response_seconds:i",
            "power_factor_correction site_id>site power_factor_bp:i minimum_factor_bp:i "
            "corrected_on:t capacitor_steps:i",
            "ancillary_revenue_settlement customer_id>customer settled_cents:i invoiced_cents:i "
            "settled_on:t statement_ref:t",
            "grid_support_dispatch site_id>site support_kw:i requested_kw:i due_on:t "
            "dispatch_cents:i",
        ),
    ),
    (
        92,
        entity_tables(
            "carbon_offset_purchase site_id>site tonnes_bought:i tonnes_pledged:i bought_on:t "
            "purchase_cents:i",
            "offset_retirement_certificate site_id>site certificates_retired:i "
            "certificates_due:i retired_on:t registry_ref:t",
            "renewable_certificate_sale customer_id>customer certificates_sold:i "
            "certificates_held:i sold_on:t sale_cents:i",
            "emissions_offset_audit site_id>site emissions_tonnes:i offsets_tonnes:i "
            "verified_on:t offset_coverage_bp:i",
            "guarantee_origin_transfer customer_id>customer mwh_transferred:i mwh_generated:i "
            "transferred_on:t scheme_ref:t",
            "offset_project_diligence site_id>site quality_bp:i quality_floor_bp:i "
            "assessed_on:t project_ref:t",
            "biodiversity_offset_plan site_id>site hectares_restored:i hectares_required:i "
            "due_on:t restoration_cents:i",
            "carbon_credit_issuance site_id>site credits_issued:i credits_verified:i "
            "issued_on:t credit_cents:i",
            "offset_shortfall_notice customer_id>customer shortfall_tonnes:i grace_tonnes:i "
            "served_on:t offset_surcharge_bp:i",
            "net_zero_ledger_entry site_id>site net_tonnes:i net_cap_tonnes:i booked_on:t "
            "ledger_ref:t",
        ),
    ),
    (
        93,
        entity_tables(
            "module_recycling_batch site_id>site modules_recycled:i modules_received:i "
            "processed_on:t gate_cents:i",
            "glass_recovery_yield site_id>site yield_bp:i yield_floor_bp:i assayed_on:t "
            "tonnes_glass:i",
            "aluminium_frame_recovery site_id>site frames_recovered:i frames_stripped:i "
            "stripped_on:t kg_recovered:i",
            "hazardous_waste_manifest site_id>site drums_shipped:i drums_manifested:i "
            "shipped_on:t manifest_ref:t",
            "panel_reuse_grading site_id>site panels_graded:i panels_passed:i graded_on:t "
            "pass_rate_bp:i",
            "recycling_contractor_audit site_id>site diversion_bp:i diversion_target_bp:i "
            "inspected_on:t contractor_ref:t",
            "battery_recycling_shipment site_id>site cells_shipped:i cells_stored:i "
            "consigned_on:t route:t",
            "silicon_recovery_trial site_id>site purity_bp:i purity_floor_bp:i trialled_on:t "
            "lab_ref:t",
            "end_of_life_provision site_id>site provision_cents:i estimated_cents:i "
            "provided_on:t discount_bp:i",
            "decommissioning_waste_plan site_id>site tonnes_removed:i tonnes_planned:i due_on:t "
            "removal_cents:i",
        ),
    ),
    (
        94,
        entity_tables(
            "array_disconnection_record site_id>site strings_isolated:i strings_connected:i "
            "isolated_on:t isolation_permit_ref:t",
            "module_dismantling_batch site_id>site modules_dismantled:i modules_scheduled:i "
            "dismantled_on:t dismantling_cost_cents:i",
            "inverter_decommissioning_record site_id>site inverters_deenergised:i "
            "inverters_registered:i deenergised_on:t switchgear_ref:t",
            "mounting_post_extraction site_id>site posts_extracted:i posts_installed:i "
            "extracted_on:t steel_tonnes_recovered:i",
            "buried_cable_recovery site_id>site cable_metres_recovered:i cable_metres_buried:i "
            "recovered_on:t copper_scrap_value_cents:i",
            "land_restoration_survey site_id>site topsoil_cover_bp:i restoration_target_bp:i "
            "surveyed_on:t hectares_restored:i",
            "site_handover_inspection site_id>site defects_closed:i defects_raised:i due_on:t "
            "holdback_cents:i",
            "decommissioning_bond_release customer_id>customer bond_released_cents:i "
            "bond_held_cents:i released_on:t bank_guarantee_ref:t",
            "asbestos_sheet_clearance site_id>site sheets_removed:i sheets_identified:i "
            "cleared_on:t removal_contractor_ref:t",
            "grid_disconnection_certificate site_id>site feeders_disconnected:i "
            "feeders_supplied:i certified_on:t network_operator_ref:t",
        ),
    ),
    (
        95,
        entity_tables(
            "optimizer_retrofit_batch site_id>site optimizers_fitted:i modules_targeted:i "
            "fitted_on:t optimizer_cost_cents:i",
            "inverter_upgrade_record site_id>site upgraded_capacity_kw:i legacy_capacity_kw:i "
            "upgraded_on:t inverter_model_ref:t",
            "bifacial_panel_retrofit site_id>site bifacial_panels_fitted:i "
            "monofacial_panels_removed:i swapped_on:t rear_gain_bp:i",
            "tracker_controller_retrofit site_id>site controllers_replaced:i "
            "controllers_surveyed:i replaced_on:t tracking_accuracy_bp:i",
            "monitoring_gateway_retrofit site_id>site gateways_online:i gateways_installed:i "
            "validated_on:t firmware_ref:t",
            "battery_storage_retrofit site_id>site storage_kwh_added:i storage_kwh_designed:i "
            "energised_on:t storage_retrofit_cost_cents:i",
            "dc_combiner_rewiring site_id>site combiners_rewired:i combiners_surveyed:i "
            "rewired_on:t strings_reterminated:i",
            "roof_rail_reinforcement site_id>site rails_strengthened:i rails_assessed:i "
            "strengthened_on:t rail_steel_cost_cents:i",
            "retrofit_commissioning_test site_id>site commissioning_tests_passed:i "
            "commissioning_tests_required:i due_on:t test_engineer_ref:t",
            "retrofit_yield_uplift_review customer_id>customer yield_uplift_bp:i "
            "uplift_forecast_bp:i reviewed_on:t extra_revenue_cents:i",
        ),
    ),
    (
        96,
        entity_tables(
            "islanding_test_record site_id>site island_load_kw:i island_capacity_kw:i "
            "tested_on:t islanding_switch_ref:t",
            "microgrid_dispatch_schedule site_id>site genset_kw_scheduled:i "
            "genset_kw_available:i scheduled_on:t battery_soc_bp:i",
            "community_load_metering customer_id>customer households_metered:i "
            "households_connected:i metered_on:t community_tariff_cents:i",
            "grid_resynchronisation_test site_id>site resync_seconds:i resync_limit_seconds:i "
            "due_on:t protection_relay_ref:t",
            "diesel_displacement_account site_id>site diesel_litres_displaced:i "
            "diesel_litres_baseline:i accounted_on:t diesel_saving_cents:i",
        ),
    ),
]
