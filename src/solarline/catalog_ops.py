"""Documents, diary tasks and safety permits."""

from __future__ import annotations

from solarline.declarations import Entity, boolean, day, enum, ref, text
from solarline.engine import Catalog

DOCUMENT = Entity(
    name="document",
    fields=(
        ref("site_id", "site", required=False),
        enum(
            "kind",
            ("contract", "design", "permit", "certificate", "manual", "photo", "other"),
        ),
        text("title"),
        text("storage_ref"),
        text("checksum", required=False),
    ),
    states=("filed", "superseded", "archived"),
    transitions={
        "filed": ("superseded", "archived"),
        "superseded": ("archived",),
        "archived": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    summary_fields=("kind", "title"),
)

TASK = Entity(
    name="task",
    fields=(
        text("title"),
        ref("site_id", "site", required=False),
        ref("assignee_id", "staff", required=False),
        day("due_on"),
        enum("priority", ("low", "normal", "high", "urgent")),
    ),
    states=("open", "doing", "done", "cancelled"),
    transitions={
        "open": ("doing", "done", "cancelled"),
        "doing": ("done", "open", "cancelled"),
        "done": (),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    summary_fields=("title", "due_on", "priority"),
)

SAFETY_PERMIT = Entity(
    name="safety_permit",
    fields=(
        ref("project_id", "project"),
        enum("kind", ("working_at_height", "electrical_isolation", "hot_work", "excavation")),
        ref("issued_by_id", "staff"),
        day("valid_from"),
        day("valid_until"),
        boolean("risk_assessment_done"),
    ),
    states=("draft", "active", "closed", "revoked"),
    transitions={
        "draft": ("active", "revoked"),
        "active": ("closed", "revoked"),
        "closed": (),
        "revoked": (),
    },
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("project_id",),
    summary_fields=("project_id", "kind", "valid_until"),
)


def register(catalog: Catalog) -> None:
    catalog.register(DOCUMENT)
    catalog.register(TASK)
    catalog.register(SAFETY_PERMIT)
