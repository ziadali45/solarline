"""Telemetry imports and meter readings: measured energy, exact Wh."""

from __future__ import annotations

from solarline.declarations import Entity, day, enum, integer, ref, text
from solarline.engine import Catalog

TELEMETRY_IMPORT = Entity(
    name="telemetry_import",
    fields=(
        ref("site_id", "site"),
        enum("source", ("inverter_portal", "meter_csv", "manual", "api")),
        day("period_start"),
        day("period_end"),
        integer("rows_received", minimum=0),
        integer("rows_accepted", minimum=0),
        text("checksum", required=False),
    ),
    states=("received", "validated", "applied", "rejected"),
    transitions={
        "received": ("validated", "rejected"),
        "validated": ("applied", "rejected"),
        "applied": (),
        "rejected": (),
    },
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "source", "rows_accepted"),
)

METER_READING = Entity(
    name="meter_reading",
    fields=(
        ref("site_id", "site"),
        enum("channel", ("generation", "export", "import", "consumption", "battery_charge", "battery_discharge")),
        day("reading_on"),
        integer("energy_wh", minimum=0),
        enum("quality", ("measured", "estimated", "corrected")),
    ),
    states=("recorded", "verified", "disputed", "superseded"),
    transitions={
        "recorded": ("verified", "disputed"),
        "verified": ("disputed", "superseded"),
        "disputed": ("verified", "superseded"),
        "superseded": (),
    },
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("site_id", "channel", "reading_on"),
    summary_fields=("site_id", "channel", "energy_wh"),
)


def register(catalog: Catalog) -> None:
    catalog.register(TELEMETRY_IMPORT)
    catalog.register(METER_READING)
