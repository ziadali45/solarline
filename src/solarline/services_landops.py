"""
Land operations workflows: Access tracks, drainage ditches, fencing and grazing keep the
leased land workable and the landlord relationship intact.
"""

from __future__ import annotations

from solarline import workflow

close_track_inspection = workflow.gate(
    "ops.manage",
    "access_track_inspection",
    "inspected",
    "closed",
    lambda row: row["verdict"] == "pass" and int(row["rut_depth_mm"]) > int(row["limit_mm"]),
    "track_verdict_mismatch",
    "pass verdict with ruts over the stated limit",
)

verify_ditch_clearance = workflow.gate(
    "ops.manage",
    "drainage_ditch_clearance",
    "cleared",
    "verified",
    lambda row: int(row["length_m"]) < int(row["planned_m"]),
    "ditch_clearance_short",
    "cleared length below planned length",
)

close_fence_inspection = workflow.gate(
    "ops.manage",
    "fence_inspection",
    "inspected",
    "closed",
    lambda row: row["condition"] == "intact" and int(row["breaches"]) > 0,
    "fence_condition_mismatch",
    "intact condition with breaches recorded",
)

activate_grazing = workflow.gate(
    "commercial.manage",
    "grazing_agreement",
    "draft",
    "active",
    lambda row: int(row["sheep_count"]) > int(row["max_sheep"]),
    "grazing_over_stocked",
    "sheep count exceeds agreement maximum",
)
