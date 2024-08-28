"""Installation projects, crews and crew assignments."""

from __future__ import annotations

from solarline import declarations

PROJECT = declarations.Entity(
    name="project",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("quote_id", "quote", required=False),
        declarations.ref("manager_id", "staff"),
        declarations.integer("capacity_w", minimum=1),
        declarations.day("planned_start"),
        declarations.day("planned_finish"),
        declarations.cents("budget_cents", minimum=0),
        declarations.bp("progress_bp"),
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
    readonly_fields=("site_id",),
    summary_fields=("site_id", "capacity_w", "progress_bp"),
)

CREW = declarations.Entity(
    name="crew",
    fields=(
        declarations.text("name", unique=True),
        declarations.ref("lead_id", "staff"),
        declarations.integer("size", minimum=1),
        declarations.enum("specialism", ("roof", "ground", "electrical", "battery", "general")),
    ),
    states=("active", "stood_down", "disbanded"),
    transitions={
        "active": ("stood_down", "disbanded"),
        "stood_down": ("active", "disbanded"),
        "disbanded": (),
    },
    summary_fields=("name", "specialism", "size"),
)

ASSIGNMENT = declarations.Entity(
    name="assignment",
    fields=(
        declarations.ref("project_id", "project"),
        declarations.ref("crew_id", "crew"),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
        declarations.enum("role", ("install", "electrical", "commissioning", "inspection")),
    ),
    states=("booked", "on_site", "done", "cancelled"),
    transitions={
        "booked": ("on_site", "cancelled"),
        "on_site": ("done",),
        "done": (),
        "cancelled": (),
    },
    readonly_fields=("project_id", "crew_id"),
    summary_fields=("project_id", "crew_id", "starts_on"),
)


ENTITIES = (
    PROJECT,
    CREW,
    ASSIGNMENT,
)
