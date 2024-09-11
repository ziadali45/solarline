"""Telemetry imports and meter readings: measured energy, exact Wh."""

from __future__ import annotations

from solarline import declarations

TELEMETRY_IMPORT = declarations.seated(
    "engineering",
    name="telemetry_import",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("source", ("inverter_portal", "meter_csv", "manual", "api")),
        declarations.day("period_start"),
        declarations.day("period_end"),
        declarations.integer("rows_received", minimum=0),
        declarations.integer("rows_accepted", minimum=0),
        declarations.text("checksum", required=False),
    ),
    states=("received", "validated", "applied", "rejected"),
    transitions={
        "received": ("validated", "rejected"),
        "validated": ("applied", "rejected"),
        "applied": (),
        "rejected": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "source", "rows_accepted"),
)

METER_READING = declarations.seated(
    "engineering",
    name="meter_reading",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum(
            "channel",
            (
                "generation",
                "export",
                "import",
                "consumption",
                "battery_charge",
                "battery_discharge",
            ),
        ),
        declarations.day("reading_on"),
        declarations.integer("energy_wh", minimum=0),
        declarations.enum("quality", ("measured", "estimated", "corrected")),
    ),
    states=("recorded", "verified", "disputed", "superseded"),
    transitions={
        "recorded": ("verified", "disputed"),
        "verified": ("disputed", "superseded"),
        "disputed": ("verified", "superseded"),
        "superseded": (),
    },
    readonly_fields=("site_id", "channel", "reading_on"),
    summary_fields=("site_id", "channel", "energy_wh"),
)


ENTITIES = (
    TELEMETRY_IMPORT,
    METER_READING,
)
