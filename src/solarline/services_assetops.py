"""
Asset operations workflows: Insurance valuations, spares audits, tool calibrations and
vehicle replacements keep the asset base proven.
"""

from __future__ import annotations

from solarline import workflow

agree_insurance_valuation = workflow.gate(
    "finance.manage",
    "insurance_valuation",
    "draft",
    "agreed",
    lambda row: int(row["insured_cents"]) < int(row["value_cents"]),
    "under_insured",
    "insured sum below valuation",
)

close_spares_audit = workflow.gate(
    "ops.manage",
    "spares_audit",
    "counted",
    "closed",
    lambda row: int(row["lines_counted"]) < int(row["lines_expected"]),
    "spares_count_short",
    "counted lines below expected",
)

complete_tool_calibration = workflow.gate(
    "ops.manage",
    "tool_calibration",
    "booked",
    "calibrated",
    lambda row: int(row["error_bp"]) > int(row["limit_bp"]),
    "tool_error_over_limit",
    "calibration error above limit",
)

approve_vehicle_replacement = workflow.gate(
    "commercial.manage",
    "vehicle_replacement",
    "proposed",
    "approved",
    lambda row: int(row["mileage_km"]) < int(row["threshold_km"]),
    "replacement_too_early",
    "vehicle replaced before mileage threshold",
)
