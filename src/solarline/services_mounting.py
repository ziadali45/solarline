"""
Mounting hardware workflows: Rails, clamps, ballast and tracker drives hold modules at
design tilt through design wind.
"""

from __future__ import annotations

from solarline import workflow

inspect_mounting_rail = workflow.gate(
    "engineering.manage",
    "mounting_rail",
    "installed",
    "inspected",
    lambda row: int(row["span_mm"]) > int(row["max_span_mm"]),
    "rail_span_over",
    "rail span exceeds stated maximum",
)

verify_clamp_torque = workflow.gate(
    "engineering.manage",
    "clamp_record",
    "torqued",
    "verified",
    lambda row: int(row["torque_nm_x10"]) < int(row["required_torque_nm_x10"]),
    "clamp_torque_low",
    "clamp torque below required value",
)

accept_ballast = workflow.gate(
    "engineering.manage",
    "ballast_block",
    "checked",
    "accepted",
    lambda row: int(row["mass_kg"]) < int(row["required_mass_kg"]),
    "ballast_light",
    "ballast mass below required mass",
)

activate_tracker_drive = workflow.gate(
    "engineering.manage",
    "tracker_drive",
    "commissioned",
    "active",
    lambda row: (
        int(row["rows_driven"]) > int(row["rated_rows"])
        or int(row["backlash_deg_x10"]) > int(row["limit_deg_x10"])
    ),
    "tracker_drive_overloaded",
    "rows over rating or backlash over limit",
)
