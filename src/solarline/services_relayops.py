"""
Relay operations workflows: Protection relay tests, setting audits and event reviews
keep tripping correct.
"""

from __future__ import annotations

from solarline import workflow

pass_relay_injection_test = workflow.field_gate(
    "engineering.manage relay_injection_test scheduled passed elements_failed > "
    "elements_tested relay_elements_failed_over|failed relay elements above "
    "elements tested"
)

review_setting_audit_record = workflow.field_gate(
    "engineering.manage setting_audit_record booked reviewed settings_wrong > "
    "settings_checked wrong_settings_over|wrong settings above settings checked"
)

accept_event_record_review = workflow.field_gate(
    "engineering.manage event_record_review draft accepted events_reviewed < "
    "events_total event_review_short|events reviewed below events total"
)

pass_battery_trip_test = workflow.field_gate(
    "ops.manage battery_trip_test scheduled passed voltage_mv < minimum_mv "
    "trip_voltage_low|trip battery voltage below minimum"
)

complete_relay_firmware_update = workflow.field_gate(
    "ops.manage relay_firmware_update open completed relays_updated < relays_due "
    "relay_update_short|relays updated below relays due"
)
