"""
Safety operations workflows: Permit audits, lifting plans, confined-space entries and
incident actions keep high-risk work controlled.
"""

from __future__ import annotations

from solarline import workflow

close_permit_audit = workflow.gate(
    "ops.manage",
    "permit_audit",
    "audited",
    "closed",
    lambda row: int(row["findings_closed"]) < int(row["findings"]),
    "permit_findings_open",
    "audit closed with findings still open",
)

approve_lifting_plan = workflow.gate(
    "engineering.manage",
    "lifting_plan",
    "draft",
    "approved",
    lambda row: int(row["load_kg"]) > int(row["crane_capacity_kg"]),
    "lift_over_capacity",
    "load exceeds crane capacity",
)

enter_confined_space = workflow.gate(
    "ops.manage",
    "confined_space_entry",
    "planned",
    "entered",
    lambda row: int(row["oxygen_bp"]) < int(row["minimum_oxygen_bp"]),
    "confined_oxygen_low",
    "entry with oxygen below minimum",
)

verify_incident_action = workflow.gate(
    "ops.manage",
    "incident_action",
    "open",
    "verified",
    lambda row: row["status"] == "done" and str(row["closed_on"]) > str(row["due_on"]),
    "incident_action_late",
    "action verified done after its due date",
)
