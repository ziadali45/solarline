"""
Fleet operations workflows: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed.
"""

from __future__ import annotations

from solarline import workflow

pass_vehicle_inspection = workflow.gate(
    "ops.manage",
    "vehicle_inspection",
    "inspected",
    "passed",
    lambda row: int(row["defect_count"]) > 0,
    "vehicle_defects_open",
    "vehicle passed with open defects",
)

post_fuel_log = workflow.gate(
    "ops.manage",
    "fuel_log",
    "checked",
    "posted",
    lambda row: int(row["litres_x10"]) <= 0 or int(row["cost_cents"]) <= 0,
    "fuel_log_empty",
    "fuel log states no fuel or no cost",
)

complete_licence_check = workflow.gate(
    "ops.manage",
    "driver_licence_check",
    "due",
    "checked",
    lambda row: str(row["expires_on"]) <= str(row["checked_on"]) or int(row["points"]) >= 12,
    "licence_invalid",
    "licence expired at check or points at disqualification",
)

close_vehicle_service = workflow.gate(
    "ops.manage",
    "vehicle_service_record",
    "serviced",
    "closed",
    lambda row: str(row["next_due_on"]) <= str(row["serviced_on"]),
    "service_dates_unordered",
    "next service due before this service",
)
