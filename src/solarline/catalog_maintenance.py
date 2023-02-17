"""Faults and preventive maintenance: keeping arrays generating."""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, integer, ref, text
from solarline.engine import Catalog

FAULT_TICKET = Entity(
    name="fault_ticket",
    fields=(
        ref("site_id", "site"),
        enum(
            "category",
            ("inverter", "panel", "battery", "wiring", "monitoring", "structural", "other"),
        ),
        enum("severity", ("critical", "major", "minor")),
        text("summary"),
        day("reported_on"),
        day("due_on"),
        ref("assignee_id", "staff", required=False),
        integer("lost_yield_wh", minimum=0),
    ),
    states=("open", "triaged", "in_progress", "resolved", "closed", "cancelled"),
    transitions={
        "open": ("triaged", "cancelled"),
        "triaged": ("in_progress", "cancelled"),
        "in_progress": ("resolved",),
        "resolved": ("closed", "in_progress"),
        "closed": (),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "category", "severity", "due_on"),
)

MAINTENANCE_PLAN = Entity(
    name="maintenance_plan",
    fields=(
        ref("site_id", "site"),
        enum("kind", ("cleaning", "inspection", "torque_check", "vegetation", "thermal_scan")),
        integer("interval_days", minimum=1),
        day("next_due_on"),
        cents("visit_price_cents", minimum=0),
    ),
    states=("active", "paused", "ended"),
    transitions={
        "active": ("paused", "ended"),
        "paused": ("active", "ended"),
        "ended": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "next_due_on"),
)

MAINTENANCE_VISIT = Entity(
    name="maintenance_visit",
    fields=(
        ref("plan_id", "maintenance_plan"),
        ref("crew_id", "crew", required=False),
        day("scheduled_on"),
        day("completed_on", required=False),
        text("outcome", required=False),
    ),
    states=("scheduled", "done", "missed", "cancelled"),
    transitions={
        "scheduled": ("done", "missed", "cancelled"),
        "done": (),
        "missed": ("scheduled",),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("plan_id",),
    summary_fields=("plan_id", "scheduled_on"),
)


def register(catalog: Catalog) -> None:
    catalog.register(FAULT_TICKET)
    catalog.register(MAINTENANCE_PLAN)
    catalog.register(MAINTENANCE_VISIT)
