"""
Access operations: Track repairs, gate maintenance and bridge inspections keep access
safe.
"""

from __future__ import annotations

from solarline import declarations

TRACK_REPAIR_RECORD = declarations.site_chain(
    "ops",
    "track_repair_record",
    ("int:metres_repaired", "int:metres_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

GATE_MAINTENANCE_RECORD = declarations.site_chain(
    "ops",
    "gate_maintenance_record",
    ("int:gates_serviced", "int:gates_due", "day:due_on", "text:contractor"),
    ("scheduled", "completed", "closed"),
)

BRIDGE_INSPECTION_RECORD = declarations.site_chain(
    "engineering",
    "bridge_inspection_record",
    ("int:bridges_checked", "int:bridges_failed", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

WAYFINDING_SIGN_AUDIT = declarations.site_chain(
    "ops",
    "wayfinding_sign_audit",
    ("int:signs_checked", "int:signs_missing", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

WINTER_GRITTING_ROUND = declarations.site_chain(
    "ops",
    "winter_gritting_round",
    ("int:routes_gritted", "int:routes_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    TRACK_REPAIR_RECORD,
    GATE_MAINTENANCE_RECORD,
    BRIDGE_INSPECTION_RECORD,
    WAYFINDING_SIGN_AUDIT,
    WINTER_GRITTING_ROUND,
)
