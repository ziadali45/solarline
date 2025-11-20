"""
Grid operations workflows: Outage notices, switching orders, protection settings and
metering points keep the network operator relationship exact.
"""

from __future__ import annotations

from solarline import workflow

acknowledge_outage = workflow.gate(
    "ops.manage",
    "outage_notice",
    "received",
    "acknowledged",
    lambda row: int(row["notice_days"]) < int(row["minimum_notice_days"]),
    "outage_notice_short",
    "outage acknowledged inside minimum notice",
)

approve_switching_order = workflow.gate(
    "engineering.manage",
    "switching_order",
    "draft",
    "approved",
    lambda row: int(row["checked_steps"]) < int(row["steps"]),
    "switching_steps_unchecked",
    "switching order approved with unchecked steps",
)

apply_protection_setting = workflow.gate(
    "engineering.manage",
    "protection_setting",
    "proposed",
    "applied",
    lambda row: int(row["pickup_a"]) > int(row["rating_a"]),
    "protection_pickup_over_rating",
    "pickup setting exceeds equipment rating",
)

register_metering_point = workflow.gate(
    "finance.manage",
    "metering_point",
    "pending",
    "registered",
    lambda row: int(row["export_kw"]) > int(row["capacity_kw"]),
    "metering_export_over_capacity",
    "export exceeds metering point capacity",
)
