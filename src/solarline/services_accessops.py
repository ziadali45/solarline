"""
Access operations workflows: Track repairs, gate maintenance and bridge inspections keep
access safe.
"""

from __future__ import annotations

from solarline import workflow

complete_track_repair_record = workflow.field_gate(
    "ops.manage track_repair_record scheduled completed metres_repaired < "
    "metres_due track_repair_short|metres repaired below metres due"
)

complete_gate_maintenance_record = workflow.field_gate(
    "ops.manage gate_maintenance_record scheduled completed gates_serviced < "
    "gates_due gate_maintenance_short|gates serviced below gates due"
)

pass_bridge_inspection_record = workflow.field_gate(
    "engineering.manage bridge_inspection_record planned passed bridges_failed > "
    "bridges_checked bridge_failures_over|failed bridges above bridges checked"
)

review_wayfinding_sign_audit = workflow.field_gate(
    "ops.manage wayfinding_sign_audit booked reviewed signs_missing > "
    "signs_checked missing_signs_over|missing signs above signs checked"
)

complete_winter_gritting_round = workflow.field_gate(
    "ops.manage winter_gritting_round scheduled completed routes_gritted < "
    "routes_due gritting_round_short|routes gritted below routes due"
)
