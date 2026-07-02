"""
Site security operations: CCTV checks, alarm tests and patrol rounds keep sites watched.
"""

from __future__ import annotations

from solarline import declarations

CCTV_CAMERA_CHECK = declarations.site_chain(
    "ops",
    "cctv_camera_check",
    ("int:cameras_working", "int:cameras_total", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

INTRUDER_ALARM_TEST = declarations.site_chain(
    "ops",
    "intruder_alarm_test",
    ("int:zones_tested", "int:zones_failed", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

PATROL_ROUND_RECORD = declarations.site_chain(
    "ops",
    "patrol_round_record",
    ("int:checkpoints_visited", "int:checkpoints_total", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

GATE_MOTOR_SERVICE = declarations.site_chain(
    "ops",
    "gate_motor_service",
    ("int:gates_serviced", "int:gates_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

SECURITY_LIGHTING_AUDIT = declarations.site_chain(
    "engineering",
    "security_lighting_audit",
    ("int:lights_working", "int:lights_total", "day:audited_on", "text:audit_ref"),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    CCTV_CAMERA_CHECK,
    INTRUDER_ALARM_TEST,
    PATROL_ROUND_RECORD,
    GATE_MOTOR_SERVICE,
    SECURITY_LIGHTING_AUDIT,
)
