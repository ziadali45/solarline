"""Round-eight uniqueness invariants, re-read in the write lock."""

from __future__ import annotations

from solarline import engine

_UNIQUE: tuple[tuple[str, tuple[str, ...], tuple[str, ...] | None, str, str], ...] = (
    (
        "frequency_response_test",
        ("site_id", "tested_on"),
        ("planned", "performed", "accepted"),
        "duplicate_frequency_response_test",
        "frequency response test already recorded as {id}",
    ),
    (
        "voltage_dip_test",
        ("site_id", "tested_on"),
        ("planned", "performed", "accepted"),
        "duplicate_voltage_dip_test",
        "voltage dip test already recorded as {id}",
    ),
    (
        "power_quality_measurement",
        ("site_id", "measured_on"),
        ("taken", "analysed"),
        "duplicate_power_quality_measurement",
        "power quality measurement already recorded as {id}",
    ),
    (
        "harmonic_assessment",
        ("site_id", "assessed_on"),
        ("draft", "issued"),
        "duplicate_harmonic_assessment",
        "harmonic assessment already recorded as {id}",
    ),
    (
        "roof_condition_survey",
        ("site_id", "surveyed_on"),
        ("commissioned", "surveyed"),
        "duplicate_roof_condition_survey",
        "roof condition survey already recorded as {id}",
    ),
    (
        "roof_load_assessment",
        ("site_id", "engineer"),
        ("draft", "checked", "approved"),
        "duplicate_roof_load_assessment",
        "roof load assessment already recorded as {id}",
    ),
    (
        "penetration_detail",
        ("site_id", "detail_ref"),
        ("designed", "installed", "sealed"),
        "duplicate_penetration_detail",
        "penetration detail already recorded as {id}",
    ),
    (
        "membrane_inspection",
        ("site_id", "inspected_on"),
        ("scheduled", "inspected"),
        "duplicate_membrane_inspection",
        "membrane inspection already recorded as {id}",
    ),
    (
        "fire_risk_assessment",
        ("site_id", "assessed_on"),
        ("draft", "issued"),
        "duplicate_fire_risk_assessment",
        "fire risk assessment already recorded as {id}",
    ),
    (
        "dc_isolator_inspection",
        ("site_id", "isolator_ref"),
        ("scheduled", "inspected", "failed"),
        "duplicate_dc_isolator_inspection",
        "dc isolator inspection already recorded as {id}",
    ),
    (
        "thermal_runaway_plan",
        ("site_id", "battery_kwh"),
        ("draft", "approved"),
        "duplicate_thermal_runaway_plan",
        "thermal runaway plan already recorded as {id}",
    ),
    (
        "fire_break_inspection",
        ("site_id", "inspected_on"),
        ("scheduled", "inspected"),
        "duplicate_fire_break_inspection",
        "fire break inspection already recorded as {id}",
    ),
    (
        "power_purchase_agreement",
        ("site_id", "offtaker"),
        ("negotiating", "signed", "active"),
        "duplicate_power_purchase_agreement",
        "power purchase agreement already recorded as {id}",
    ),
    (
        "imbalance_settlement",
        ("site_id", "period_start"),
        ("open", "calculated", "settled"),
        "duplicate_imbalance_settlement",
        "imbalance settlement already recorded as {id}",
    ),
    (
        "guarantee_of_origin",
        ("registry_ref",),
        ("applied", "issued", "cancelled"),
        "duplicate_guarantee_of_origin",
        "guarantee of origin already recorded as {id}",
    ),
    (
        "capacity_bid",
        ("site_id", "auction_ref"),
        ("draft", "submitted", "accepted"),
        "duplicate_capacity_bid",
        "capacity bid already recorded as {id}",
    ),
    (
        "carbon_inventory",
        ("site_id", "year"),
        ("draft", "verified"),
        "duplicate_carbon_inventory",
        "carbon inventory already recorded as {id}",
    ),
    (
        "embodied_carbon_record",
        ("batch_ref",),
        ("declared", "checked"),
        "duplicate_embodied_carbon_record",
        "embodied carbon record already recorded as {id}",
    ),
    (
        "offset_retirement",
        ("registry_ref",),
        ("purchased", "retired"),
        "duplicate_offset_retirement",
        "offset retirement already recorded as {id}",
    ),
    (
        "avoided_emissions_statement",
        ("site_id", "period_start"),
        ("draft", "issued"),
        "duplicate_avoided_emissions_statement",
        "avoided emissions statement already recorded as {id}",
    ),
    (
        "complaint_case",
        ("customer_id", "opened_on", "category"),
        ("open", "investigating", "resolved"),
        "duplicate_complaint_case",
        "complaint case already recorded as {id}",
    ),
    (
        "satisfaction_survey",
        ("customer_id", "sent_on"),
        ("sent", "answered"),
        "duplicate_satisfaction_survey",
        "satisfaction survey already recorded as {id}",
    ),
    (
        "escalation_record",
        ("customer_id", "escalated_on"),
        ("open", "in_progress"),
        "duplicate_escalation_record",
        "escalation record already recorded as {id}",
    ),
    (
        "service_credit_note",
        ("customer_id", "issued_on", "reason"),
        ("draft", "issued", "applied"),
        "duplicate_service_credit_note",
        "service credit note already recorded as {id}",
    ),
    (
        "vehicle_inspection",
        ("registration", "inspected_on"),
        ("scheduled", "inspected", "passed"),
        "duplicate_vehicle_inspection",
        "vehicle inspection already recorded as {id}",
    ),
    (
        "fuel_log",
        ("registration", "filled_on", "odometer_km"),
        ("recorded", "checked"),
        "duplicate_fuel_log",
        "fuel log already recorded as {id}",
    ),
    (
        "driver_licence_check",
        ("staff_id", "licence_ref"),
        ("due", "checked"),
        "duplicate_driver_licence_check",
        "driver licence check already recorded as {id}",
    ),
    (
        "vehicle_service_record",
        ("registration", "serviced_on"),
        ("booked", "serviced"),
        "duplicate_vehicle_service_record",
        "vehicle service record already recorded as {id}",
    ),
)


def register(catalog: engine.Catalog) -> None:
    """Register round-eight uniqueness invariants."""
    for entity_name, fields, clash_states, code, message in _UNIQUE:
        catalog.unique_on_create(entity_name, fields, clash_states, code, message)
