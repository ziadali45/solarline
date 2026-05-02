"""Round-nine reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

__all__ = ["CHECKS_ROUND9", "checks_from", "field_checks"]

CHECKS_ROUND9: tuple[Check, ...] = field_checks(
    "reviewed_thermal_hotspots_over|Reviewed thermal scans sat inside hotspot limit|"
    "thermal_scan|hotspot_limit|hotspots|reviewed,closed|>",
    "verified_cooling_airflow_low|Verified cooling checks met airflow minimum|"
    "cooling_check|minimum_airflow_bp|airflow_bp|verified,closed|<",
    "accepted_derating_over|Accepted derating reviews sat inside limit|"
    "heat_derating_review|derating_limit_bp|derating_bp|accepted,applied|>",
    "passed_junction_failures_over|Passed junction inspections failed fewer than checked|"
    "junction_box_inspection|boxes_checked|boxes_failed|passed,closed|>",
    "verified_remediation_incomplete|Verified thermal remediation completed every action|"
    "thermal_remediation|actions_required|actions_done|verified,closed|<",
    "passed_stow_too_slow|Passed stow tests beat the stow limit|tracker_stow_test|"
    "stow_limit_seconds|stow_seconds|passed,closed|>",
    "verified_drive_faults_over|Verified drive checks faulted fewer than checked|"
    "tracker_drive_check|drives_checked|drives_faulty|verified,closed|>",
    "accepted_backtracking_below|Accepted backtracking reviews met shading target|"
    "backtracking_review|shading_target_bp|shading_saved_bp|accepted,applied|<",
    "completed_battery_swap_short|Completed battery swaps covered every due battery|"
    "tracker_battery_swap|batteries_due|batteries_swapped|completed,closed|<",
    "passed_angle_error_over|Passed angle audits sat inside error limit|"
    "tracker_angle_audit|angle_limit_mdeg|angle_error_mdeg|passed,closed|>",
    "passed_insulation_low|Passed insulation tests met resistance minimum|"
    "insulation_test|minimum_mohm|resistance_mohm|passed,closed|<",
    "verified_trench_shallow|Verified trenches met depth minimum|trench_inspection|"
    "minimum_depth_mm|depth_mm|verified,backfilled|<",
    "verified_joints_untested|Verified joint records tested every joint|"
    "cable_joint_record|joints_made|joints_tested|verified,closed|<",
    "accepted_route_over|Accepted cable routes sat inside planned length|"
    "cable_route_survey|planned_length_m|length_m|accepted,filed|>",
    "completed_cable_replacement_short|"
    "Completed cable replacements covered required metres|cable_replacement|"
    "metres_required|metres_replaced|completed,closed|<",
    "passed_earth_resistance_over|Passed earth tests sat inside resistance limit|"
    "earth_resistance_test|limit_milliohm|resistance_milliohm|passed,closed|>",
    "verified_electrode_failures_over|"
    "Verified electrode inspections failed fewer than checked|electrode_inspection|"
    "electrodes_checked|electrodes_failed|verified,closed|>",
    "passed_bonding_missing_over|Passed bonding audits missed fewer than checked|"
    "bonding_audit|bonds_checked|bonds_missing|passed,closed|>",
    "verified_conductor_damage_over|Verified conductor checks damaged fewer than checked|"
    "lightning_down_conductor_check|conductors_checked|conductors_damaged|"
    "verified,closed|>",
    "completed_earth_extension_short|Completed earth extensions covered planned metres|"
    "earth_grid_extension|metres_planned|metres_added|completed,closed|<",
    "reviewed_strikes_over|Reviewed strike readings sat inside limit|"
    "strike_counter_reading|strike_limit|strikes|reviewed,closed|>",
    "verified_surge_failures_over|Verified surge checks failed fewer than checked|"
    "surge_device_check|devices_checked|devices_failed|verified,closed|>",
    "passed_terminal_damage_over|Passed terminal audits damaged fewer than checked|"
    "air_terminal_audit|terminals_checked|terminals_damaged|passed,closed|>",
    "completed_surge_replacement_short|Completed surge replacements covered due devices|"
    "surge_replacement|devices_due|devices_replaced|completed,closed|<",
    "accepted_lightning_risk_over|Accepted lightning reviews sat inside risk limit|"
    "lightning_risk_review|risk_limit_bp|risk_bp|accepted,filed|>",
    "verified_channel_blockage_over|Verified drainage checks blocked fewer than checked|"
    "drainage_check|channels_checked|channels_blocked|verified,closed|>",
    "passed_bund_too_small|Passed bund inspections met containment volume|"
    "bund_inspection|required_volume_l|bund_volume_l|passed,closed|<",
    "accepted_flood_plan_incomplete|Accepted flood plans completed every action|"
    "flood_plan_review|actions_required|actions_done|accepted,filed|<",
    "completed_culvert_clearance_short|Completed culvert clearances covered due culverts|"
    "culvert_clearance|culverts_due|culverts_cleared|completed,closed|<",
    "verified_sensor_faults_over|Verified sensor checks faulted fewer than checked|"
    "water_level_sensor_check|sensors_checked|sensors_faulty|verified,closed|>",
    "verified_anchor_looseness_over|"
    "Verified anchorage checks loosened fewer than checked|anchorage_check|"
    "anchors_checked|anchors_loose|verified,closed|>",
    "accepted_seismic_capacity_short|Accepted seismic reviews met design demand|"
    "racking_seismic_review|demand_bp|capacity_bp|accepted,filed|<",
    "passed_event_damage_over|Passed event inspections damaged fewer than inspected|"
    "post_event_inspection|rows_inspected|rows_damaged|passed,closed|>",
    "completed_retorque_short|Completed retorques covered due anchors|anchor_retorque|"
    "anchors_due|anchors_torqued|completed,closed|<",
    "reviewed_movement_over|Reviewed movement surveys sat inside limit|"
    "foundation_movement_survey|movement_limit_mm|movement_mm|reviewed,closed|>",
    "verified_anemometer_error_over|Verified anemometers sat inside error limit|"
    "anemometer_check|error_limit_bp|reading_error_bp|verified,closed|>",
    "accepted_uplift_short|Accepted uplift reviews met wind demand|uplift_review|"
    "uplift_demand_bp|resistance_bp|accepted,filed|<",
    "verified_storm_securing_short|Verified storm securing covered required items|"
    "storm_securing|items_required|items_secured|verified,closed|<",
    "reviewed_wind_damage_over|Reviewed wind surveys damaged fewer than checked|"
    "wind_damage_survey|panels_checked|panels_damaged|reviewed,closed|>",
    "completed_clamp_replacement_short|Completed clamp replacements covered due clamps|"
    "clamp_replacement|clamps_due|clamps_replaced|completed,closed|<",
    "reviewed_hail_cracks_over|Reviewed hail assessments cracked fewer than checked|"
    "hail_assessment|modules_checked|modules_cracked|reviewed,closed|>",
    "verified_glass_failures_over|Verified glass checks failed fewer than tested|"
    "glass_integrity_check|panels_tested|panels_failed|verified,closed|>",
    "accepted_hail_cover_short|Accepted hail reviews met cover target|"
    "hail_protection_review|cover_target_bp|cover_bp|accepted,filed|<",
    "completed_module_swap_short|Completed module swaps covered due modules|"
    "cracked_module_swap|modules_due|modules_swapped|completed,closed|<",
    "verified_hail_sensor_faults_over|Verified hail sensors faulted fewer than checked|"
    "hail_sensor_check|hail_sensors_checked|hail_sensors_faulty|verified,closed|>",
    "completed_wash_cycle_short|Completed wash cycles covered planned rows|wash_cycle|"
    "rows_planned|rows_washed|completed,closed|<",
    "verified_soiling_recovery_short|Verified soiling recovery met target|"
    "soiling_recovery_check|recovery_target_bp|recovery_bp|verified,closed|<",
    "accepted_cleaning_water_over|Accepted water accounts sat inside budget|"
    "cleaning_water_account|litres_budget|litres_used|accepted,filed|>",
    "completed_robot_service_short|Completed robot services covered due robots|"
    "robot_cleaner_service|robots_due|robots_serviced|completed,closed|<",
    "accepted_cleaning_saving_short|Accepted cleaning reviews met saving target|"
    "cleaning_contract_review|saving_target_bp|saving_bp|accepted,filed|<",
    "completed_mowing_round_short|Completed mowing rounds covered planned hectares|"
    "array_mowing_round|hectares_planned|hectares_mown|completed,closed|<",
    "confirmed_grazing_flock_short|Confirmed grazing rotations met the agreed flock|"
    "sheep_grazing_rotation|ewes_agreed|ewes_grazing|confirmed,closed|<",
    "recorded_herbicide_over_permit|Recorded herbicide applications sat inside permit|"
    "herbicide_application_record|litres_permitted|litres_applied|recorded,filed|>",
    "reviewed_vegetation_shading_over|Reviewed shading surveys sat inside allowance|"
    "vegetation_shading_survey|shading_allowance_bp|shading_loss_bp|reviewed,filed|>",
    "verified_firebreak_clearance_short|Verified firebreaks covered required metres|"
    "firebreak_clearance|firebreak_required_m|firebreak_metres|verified,closed|<",
    "eradicated_invasive_treatment_short|"
    "Eradicated invasive treatments covered plants found|invasive_species_treatment|"
    "plants_found|plants_treated|eradicated,closed|<",
    "completed_hedgerow_trimming_short|Completed hedgerow trimming covered due metres|"
    "hedgerow_trimming|hedge_metres_due|hedge_metres_trimmed|completed,closed|<",
    "passed_canopy_over_limit|Passed canopy assessments sat inside height limit|"
    "tree_canopy_assessment|canopy_limit_cm|canopy_height_cm|passed,filed|>",
    "accepted_ground_cover_short|Accepted ground cover met establishment target|"
    "ground_cover_sowing|cover_target_bp|cover_established_bp|accepted,filed|<",
    "certified_erosion_works_short|Certified erosion works repaired identified gullies|"
    "erosion_control_works|gullies_identified|gullies_repaired|certified,closed|<",
    "completed_drone_flight_over_limit|Completed drone flights sat inside minute limit|"
    "drone_survey_flight|flight_limit_minutes|flight_minutes|completed,closed|>",
    "delivered_orthomosaic_tiles_short|Delivered orthomosaics covered expected tiles|"
    "orthomosaic_delivery|tiles_expected|tiles_delivered|delivered,closed|<",
    "verified_annotation_batch_short|"
    "Verified annotation batches covered detected defects|defect_annotation_batch|"
    "defects_detected|defects_annotated|verified,closed|<",
    "passed_georef_error_over|Passed georeferencing runs sat inside tolerance|"
    "image_georeferencing_run|georef_tolerance_cm|georef_error_cm|passed,filed|>",
    "recorded_lens_drift_over|Recorded camera calibrations sat inside drift limit|"
    "camera_calibration_record|lens_drift_limit|lens_drift_units|recorded,filed|>",
    "approved_flight_permissions_short|"
    "Approved flight permissions covered requested flights|flight_permission_grant|"
    "permissions_requested|permissions_granted|approved,filed|<",
    "confirmed_imagery_archive_short|"
    "Confirmed imagery archives covered captured gigabytes|imagery_archive_transfer|"
    "gigabytes_captured|gigabytes_archived|confirmed,closed|<",
    "accepted_classification_accuracy_short|Accepted classifications met accuracy target|"
    "panel_defect_classification|accuracy_target_bp|classification_accuracy_bp|"
    "accepted,filed|<",
    "dispatched_battery_rotation_over|"
    "Dispatched battery rotations sat inside availability|drone_battery_rotation|"
    "batteries_available|batteries_rotated|dispatched,closed|>",
    "reviewed_shading_capture_short|Reviewed shading captures covered planned images|"
    "aerial_shading_capture|shade_images_planned|shade_images_captured|reviewed,closed|<",
    "completed_alarm_triage_short|Completed alarm triage covered raised alarms|"
    "scada_alarm_triage|alarms_raised|alarms_triaged|completed,closed|<",
    "verified_historian_backfill_short|"
    "Verified backfills covered missing historian records|historian_data_backfill|"
    "records_missing|records_backfilled|verified,closed|<",
    "passed_rtu_polling_short|Passed polling audits covered registered RTUs|"
    "rtu_polling_audit|rtus_registered|rtus_polled|passed,closed|<",
    "validated_clock_drift_over|Validated time syncs sat inside drift limit|"
    "scada_time_sync_check|drift_limit_ms|clock_drift_ms|validated,closed|>",
    "reviewed_tag_mapping_errors_over|Reviewed tag mappings sat inside error limit|"
    "tag_mapping_review|mapping_error_limit|mapping_errors|reviewed,filed|>",
    "measured_network_latency_over|Measured latency probes sat inside limit|"
    "network_latency_probe|latency_limit_ms|latency_ms|measured,filed|>",
    "published_data_completeness_short|Published completeness reports met target score|"
    "data_completeness_report|completeness_target_bp|completeness_score_bp|"
    "published,archived|<",
    "dispatched_control_commands_unacked|"
    "Dispatched control commands were all acknowledged|inverter_control_command|"
    "commands_issued|commands_acknowledged|dispatched,closed|<",
    "approved_access_review_short|Approved access reviews covered due accounts|"
    "scada_access_review|accounts_due_review|accounts_reviewed|approved,closed|<",
    "authorised_threshold_changes_over|Authorised threshold tuning sat inside approvals|"
    "alarm_threshold_tuning|changes_approved|threshold_changes|authorised,applied|>",
    "settled_generation_settlement_short|"
    "Settled generation covered metered megawatt hours|metered_generation_settlement|"
    "megawatt_hours_metered|megawatt_hours_settled|settled,paid|<",
    "reviewed_imbalance_over_allowance|Reviewed imbalance charges sat inside allowance|"
    "imbalance_charge_review|imbalance_allowance_kwh|imbalance_kwh|reviewed,filed|>",
    "issued_ppa_invoices_short|Issued PPA invoice runs covered due invoices|"
    "ppa_invoice_run|invoices_due|invoices_issued|issued,paid|<",
    "approved_curtailment_claim_over|"
    "Approved curtailment claims sat inside compensable hours|"
    "curtailment_compensation_claim|compensable_mwh|curtailed_mwh|approved,paid|>",
    "certified_availability_below_threshold|"
    "Certified availability calculations met payment threshold|"
    "availability_payment_calculation|availability_threshold_bp|availability_score_bp|"
    "certified,paid|<",
    "accepted_deemed_generation_over_cap|Accepted deemed generation sat inside cap|"
    "deemed_generation_estimate|deemed_cap_mwh|deemed_mwh|accepted,filed|>",
    "applied_tariff_uplift_over_cap|Applied tariff uplifts sat inside cap|"
    "tariff_rate_application|uplift_cap_bp|tariff_uplift_bp|applied,filed|>",
    "reconciled_settlement_reconciliation_short|"
    "Reconciled settlements covered posted entries|settlement_reconciliation|"
    "entries_posted|entries_reconciled|reconciled,closed|<",
    "released_credit_notes_over_approved|Released credit notes sat inside approvals|"
    "credit_note_issuance|credit_notes_approved|credit_notes_issued|released,paid|>",
    "confirmed_payment_run_short|Confirmed payment runs covered scheduled payments|"
    "payment_run_authorisation|payments_scheduled|payments_authorised|confirmed,paid|<",
    "recorded_export_over_capacity|Recorded export readings sat inside capacity|"
    "export_meter_reading|export_capacity_kwh|export_kwh|recorded,filed|>",
    "acknowledged_curtailment_instructions_missed|"
    "Acknowledged curtailment logs followed every instruction|"
    "curtailment_instruction_log|instructions_received|instructions_followed|"
    "acknowledged,closed|<",
    "certified_grid_compliance_short|Certified grid compliance met minimum score|"
    "grid_compliance_certificate|compliance_minimum_bp|compliance_score_bp|"
    "certified,filed|<",
    "dispatched_reactive_power_over|Dispatched reactive power sat inside limit|"
    "reactive_power_dispatch|reactive_limit_kvar|reactive_kvar|dispatched,closed|>",
    "reviewed_frequency_response_late|Reviewed frequency responses beat the deadline|"
    "frequency_response_event|response_deadline_seconds|response_seconds|reviewed,closed|"
    ">",
    "investigated_peak_export_over_limit|Investigated peak exports sat inside limit|"
    "export_limit_breach_review|export_limit_kw|peak_export_kw|investigated,closed|>",
    "approved_connection_clauses_short|"
    "Approved connection renewals agreed required clauses|connection_agreement_renewal|"
    "clauses_required|clauses_agreed|approved,filed|<",
    "sent_outage_notices_short|Sent outage notifications covered required notices|"
    "outage_notification_dispatch|notices_required|notices_sent|sent,closed|<",
    "passed_ramp_rate_over|Passed ramp assessments sat inside rate limit|"
    "ramp_rate_assessment|ramp_limit_kw_per_minute|ramp_kw_per_minute|passed,filed|>",
    "verified_harmonic_distortion_over|"
    "Verified power quality sat inside distortion limit|power_quality_survey|"
    "distortion_limit_bp|harmonic_distortion_bp|verified,closed|>",
    "verified_declared_over_nameplate|"
    "Verified nameplate audits declared no more than rated|nameplate_capacity_audit|"
    "nameplate_kw|declared_kw|verified,closed|>",
    "passed_export_over_connection|Passed export tests stayed inside connection limit|"
    "export_capacity_test|connection_kw|export_kw|passed,closed|>",
    "accepted_availability_below_contract|"
    "Accepted capacity claims met contracted availability|availability_capacity_claim|"
    "contracted_bp|available_bp|accepted,filed|<",
    "acknowledged_curtailment_short|Acknowledged curtailments met operator instruction|"
    "curtailment_capacity_notice|instructed_kw|curtailed_kw|acknowledged,closed|<",
    "completed_capacity_upgrade_short|"
    "Completed capacity upgrades delivered planned kilowatts|capacity_upgrade_plan|"
    "planned_kw|added_kw|completed,closed|<",
    "accepted_dc_loading_over|Accepted loading balances sat inside DC limit|"
    "inverter_loading_balance|dc_limit_kw|dc_kw|accepted,applied|>",
    "accepted_capacity_factor_below|Accepted capacity factor reviews met forecast|"
    "capacity_factor_review|forecast_bp|factor_bp|accepted,filed|<",
    "confirmed_reservation_over_offer|Confirmed reservations sat inside offered capacity|"
    "grid_capacity_reservation|offered_kw|reserved_kw|confirmed,closed|>",
    "delivered_peak_dispatch_short|Delivered peak dispatches met commitment|"
    "peak_capacity_dispatch|committed_kw|dispatched_kw|delivered,closed|<",
    "reviewed_shortfall_over_tolerance|Reviewed shortfall notices sat inside tolerance|"
    "capacity_shortfall_notice|tolerance_kw|shortfall_kw|reviewed,closed|>",
    "verified_spare_modules_short|Verified spare module reserves met requirement|"
    "spare_module_reserve|modules_required|modules_held|verified,closed|<",
    "verified_inverter_spares_short|Verified inverter spare stock met minimum|"
    "inverter_spare_stock|units_minimum|units_held|verified,closed|<",
    "held_battery_charge_below_floor|Held battery reserves stayed above reserve floor|"
    "battery_reserve_hold|reserve_floor_bp|charge_bp|held,released|<",
    "accepted_contingency_fund_short|Accepted contingency funds met target|"
    "contingency_reserve_fund|target_cents|fund_cents|accepted,filed|<",
    "submitted_reserve_bid_over|Submitted reserve bids sat inside qualified capacity|"
    "reserve_capacity_bid|qualified_kw|bid_kw|submitted,closed|>",
    "verified_fuel_reserve_short|Verified fuel reserves met minimum|genset_fuel_reserve|"
    "litres_minimum|litres_held|verified,closed|<",
    "verified_water_reserve_short|Verified water reserves met reserve level|"
    "cleaning_water_reserve|reserve_litres|tank_litres|verified,closed|<",
    "confirmed_crew_reserve_short|Confirmed crew rosters met on-call requirement|"
    "crew_reserve_roster|technicians_required|technicians_on_call|confirmed,closed|<",
    "completed_reserve_replacement_short|Completed reserve schedules covered due units|"
    "reserve_replacement_schedule|units_due|units_scheduled|completed,closed|<",
    "accepted_insurance_reserve_short|Accepted insurance reserves covered exposure|"
    "insurance_reserve_estimate|exposure_cents|reserve_cents|accepted,filed|<",
    "delivered_frequency_response_short|"
    "Delivered frequency response met contracted volume|frequency_response_delivery|"
    "contracted_kw|response_kw|delivered,closed|<",
    "supplied_reactive_support_short|Supplied reactive support met requirement|"
    "reactive_power_support|kvar_required|kvar_supplied|supplied,closed|<",
    "verified_voltage_deviation_over|"
    "Verified voltage services sat inside deviation limit|voltage_control_service|"
    "deviation_limit_bp|deviation_bp|verified,closed|>",
    "passed_black_start_too_slow|Passed black start drills beat drill limit|"
    "black_start_drill|start_limit_seconds|start_seconds|passed,closed|>",
    "applied_inertia_emulation_short|Applied inertia settings met grid requirement|"
    "inertia_emulation_setting|required_bp|emulated_bp|applied,closed|<",
    "submitted_ancillary_offer_over|Submitted ancillary offers sat inside service cap|"
    "ancillary_service_offer|cap_mw|offered_mw|submitted,closed|>",
    "deployed_fast_reserve_short|Deployed fast reserve met instruction|"
    "fast_frequency_reserve|instructed_kw|deployed_kw|deployed,closed|<",
    "verified_power_factor_low|Verified power factor corrections met minimum|"
    "power_factor_correction|minimum_factor_bp|power_factor_bp|verified,closed|<",
    "accepted_ancillary_settlement_short|"
    "Accepted ancillary settlements matched invoiced amount|ancillary_revenue_settlement|"
    "invoiced_cents|settled_cents|accepted,filed|<",
    "completed_grid_support_short|Completed grid support dispatches met requested volume|"
    "grid_support_dispatch|requested_kw|support_kw|completed,closed|<",
    "confirmed_offset_purchase_short|Confirmed offset purchases met pledged tonnes|"
    "carbon_offset_purchase|tonnes_pledged|tonnes_bought|confirmed,closed|<",
    "retired_offset_certificates_short|Retired offset certificates covered those due|"
    "offset_retirement_certificate|certificates_due|certificates_retired|retired,closed|"
    "<",
    "confirmed_certificate_sale_over|Confirmed certificate sales sat inside holdings|"
    "renewable_certificate_sale|certificates_held|certificates_sold|confirmed,closed|>",
    "verified_emissions_over_offsets|Verified emissions stayed inside offsets held|"
    "emissions_offset_audit|offsets_tonnes|emissions_tonnes|verified,closed|>",
    "confirmed_origin_transfer_over|Confirmed origin transfers sat inside generation|"
    "guarantee_origin_transfer|mwh_generated|mwh_transferred|confirmed,closed|>",
    "accepted_offset_quality_low|Accepted offset projects met quality floor|"
    "offset_project_diligence|quality_floor_bp|quality_bp|accepted,filed|<",
    "completed_biodiversity_offset_short|"
    "Completed biodiversity plans restored required hectares|biodiversity_offset_plan|"
    "hectares_required|hectares_restored|completed,closed|<",
    "issued_credits_over_verified|Issued carbon credits sat inside verified volume|"
    "carbon_credit_issuance|credits_verified|credits_issued|issued,closed|>",
    "reviewed_offset_shortfall_over|"
    "Reviewed offset shortfalls sat inside grace allowance|offset_shortfall_notice|"
    "grace_tonnes|shortfall_tonnes|reviewed,closed|>",
    "accepted_net_tonnes_over|Accepted net zero entries sat inside ledger cap|"
    "net_zero_ledger_entry|net_cap_tonnes|net_tonnes|accepted,filed|>",
    "processed_recycled_over_received|Processed recycling batches stayed inside receipts|"
    "module_recycling_batch|modules_received|modules_recycled|processed,closed|>",
    "verified_glass_yield_low|Verified glass yields met recovery floor|"
    "glass_recovery_yield|yield_floor_bp|yield_bp|verified,closed|<",
    "completed_frames_over_stripped|"
    "Completed frame recovery stayed inside stripped frames|aluminium_frame_recovery|"
    "frames_stripped|frames_recovered|completed,closed|>",
    "verified_drums_over_manifest|Verified waste manifests matched drums shipped|"
    "hazardous_waste_manifest|drums_manifested|drums_shipped|verified,closed|>",
    "graded_passed_panels_over|Graded reuse panels passed fewer than graded|"
    "panel_reuse_grading|panels_graded|panels_passed|graded,closed|>",
    "accepted_diversion_below_target|Accepted contractor audits met diversion target|"
    "recycling_contractor_audit|diversion_target_bp|diversion_bp|accepted,filed|<",
    "consigned_cells_over_stored|Consigned battery shipments stayed inside stored cells|"
    "battery_recycling_shipment|cells_stored|cells_shipped|consigned,closed|>",
    "reviewed_silicon_purity_low|Reviewed silicon trials met purity floor|"
    "silicon_recovery_trial|purity_floor_bp|purity_bp|reviewed,closed|<",
    "accepted_eol_provision_short|Accepted end-of-life provisions covered estimated cost|"
    "end_of_life_provision|estimated_cents|provision_cents|accepted,filed|<",
    "completed_waste_removal_short|Completed waste plans removed planned tonnes|"
    "decommissioning_waste_plan|tonnes_planned|tonnes_removed|completed,closed|<",
    "confirmed_strings_left_connected|"
    "Confirmed disconnections isolated every connected string|array_disconnection_record|"
    "strings_connected|strings_isolated|confirmed,closed|<",
    "completed_dismantling_batch_short|"
    "Completed dismantling batches removed every scheduled module|"
    "module_dismantling_batch|modules_scheduled|modules_dismantled|completed,closed|<",
    "verified_inverters_still_energised|"
    "Verified decommissioning de-energised every registered inverter|"
    "inverter_decommissioning_record|inverters_registered|inverters_deenergised|"
    "verified,closed|<",
    "extracted_posts_left_in_ground|"
    "Extracted mounting posts covered every installed post|mounting_post_extraction|"
    "posts_installed|posts_extracted|extracted,closed|<",
    "recovered_buried_cable_left|Recovered buried cable covered every buried metre|"
    "buried_cable_recovery|cable_metres_buried|cable_metres_recovered|recovered,closed|<",
    "accepted_topsoil_cover_short|Accepted restoration surveys met topsoil cover target|"
    "land_restoration_survey|restoration_target_bp|topsoil_cover_bp|accepted,filed|<",
    "closed_handover_defects_open|"
    "Closed handover inspections cleared every raised defect|site_handover_inspection|"
    "defects_raised|defects_closed|closed,archived|<",
    "released_bond_over_held|Released decommissioning bonds sat inside amounts held|"
    "decommissioning_bond_release|bond_held_cents|bond_released_cents|released,closed|>",
    "certified_asbestos_sheets_remaining|"
    "Certified asbestos clearances removed every identified sheet|"
    "asbestos_sheet_clearance|sheets_identified|sheets_removed|certified,closed|<",
    "approved_feeders_still_supplied|"
    "Approved disconnection certificates covered every supplied feeder|"
    "grid_disconnection_certificate|feeders_supplied|feeders_disconnected|approved,filed|"
    "<",
    "installed_optimizers_fitted_short|"
    "Installed optimizer batches covered every targeted module|optimizer_retrofit_batch|"
    "modules_targeted|optimizers_fitted|installed,closed|<",
    "verified_upgrade_capacity_short|"
    "Verified inverter upgrades at least matched legacy capacity|inverter_upgrade_record|"
    "legacy_capacity_kw|upgraded_capacity_kw|verified,closed|<",
    "completed_bifacial_panels_short|"
    "Completed bifacial retrofits replaced every removed panel|bifacial_panel_retrofit|"
    "monofacial_panels_removed|bifacial_panels_fitted|completed,closed|<",
    "commissioned_tracker_controllers_short|"
    "Commissioned controller retrofits covered every surveyed controller|"
    "tracker_controller_retrofit|controllers_surveyed|controllers_replaced|"
    "commissioned,closed|<",
    "validated_gateways_offline|Validated gateway retrofits brought every gateway online|"
    "monitoring_gateway_retrofit|gateways_installed|gateways_online|validated,closed|<",
    "energised_storage_retrofit_short|"
    "Energised storage retrofits met designed kilowatt hours|battery_storage_retrofit|"
    "storage_kwh_designed|storage_kwh_added|energised,closed|<",
    "rewired_combiners_unrewired|"
    "Rewired combiner records covered every surveyed combiner|dc_combiner_rewiring|"
    "combiners_surveyed|combiners_rewired|rewired,closed|<",
    "reinforced_rails_unstrengthened|Reinforced roof rails covered every assessed rail|"
    "roof_rail_reinforcement|rails_assessed|rails_strengthened|reinforced,closed|<",
    "passed_commissioning_tests_short|"
    "Passed retrofit commissioning covered every required test|"
    "retrofit_commissioning_test|commissioning_tests_required|commissioning_tests_passed|"
    "passed,closed|<",
    "accepted_yield_uplift_short|Accepted yield uplift reviews met forecast uplift|"
    "retrofit_yield_uplift_review|uplift_forecast_bp|yield_uplift_bp|accepted,filed|<",
    "passed_island_load_over|Passed islanding tests stayed inside island capacity|"
    "islanding_test_record|island_capacity_kw|island_load_kw|passed,closed|>",
    "dispatched_genset_over_available|"
    "Dispatched microgrid schedules stayed inside genset availability|"
    "microgrid_dispatch_schedule|genset_kw_available|genset_kw_scheduled|"
    "dispatched,closed|>",
    "reconciled_households_unmetered|"
    "Reconciled community metering covered every connected household|"
    "community_load_metering|households_connected|households_metered|reconciled,closed|<",
    "synchronised_resync_too_slow|"
    "Synchronised resynchronisation tests beat the time limit|"
    "grid_resynchronisation_test|resync_limit_seconds|resync_seconds|synchronised,closed|"
    ">",
    "certified_diesel_over_baseline|"
    "Certified diesel displacement stayed inside baseline litres|"
    "diesel_displacement_account|diesel_litres_baseline|diesel_litres_displaced|"
    "certified,filed|>",
)
