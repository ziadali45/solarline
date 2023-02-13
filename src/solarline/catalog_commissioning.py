"""Commissioning tests and inspections: proof the system is safe."""

from __future__ import annotations

from solarline.declarations import Entity, bp, day, enum, integer, ref, text
from solarline.engine import Catalog

COMMISSIONING_TEST = Entity(
    name="commissioning_test",
    fields=(
        ref("project_id", "project"),
        ref("tester_id", "staff"),
        enum(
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
        integer("measured_value", minimum=0),
        text("unit"),
        integer("pass_threshold", minimum=0),
        day("tested_on"),
    ),
    states=("recorded", "passed", "failed", "retest"),
    transitions={
        "recorded": ("passed", "failed"),
        "passed": (),
        "failed": ("retest",),
        "retest": ("passed", "failed"),
    },
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("project_id",),
    summary_fields=("project_id", "kind", "measured_value"),
)

INSPECTION = Entity(
    name="inspection",
    fields=(
        ref("site_id", "site"),
        ref("inspector_id", "staff"),
        enum("kind", ("handover", "annual", "post_fault", "warranty", "safety")),
        day("inspected_on"),
        bp("soiling_loss_bp"),
        integer("hotspots_found", minimum=0),
        text("findings", required=False),
    ),
    states=("scheduled", "complete", "actions_raised", "closed", "cancelled"),
    transitions={
        "scheduled": ("complete", "cancelled"),
        "complete": ("actions_raised", "closed"),
        "actions_raised": ("closed",),
        "closed": (),
        "cancelled": (),
    },
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "inspected_on"),
)


def register(catalog: Catalog) -> None:
    catalog.register(COMMISSIONING_TEST)
    catalog.register(INSPECTION)
