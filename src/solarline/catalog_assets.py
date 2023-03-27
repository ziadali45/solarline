"""Installed assets, string layouts and monitoring alerts."""

from __future__ import annotations

from solarline.declarations import Entity, day, enum, integer, ref, seated, text
from solarline.engine import Catalog

INSTALLED_ASSET = Entity(
    name="installed_asset",
    fields=(
        ref("site_id", "site"),
        enum("kind", ("panel_array", "inverter", "battery", "meter", "mounting")),
        text("serial_number", required=False, unique=True),
        integer("capacity_w", minimum=0),
        day("installed_on"),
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

STRING_LAYOUT = seated(
    "engineering",
    name="string_layout",
    fields=(
        ref("site_id", "site"),
        ref("panel_model_id", "panel_model"),
        ref("inverter_model_id", "inverter_model"),
        integer("panels_in_series", minimum=1),
        integer("parallel_strings", minimum=1),
        integer("string_voc_mv", minimum=1),
        integer("array_w", minimum=1),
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

MONITORING_ALERT = Entity(
    name="monitoring_alert",
    fields=(
        ref("site_id", "site"),
        enum("kind", ("offline", "underperformance", "overtemperature", "grid_fault")),
        day("raised_on"),
        integer("lost_yield_wh", minimum=0),
        ref("fault_ticket_id", "fault_ticket", required=False),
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
