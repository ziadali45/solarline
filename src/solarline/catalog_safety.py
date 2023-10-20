"""Safety records: incidents, training, toolbox talks and PPE.

Safety permits authorise work; these records evidence that people
were trained, briefed and equipped, and what happened when they were
not.
"""

from __future__ import annotations

from solarline.declarations import boolean, day, enum, integer, ref, seated, text

INCIDENT_REPORT = seated(
    "ops",
    name="incident_report",
    fields=(
        ref("site_id", "site", required=False),
        ref("reported_by_id", "staff"),
        day("occurred_on"),
        enum("kind", ("injury", "near_miss", "property_damage", "environmental", "electrical")),
        enum("severity", ("minor", "major", "critical")),
        text("summary"),
        integer("lost_days", minimum=0),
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

TRAINING_RECORD = seated(
    "ops",
    name="training_record",
    fields=(
        ref("staff_id", "staff"),
        enum(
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
        day("completed_on"),
        day("expires_on"),
        text("provider"),
        boolean("passed"),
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

TOOLBOX_TALK = seated(
    "ops",
    name="toolbox_talk",
    fields=(
        ref("project_id", "project", required=False),
        ref("led_by_id", "staff"),
        day("held_on"),
        text("topic"),
        integer("attendees", minimum=0),
        boolean("signoff_complete"),
    ),
    states=("planned", "held", "cancelled"),
    transitions={
        "planned": ("held", "cancelled"),
        "held": (),
        "cancelled": (),
    },
    summary_fields=("topic", "held_on", "attendees"),
)

PPE_ITEM = seated(
    "ops",
    name="ppe_item",
    fields=(
        ref("staff_id", "staff"),
        enum("kind", ("harness", "helmet", "gloves", "eye_protection", "boots", "hi_vis")),
        text("serial_number", required=False),
        day("issued_on"),
        day("inspection_due_on"),
        boolean("fit_checked"),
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
