"""
Telemetry operations: Loggers, alarm thresholds, data gaps and SCADA points keep
monitoring honest about what it saw.
"""

from __future__ import annotations

from solarline import declarations

DATA_LOGGER = declarations.chain(
    "engineering",
    name="data_logger",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:serial",
        "int:channel_count",
        "int:channels_used",
        "day:installed_on",
    ),
    states=("installed", "active", "faulted", "retired"),
    readonly_fields=("site_id", "serial"),
    summary_fields=("site_id", "serial", "channel_count", "channels_used"),
    unique_fields=("serial",),
)

ALARM_THRESHOLD = declarations.chain(
    "engineering",
    name="alarm_threshold",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:metric", "int:warn_value", "int:alarm_value", "int:hysteresis"
    ),
    states=("draft", "active", "superseded"),
    readonly_fields=("site_id", "metric"),
    summary_fields=("site_id", "metric", "warn_value", "alarm_value"),
    unique_fields=("site_id", "metric"),
)

TELEMETRY_GAP = declarations.chain(
    "engineering",
    name="telemetry_gap",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:gap_start",
        "int:gap_minutes",
        "int:backfilled_minutes",
        "text:cause",
    ),
    states=("detected", "backfilled", "accepted"),
    readonly_fields=("site_id", "gap_start"),
    summary_fields=("site_id", "gap_start", "gap_minutes", "backfilled_minutes"),
    unique_fields=("site_id", "gap_start"),
)

SCADA_POINT = declarations.chain(
    "engineering",
    name="scada_point",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:point_ref",
        "enum:kind:analog|digital|counter",
        "int:scan_seconds",
        "int:deadband_bp",
    ),
    states=("configured", "active", "disabled"),
    readonly_fields=("site_id", "point_ref"),
    summary_fields=("site_id", "point_ref", "kind", "scan_seconds"),
    unique_fields=("point_ref",),
)

ENTITIES = (DATA_LOGGER, ALARM_THRESHOLD, TELEMETRY_GAP, SCADA_POINT)
