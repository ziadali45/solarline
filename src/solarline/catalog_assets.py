"""Installed assets, string layouts and monitoring alerts."""

from __future__ import annotations

from solarline import declarations

INSTALLED_ASSET = declarations.Entity(
    name="installed_asset",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("kind", ("panel_array", "inverter", "battery", "meter", "mounting")),
        declarations.text("serial_number", required=False, unique=True),
        declarations.integer("capacity_w", minimum=0),
        declarations.day("installed_on"),
    ),
    states=("installed", "faulty", "replaced", "removed"),
    transitions={
        "installed": ("faulty", "removed"),
        "faulty": ("installed", "replaced", "removed"),
        "replaced": (),
        "removed": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "capacity_w"),
)

STRING_LAYOUT = declarations.seated(
    "engineering",
    name="string_layout",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("panel_model_id", "panel_model"),
        declarations.ref("inverter_model_id", "inverter_model"),
        declarations.integer("panels_in_series", minimum=1),
        declarations.integer("parallel_strings", minimum=1),
        declarations.integer("string_voc_mv", minimum=1),
        declarations.integer("array_w", minimum=1),
    ),
    states=("draft", "checked", "installed", "superseded", "cancelled"),
    transitions={
        "draft": ("checked", "cancelled"),
        "checked": ("installed", "superseded"),
        "installed": ("superseded",),
        "superseded": (),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "panels_in_series", "array_w"),
)

MONITORING_ALERT = declarations.Entity(
    name="monitoring_alert",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("kind", ("offline", "underperformance", "overtemperature", "grid_fault")),
        declarations.day("raised_on"),
        declarations.integer("lost_yield_wh", minimum=0),
        declarations.ref("fault_ticket_id", "fault_ticket", required=False),
    ),
    states=("raised", "acknowledged", "cleared", "escalated"),
    transitions={
        "raised": ("acknowledged", "escalated"),
        "acknowledged": ("cleared", "escalated"),
        "escalated": ("acknowledged", "cleared"),
        "cleared": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "raised_on"),
)

ENTITIES = (INSTALLED_ASSET, STRING_LAYOUT, MONITORING_ALERT)
