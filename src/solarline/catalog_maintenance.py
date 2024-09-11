"""Faults and preventive maintenance: keeping arrays generating."""

from __future__ import annotations

from solarline import declarations

FAULT_TICKET = declarations.Entity(
    name="fault_ticket",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum(
            "category",
            ("inverter", "panel", "battery", "wiring", "monitoring", "structural", "other"),
        ),
        declarations.enum("severity", ("critical", "major", "minor")),
        declarations.text("summary"),
        declarations.day("reported_on"),
        declarations.day("due_on"),
        declarations.ref("assignee_id", "staff", required=False),
        declarations.integer("lost_yield_wh", minimum=0),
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
    readonly_fields=("site_id",),
    summary_fields=("site_id", "category", "severity", "due_on"),
)

MAINTENANCE_PLAN = declarations.Entity(
    name="maintenance_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum(
            "kind", ("cleaning", "inspection", "torque_check", "vegetation", "thermal_scan")
        ),
        declarations.integer("interval_days", minimum=1),
        declarations.day("next_due_on"),
        declarations.cents("visit_price_cents", minimum=0),
    ),
    states=("active", "paused", "ended"),
    transitions={
        "active": ("paused", "ended"),
        "paused": ("active", "ended"),
        "ended": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "next_due_on"),
)

MAINTENANCE_VISIT = declarations.Entity(
    name="maintenance_visit",
    fields=(
        declarations.ref("plan_id", "maintenance_plan"),
        declarations.ref("crew_id", "crew", required=False),
        declarations.day("scheduled_on"),
        declarations.day("completed_on", required=False),
        declarations.text("outcome", required=False),
    ),
    states=("scheduled", "done", "missed", "cancelled"),
    transitions={
        "scheduled": ("done", "missed", "cancelled"),
        "done": (),
        "missed": ("scheduled",),
        "cancelled": (),
    },
    readonly_fields=("plan_id",),
    summary_fields=("plan_id", "scheduled_on"),
)


ENTITIES = (
    FAULT_TICKET,
    MAINTENANCE_PLAN,
    MAINTENANCE_VISIT,
)
