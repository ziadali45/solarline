"""
Module operations workflows: Soiling losses, hot-spot scans, connector checks and string
balancing keep module yield honest.
"""

from __future__ import annotations

from solarline import workflow

close_soiling_measurement = workflow.gate(
    "ops.manage",
    "soiling_measurement",
    "assessed",
    "closed",
    lambda row: row["action"] == "monitor" and int(row["loss_bp"]) > int(row["clean_threshold_bp"]),
    "soiling_action_mismatch",
    "monitor action above cleaning threshold",
)

close_hotspot_scan = workflow.gate(
    "engineering.manage",
    "hotspot_scan",
    "scanned",
    "closed",
    lambda row: int(row["replaced"]) < int(row["hotspots"]),
    "hotspots_unreplaced",
    "scan closed with hot-spot modules unreplaced",
)

close_connector_inspection = workflow.gate(
    "ops.manage",
    "connector_inspection",
    "inspected",
    "closed",
    lambda row: int(row["remade"]) < int(row["failed"]),
    "connectors_unremade",
    "inspection closed with failed connectors unremade",
)

accept_string_balance = workflow.gate(
    "engineering.manage",
    "string_balance_test",
    "tested",
    "accepted",
    lambda row: int(row["spread_bp"]) > int(row["limit_bp"]),
    "string_spread_over_limit",
    "string current spread over stated limit",
)
