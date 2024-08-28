"""Documents, diary tasks and safety permits."""

from __future__ import annotations

from solarline import declarations

DOCUMENT = declarations.Entity(
    name="document",
    fields=(
        declarations.ref("site_id", "site", required=False),
        declarations.enum(
            "kind",
            ("contract", "design", "permit", "certificate", "manual", "photo", "other"),
        ),
        declarations.text("title"),
        declarations.text("storage_ref"),
        declarations.text("checksum", required=False),
    ),
    states=("filed", "superseded", "archived"),
    transitions={
        "filed": ("superseded", "archived"),
        "superseded": ("archived",),
        "archived": (),
    },
    summary_fields=("kind", "title"),
)

TASK = declarations.Entity(
    name="task",
    fields=(
        declarations.text("title"),
        declarations.ref("site_id", "site", required=False),
        declarations.ref("assignee_id", "staff", required=False),
        declarations.day("due_on"),
        declarations.enum("priority", ("low", "normal", "high", "urgent")),
    ),
    states=("open", "doing", "done", "cancelled"),
    transitions={
        "open": ("doing", "done", "cancelled"),
        "doing": ("done", "open", "cancelled"),
        "done": (),
        "cancelled": (),
    },
    summary_fields=("title", "due_on", "priority"),
)

SAFETY_PERMIT = declarations.seated(
    "engineering",
    name="safety_permit",
    fields=(
        declarations.ref("project_id", "project"),
        declarations.enum(
            "kind", ("working_at_height", "electrical_isolation", "hot_work", "excavation")
        ),
        declarations.ref("issued_by_id", "staff"),
        declarations.day("valid_from"),
        declarations.day("valid_until"),
        declarations.boolean("risk_assessment_done"),
    ),
    states=("draft", "active", "closed", "revoked"),
    transitions={
        "draft": ("active", "revoked"),
        "active": ("closed", "revoked"),
        "closed": (),
        "revoked": (),
    },
    readonly_fields=("project_id",),
    summary_fields=("project_id", "kind", "valid_until"),
)


ENTITIES = (
    DOCUMENT,
    TASK,
    SAFETY_PERMIT,
)
