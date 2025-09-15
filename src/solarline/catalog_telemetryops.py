"""
Telemetry operations: Loggers, alarm thresholds, data gaps and SCADA points keep
monitoring honest about what it saw.
"""

from __future__ import annotations

from solarline import declarations

DATA_LOGGER = declarations.chain(
    "engineering",
    name="data_logger",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("serial"),
        declarations.integer("channel_count", minimum=0),
        declarations.integer("channels_used", minimum=0),
        declarations.day("installed_on"),
    ),
    states=("installed", "active", "faulted", "retired"),
    readonly_fields=("site_id", "serial"),
    summary_fields=("site_id", "serial", "channel_count", "channels_used"),
    unique_fields=("serial",),
)

ALARM_THRESHOLD = declarations.chain(
    "engineering",
    name="alarm_threshold",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("metric"),
        declarations.integer("warn_value", minimum=0),
        declarations.integer("alarm_value", minimum=0),
        declarations.integer("hysteresis", minimum=0),
    ),
    states=("draft", "active", "superseded"),
    readonly_fields=("site_id", "metric"),
    summary_fields=("site_id", "metric", "warn_value", "alarm_value"),
    unique_fields=("site_id", "metric"),
)

TELEMETRY_GAP = declarations.chain(
    "engineering",
    name="telemetry_gap",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("gap_start"),
        declarations.integer("gap_minutes", minimum=0),
        declarations.integer("backfilled_minutes", minimum=0),
        declarations.text("cause"),
    ),
    states=("detected", "backfilled", "accepted"),
    readonly_fields=("site_id", "gap_start"),
    summary_fields=("site_id", "gap_start", "gap_minutes", "backfilled_minutes"),
    unique_fields=("site_id", "gap_start"),
)

SCADA_POINT = declarations.chain(
    "engineering",
    name="scada_point",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("point_ref"),
        declarations.enum("kind", ("analog", "digital", "counter")),
        declarations.integer("scan_seconds", minimum=0),
        declarations.integer("deadband_bp", minimum=0),
    ),
    states=("configured", "active", "disabled"),
    readonly_fields=("site_id", "point_ref"),
    summary_fields=("site_id", "point_ref", "kind", "scan_seconds"),
    unique_fields=("point_ref",),
)

ENTITIES = (DATA_LOGGER, ALARM_THRESHOLD, TELEMETRY_GAP, SCADA_POINT)
