"""
Relay operations: Protection relay tests, setting audits and event reviews keep tripping
correct.
"""

from __future__ import annotations

from solarline import declarations

RELAY_INJECTION_TEST = declarations.site_chain(
    "engineering",
    "relay_injection_test",
    ("int:elements_tested", "int:elements_failed", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

SETTING_AUDIT_RECORD = declarations.site_chain(
    "engineering",
    "setting_audit_record",
    ("int:settings_checked", "int:settings_wrong", "day:audited_on", "text:audit_ref"),
    ("booked", "reviewed", "closed"),
)

EVENT_RECORD_REVIEW = declarations.site_chain(
    "engineering",
    "event_record_review",
    ("int:events_reviewed", "int:events_total", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

BATTERY_TRIP_TEST = declarations.site_chain(
    "ops",
    "battery_trip_test",
    ("int:voltage_mv", "int:minimum_mv", "day:tested_on", "text:meter_ref"),
    ("scheduled", "passed", "closed"),
)

RELAY_FIRMWARE_UPDATE = declarations.site_chain(
    "ops",
    "relay_firmware_update",
    ("int:relays_updated", "int:relays_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    RELAY_INJECTION_TEST,
    SETTING_AUDIT_RECORD,
    EVENT_RECORD_REVIEW,
    BATTERY_TRIP_TEST,
    RELAY_FIRMWARE_UPDATE,
)
