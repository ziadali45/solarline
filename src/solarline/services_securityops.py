"""
Site security operations workflows: CCTV checks, alarm tests and patrol rounds keep
sites watched.
"""

from __future__ import annotations

from solarline import workflow

verify_cctv_camera_check = workflow.field_gate(
    "ops.manage cctv_camera_check planned verified cameras_working < "
    "cameras_total cameras_offline|cameras working below cameras total"
)

pass_intruder_alarm_test = workflow.field_gate(
    "ops.manage intruder_alarm_test scheduled passed zones_failed > zones_tested "
    "alarm_zones_failed_over|failed alarm zones above zones tested"
)

complete_patrol_round_record = workflow.field_gate(
    "ops.manage patrol_round_record scheduled completed checkpoints_visited < "
    "checkpoints_total patrol_round_short|checkpoints visited below checkpoints "
    "total"
)

complete_gate_motor_service = workflow.field_gate(
    "ops.manage gate_motor_service open completed gates_serviced < gates_due "
    "gate_service_short|gates serviced below gates due"
)

review_security_lighting_audit = workflow.field_gate(
    "engineering.manage security_lighting_audit booked reviewed lights_working < "
    "lights_total security_lights_out|security lights working below lights total"
)
