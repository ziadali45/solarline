"""Safety records: incidents, training, toolbox talks and PPE.

Safety permits authorise work; these records evidence that people
were trained, briefed and equipped, and what happened when they were
not.
"""

from __future__ import annotations

from solarline import declarations

INCIDENT_REPORT = declarations.seated(
    "ops",
    name="incident_report",
    fields=(
        declarations.ref("site_id", "site", required=False),
        declarations.ref("reported_by_id", "staff"),
        declarations.day("occurred_on"),
        declarations.enum(
            "kind", ("injury", "near_miss", "property_damage", "environmental", "electrical")
        ),
        declarations.enum("severity", ("minor", "major", "critical")),
        declarations.text("summary"),
        declarations.integer("lost_days", minimum=0),
    ),
    states=("reported", "investigating", "actions_open", "closed", "cancelled"),
    transitions={
        "reported": ("investigating", "cancelled"),
        "investigating": ("actions_open", "closed"),
        "actions_open": ("closed",),
        "closed": (),
        "cancelled": (),
    },
    readonly_fields=("occurred_on",),
    summary_fields=("kind", "severity", "occurred_on"),
)

TRAINING_RECORD = declarations.seated(
    "ops",
    name="training_record",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.enum(
            "course",
            (
                "working_at_height",
                "electrical_safety",
                "manual_handling",
                "first_aid",
                "asbestos_awareness",
                "battery_handling",
            ),
        ),
        declarations.day("completed_on"),
        declarations.day("expires_on"),
        declarations.text("provider"),
        declarations.boolean("passed"),
    ),
    states=("recorded", "verified", "expired", "cancelled"),
    transitions={
        "recorded": ("verified", "cancelled"),
        "verified": ("expired",),
        "expired": (),
        "cancelled": (),
    },
    readonly_fields=("staff_id", "course"),
    summary_fields=("staff_id", "course", "expires_on"),
)

TOOLBOX_TALK = declarations.seated(
    "ops",
    name="toolbox_talk",
    fields=(
        declarations.ref("project_id", "project", required=False),
        declarations.ref("led_by_id", "staff"),
        declarations.day("held_on"),
        declarations.text("topic"),
        declarations.integer("attendees", minimum=0),
        declarations.boolean("signoff_complete"),
    ),
    states=("planned", "held", "cancelled"),
    transitions={
        "planned": ("held", "cancelled"),
        "held": (),
        "cancelled": (),
    },
    summary_fields=("topic", "held_on", "attendees"),
)

PPE_ITEM = declarations.seated(
    "ops",
    name="ppe_item",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.enum(
            "kind", ("harness", "helmet", "gloves", "eye_protection", "boots", "hi_vis")
        ),
        declarations.text("serial_number", required=False),
        declarations.day("issued_on"),
        declarations.day("inspection_due_on"),
        declarations.boolean("fit_checked"),
    ),
    states=("issued", "in_inspection", "condemned", "returned", "cancelled"),
    transitions={
        "issued": ("in_inspection", "returned", "condemned", "cancelled"),
        "in_inspection": ("issued", "condemned"),
        "condemned": (),
        "returned": (),
        "cancelled": (),
    },
    readonly_fields=("staff_id", "kind"),
    summary_fields=("staff_id", "kind", "inspection_due_on"),
)

ENTITIES = (
    INCIDENT_REPORT,
    TRAINING_RECORD,
    TOOLBOX_TALK,
    PPE_ITEM,
)
