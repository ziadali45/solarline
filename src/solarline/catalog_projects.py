"""Installation projects, crews and crew assignments."""

from __future__ import annotations

from solarline.declarations import Entity, bp, cents, day, enum, integer, ref, text
from solarline.engine import Catalog

PROJECT = Entity(
    name="project",
    fields=(
        ref("site_id", "site"),
        ref("quote_id", "quote", required=False),
        ref("manager_id", "staff"),
        integer("capacity_w", minimum=1),
        day("planned_start"),
        day("planned_finish"),
        cents("budget_cents", minimum=0),
        bp("progress_bp"),
    ),
    states=(
        "planned",
        "scheduled",
        "installing",
        "commissioning",
        "handover",
        "complete",
        "cancelled",
    ),
    transitions={
        "planned": ("scheduled", "cancelled"),
        "scheduled": ("installing", "cancelled"),
        "installing": ("commissioning", "cancelled"),
        "commissioning": ("handover",),
        "handover": ("complete",),
        "complete": (),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "capacity_w", "progress_bp"),
)

CREW = Entity(
    name="crew",
    fields=(
        text("name", unique=True),
        ref("lead_id", "staff"),
        integer("size", minimum=1),
        enum("specialism", ("roof", "ground", "electrical", "battery", "general")),
    ),
    states=("active", "stood_down", "disbanded"),
    transitions={
        "active": ("stood_down", "disbanded"),
        "stood_down": ("active", "disbanded"),
        "disbanded": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    summary_fields=("name", "specialism", "size"),
)

ASSIGNMENT = Entity(
    name="assignment",
    fields=(
        ref("project_id", "project"),
        ref("crew_id", "crew"),
        day("starts_on"),
        day("ends_on"),
        enum("role", ("install", "electrical", "commissioning", "inspection")),
    ),
    states=("booked", "on_site", "done", "cancelled"),
    transitions={
        "booked": ("on_site", "cancelled"),
        "on_site": ("done",),
        "done": (),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("project_id", "crew_id"),
    summary_fields=("project_id", "crew_id", "starts_on"),
)


def register(catalog: Catalog) -> None:
    catalog.register(PROJECT)
    catalog.register(CREW)
    catalog.register(ASSIGNMENT)
