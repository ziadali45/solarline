"""
Safety operations: Permit audits, lifting plans, confined-space entries and incident
actions keep high-risk work controlled.
"""

from __future__ import annotations

from solarline import declarations

PERMIT_AUDIT = declarations.chain(
    "ops",
    name="permit_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:audited_on",
        "int:permits_checked",
        "int:findings",
        "int:findings_closed",
    ),
    states=("scheduled", "audited", "closed"),
    readonly_fields=("site_id", "audited_on"),
    summary_fields=("site_id", "audited_on", "permits_checked", "findings"),
    unique_fields=("site_id", "audited_on"),
)

LIFTING_PLAN = declarations.chain(
    "engineering",
    name="lifting_plan",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:load_ref", "int:load_kg", "int:crane_capacity_kg", "day:lift_on"
    ),
    states=("draft", "approved", "completed"),
    readonly_fields=("site_id", "load_ref"),
    summary_fields=("site_id", "load_ref", "load_kg", "crane_capacity_kg"),
    unique_fields=("load_ref", "lift_on"),
)

CONFINED_SPACE_ENTRY = declarations.chain(
    "ops",
    name="confined_space_entry",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:space_ref",
        "day:entered_on",
        "int:oxygen_bp",
        "int:minimum_oxygen_bp",
    ),
    states=("planned", "entered", "exited"),
    readonly_fields=("site_id", "space_ref"),
    summary_fields=("site_id", "space_ref", "entered_on", "oxygen_bp"),
    unique_fields=("space_ref", "entered_on"),
)

INCIDENT_ACTION = declarations.chain(
    "ops",
    name="incident_action",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:action_ref",
        "day:due_on",
        "day:closed_on",
        "enum:status:open|done|overdue",
    ),
    states=("open", "verified", "closed"),
    readonly_fields=("site_id", "action_ref"),
    summary_fields=("site_id", "action_ref", "due_on", "closed_on"),
    unique_fields=("action_ref",),
)

ENTITIES = (PERMIT_AUDIT, LIFTING_PLAN, CONFINED_SPACE_ENTRY, INCIDENT_ACTION)
