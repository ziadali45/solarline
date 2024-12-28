"""Workforce operations: subcontractors, time, expenses, vehicles.

Install crews are a mix of staff and subcontractors whose insurance
must be live before they climb a roof.  Time is recorded in exact
minutes, expenses need a receipt reference before money moves, and
a vehicle returns to service only with MOT and insurance in date.
"""

from __future__ import annotations

from solarline import declarations

SUBCONTRACTOR = declarations.seated(
    "ops",
    name="subcontractor",
    fields=(
        declarations.text("name"),
        declarations.enum("trade", ("electrical", "civil", "roofing", "logistics")),
        declarations.text("contact_email"),
        declarations.day("insurance_expires_on"),
        declarations.cents("day_rate_cents", minimum=0),
    ),
    states=("onboarding", "approved", "suspended", "offboarded"),
    transitions={
        "onboarding": ("approved", "offboarded"),
        "approved": ("suspended", "offboarded"),
        "suspended": ("approved", "offboarded"),
        "offboarded": (),
    },
    readonly_fields=("name", "trade"),
    summary_fields=("name", "trade", "insurance_expires_on"),
)

TIMESHEET = declarations.seated(
    "ops",
    name="timesheet",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.ref("project_id", "project", required=False),
        declarations.day("week_starting"),
        declarations.integer("minutes_worked", minimum=0),
        declarations.integer("overtime_minutes", minimum=0),
    ),
    states=("draft", "submitted", "approved", "rejected", "paid"),
    transitions={
        "draft": ("submitted",),
        "submitted": ("approved", "rejected"),
        "approved": ("paid",),
        "rejected": ("draft",),
        "paid": (),
    },
    readonly_fields=("staff_id", "week_starting"),
    summary_fields=("staff_id", "week_starting", "minutes_worked"),
)

EXPENSE_CLAIM = declarations.seated(
    "finance",
    name="expense_claim",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.enum("category", ("travel", "fuel", "tools", "accommodation")),
        declarations.cents("amount_cents", minimum=0),
        declarations.day("incurred_on"),
        declarations.text("receipt_ref", required=False),
    ),
    states=("draft", "submitted", "approved", "reimbursed", "rejected"),
    transitions={
        "draft": ("submitted",),
        "submitted": ("approved", "rejected"),
        "approved": ("reimbursed",),
        "rejected": ("draft",),
        "reimbursed": (),
    },
    readonly_fields=("staff_id", "incurred_on"),
    summary_fields=("staff_id", "category", "amount_cents", "incurred_on"),
)

VEHICLE = declarations.seated(
    "ops",
    name="vehicle",
    fields=(
        declarations.text("registration"),
        declarations.enum("kind", ("van", "truck", "car")),
        declarations.integer("odometer_km", minimum=0),
        declarations.day("mot_due_on"),
        declarations.day("insured_until"),
    ),
    states=("active", "in_service", "off_road", "retired"),
    transitions={
        "active": ("in_service", "off_road", "retired"),
        "in_service": ("active", "retired"),
        "off_road": ("active", "retired"),
        "retired": (),
    },
    readonly_fields=("registration", "kind"),
    summary_fields=("registration", "kind", "mot_due_on"),
)

ENTITIES = (SUBCONTRACTOR, TIMESHEET, EXPENSE_CLAIM, VEHICLE)
