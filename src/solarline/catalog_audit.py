"""Audit and compliance: programmes, findings, corrective actions.

Certification audits run to a programme, findings carry a severity
and a due day, corrective actions close only with evidence, and
compliance obligations name their owner and review day so nothing
lapses unnoticed.
"""

from __future__ import annotations

from solarline import declarations

AUDIT_PROGRAMME = declarations.seated(
    "engineering",
    name="audit_programme",
    fields=(
        declarations.text("standard"),
        declarations.integer("year", minimum=2000),
        declarations.text("auditor"),
        declarations.day("planned_on"),
    ),
    states=("planned", "in_progress", "completed", "cancelled"),
    transitions={
        "planned": ("in_progress", "cancelled"),
        "in_progress": ("completed",),
        "completed": (),
        "cancelled": (),
    },
    readonly_fields=("standard", "year"),
    summary_fields=("standard", "year", "auditor", "planned_on"),
)

AUDIT_FINDING = declarations.seated(
    "engineering",
    name="audit_finding",
    fields=(
        declarations.ref("programme_id", "audit_programme"),
        declarations.enum("severity", ("major", "minor", "observation")),
        declarations.text("clause"),
        declarations.text("summary"),
        declarations.day("raised_on"),
        declarations.day("due_on"),
    ),
    states=("open", "action_agreed", "closed"),
    transitions={
        "open": ("action_agreed",),
        "action_agreed": ("closed",),
        "closed": (),
    },
    readonly_fields=("programme_id", "severity", "raised_on"),
    summary_fields=("programme_id", "severity", "clause", "due_on"),
)

CORRECTIVE_ACTION = declarations.seated(
    "ops",
    name="corrective_action",
    fields=(
        declarations.ref("finding_id", "audit_finding"),
        declarations.text("owner"),
        declarations.text("action"),
        declarations.day("due_on"),
        declarations.text("evidence_ref", required=False),
    ),
    states=("agreed", "in_progress", "done", "verified"),
    transitions={
        "agreed": ("in_progress",),
        "in_progress": ("done",),
        "done": ("verified",),
        "verified": (),
    },
    readonly_fields=("finding_id", "owner"),
    summary_fields=("finding_id", "owner", "due_on"),
)

COMPLIANCE_OBLIGATION = declarations.seated(
    "engineering",
    name="compliance_obligation",
    fields=(
        declarations.text("title"),
        declarations.enum("source", ("permit", "standard", "contract", "regulation")),
        declarations.text("owner"),
        declarations.day("review_on"),
        declarations.integer("review_interval_days", minimum=1),
    ),
    states=("active", "suspended", "retired"),
    transitions={
        "active": ("suspended", "retired"),
        "suspended": ("active", "retired"),
        "retired": (),
    },
    readonly_fields=("title", "source"),
    summary_fields=("title", "source", "owner", "review_on"),
)

ENTITIES = (AUDIT_PROGRAMME, AUDIT_FINDING, CORRECTIVE_ACTION, COMPLIANCE_OBLIGATION)
