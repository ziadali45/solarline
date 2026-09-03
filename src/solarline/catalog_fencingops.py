"""
Fencing operations: Fence inspections, mesh repairs and gate signage keep boundaries
intact.
"""

from __future__ import annotations

from solarline import declarations

FENCE_LINE_INSPECTION = declarations.site_chain(
    "ops",
    "fence_line_inspection",
    ("int:metres_checked", "int:metres_damaged", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

MESH_REPAIR_BATCH = declarations.site_chain(
    "ops",
    "mesh_repair_batch",
    ("int:panels_repaired", "int:panels_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

POST_REPLACEMENT_RECORD = declarations.site_chain(
    "ops",
    "post_replacement_record",
    ("int:posts_replaced", "int:posts_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

SIGNAGE_AUDIT_RECORD = declarations.site_chain(
    "engineering",
    "signage_audit_record",
    ("int:signs_present", "int:signs_required", "day:audited_on", "text:audit_ref"),
    ("booked", "reviewed", "closed"),
)

BARBED_WIRE_CHECK = declarations.site_chain(
    "ops",
    "barbed_wire_check",
    ("int:spans_checked", "int:spans_broken", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

ENTITIES = (
    FENCE_LINE_INSPECTION,
    MESH_REPAIR_BATCH,
    POST_REPLACEMENT_RECORD,
    SIGNAGE_AUDIT_RECORD,
    BARBED_WIRE_CHECK,
)
