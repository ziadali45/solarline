"""
Module operations: Soiling losses, hot-spot scans, connector checks and string balancing
keep module yield honest.
"""

from __future__ import annotations

from solarline import declarations

SOILING_MEASUREMENT = declarations.chain(
    "ops",
    name="soiling_measurement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:measured_on",
        "bp:loss_bp",
        "bp:clean_threshold_bp",
        "enum:action:clean|monitor|wash",
    ),
    states=("taken", "assessed", "closed"),
    readonly_fields=("site_id", "measured_on"),
    summary_fields=("site_id", "measured_on", "loss_bp", "clean_threshold_bp"),
    unique_fields=("site_id", "measured_on"),
)

HOTSPOT_SCAN = declarations.chain(
    "engineering",
    name="hotspot_scan",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:scanned_on", "int:hotspots", "int:modules_scanned", "int:replaced"
    ),
    states=("planned", "scanned", "closed"),
    readonly_fields=("site_id", "scanned_on"),
    summary_fields=("site_id", "scanned_on", "hotspots", "modules_scanned"),
    unique_fields=("site_id", "scanned_on"),
)

CONNECTOR_INSPECTION = declarations.chain(
    "ops",
    name="connector_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:inspected_on", "int:checked", "int:failed", "int:remade"
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "checked", "failed"),
    unique_fields=("site_id", "inspected_on"),
)

STRING_BALANCE_TEST = declarations.chain(
    "engineering",
    name="string_balance_test",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:tested_on", "bp:spread_bp", "bp:limit_bp", "int:strings"
    ),
    states=("planned", "tested", "accepted"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "spread_bp", "limit_bp"),
    unique_fields=("site_id", "tested_on"),
)

ENTITIES = (SOILING_MEASUREMENT, HOTSPOT_SCAN, CONNECTOR_INSPECTION, STRING_BALANCE_TEST)
