"""
Relay operations: Protection relay tests, setting audits and event reviews keep tripping
correct.
"""

from __future__ import annotations

from solarline import declarations

RELAY_INJECTION_TEST = declarations.chain(
    "engineering",
    name="relay_injection_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:elements_tested",
        "int:elements_failed",
        "day:tested_on",
        "text:tester_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "elements_tested"),
    summary_fields=("site_id", "elements_tested", "elements_failed", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

SETTING_AUDIT_RECORD = declarations.chain(
    "engineering",
    name="setting_audit_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:settings_checked",
        "int:settings_wrong",
        "day:audited_on",
        "text:audit_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "settings_checked"),
    summary_fields=("site_id", "settings_checked", "settings_wrong", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

EVENT_RECORD_REVIEW = declarations.chain(
    "engineering",
    name="event_record_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:events_reviewed",
        "int:events_total",
        "day:reviewed_on",
        "text:reviewer",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "events_reviewed"),
    summary_fields=("site_id", "events_reviewed", "events_total", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

BATTERY_TRIP_TEST = declarations.chain(
    "ops",
    name="battery_trip_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:voltage_mv",
        "int:minimum_mv",
        "day:tested_on",
        "text:meter_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "voltage_mv"),
    summary_fields=("site_id", "voltage_mv", "minimum_mv", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

RELAY_FIRMWARE_UPDATE = declarations.chain(
    "ops",
    name="relay_firmware_update",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:relays_updated",
        "int:relays_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "relays_updated"),
    summary_fields=("site_id", "relays_updated", "relays_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    RELAY_INJECTION_TEST,
    SETTING_AUDIT_RECORD,
    EVENT_RECORD_REVIEW,
    BATTERY_TRIP_TEST,
    RELAY_FIRMWARE_UPDATE,
)
