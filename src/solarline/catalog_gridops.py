"""
Grid operations: Outage notices, switching orders, protection settings and metering
points keep the network operator relationship exact.
"""

from __future__ import annotations

from solarline import declarations

OUTAGE_NOTICE = declarations.chain(
    "ops",
    name="outage_notice",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:starts_on",
        "int:duration_hours",
        "int:notice_days",
        "int:minimum_notice_days",
    ),
    states=("received", "acknowledged", "completed"),
    readonly_fields=("site_id", "starts_on"),
    summary_fields=("site_id", "starts_on", "duration_hours", "notice_days"),
    unique_fields=("site_id", "starts_on"),
)

SWITCHING_ORDER = declarations.chain(
    "engineering",
    name="switching_order",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:circuit_ref", "day:scheduled_on", "int:steps", "int:checked_steps"
    ),
    states=("draft", "approved", "executed"),
    readonly_fields=("site_id", "circuit_ref"),
    summary_fields=("site_id", "circuit_ref", "scheduled_on", "steps"),
    unique_fields=("circuit_ref", "scheduled_on"),
)

PROTECTION_SETTING = declarations.chain(
    "engineering",
    name="protection_setting",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:relay_ref", "int:pickup_a", "int:rating_a", "day:set_on"
    ),
    states=("proposed", "applied", "superseded"),
    readonly_fields=("site_id", "relay_ref"),
    summary_fields=("site_id", "relay_ref", "pickup_a", "rating_a"),
    unique_fields=("relay_ref", "set_on"),
)

METERING_POINT = declarations.chain(
    "finance",
    name="metering_point",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:mpan_ref", "int:capacity_kw", "int:export_kw", "day:registered_on"
    ),
    states=("pending", "registered", "retired"),
    readonly_fields=("site_id", "mpan_ref"),
    summary_fields=("site_id", "mpan_ref", "capacity_kw", "export_kw"),
    unique_fields=("mpan_ref",),
)

ENTITIES = (OUTAGE_NOTICE, SWITCHING_ORDER, PROTECTION_SETTING, METERING_POINT)
