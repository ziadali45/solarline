"""Commissioning tests and inspections: proof the system is safe."""

from __future__ import annotations

from solarline import declarations

COMMISSIONING_TEST = declarations.seated(
    "engineering",
    name="commissioning_test",
    fields=(
        declarations.ref("project_id", "project"),
        declarations.ref("tester_id", "staff"),
        declarations.enum(
            "kind",
            (
                "insulation_resistance",
                "earth_continuity",
                "polarity",
                "string_voc",
                "inverter_function",
                "anti_islanding",
                "rcd_trip",
            ),
        ),
        declarations.integer("measured_value", minimum=0),
        declarations.text("unit"),
        declarations.integer("pass_threshold", minimum=0),
        declarations.day("tested_on"),
    ),
    states=("recorded", "passed", "failed", "retest"),
    transitions={
        "recorded": ("passed", "failed"),
        "passed": (),
        "failed": ("retest",),
        "retest": ("passed", "failed"),
    },
    readonly_fields=("project_id",),
    summary_fields=("project_id", "kind", "measured_value"),
)

INSPECTION = declarations.seated(
    "engineering",
    name="inspection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("inspector_id", "staff"),
        declarations.enum("kind", ("handover", "annual", "post_fault", "warranty", "safety")),
        declarations.day("inspected_on"),
        declarations.bp("soiling_loss_bp"),
        declarations.integer("hotspots_found", minimum=0),
        declarations.text("findings", required=False),
    ),
    states=("scheduled", "complete", "actions_raised", "closed", "cancelled"),
    transitions={
        "scheduled": ("complete", "cancelled"),
        "complete": ("actions_raised", "closed"),
        "actions_raised": ("closed",),
        "closed": (),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "inspected_on"),
)


ENTITIES = (
    COMMISSIONING_TEST,
    INSPECTION,
)
