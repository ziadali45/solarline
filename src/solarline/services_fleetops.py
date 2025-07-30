"""
Fleet operations workflows: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def pass_vehicle_inspection(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a vehicle inspection to passed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "vehicle_inspection",
        record_id,
        "inspected",
        "passed",
        lambda row: int(row["defect_count"]) > 0,
        "vehicle_defects_open",
        "vehicle passed with open defects",
    )


def post_fuel_log(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fuel log to posted when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "fuel_log",
        record_id,
        "checked",
        "posted",
        lambda row: int(row["litres_x10"]) <= 0 or int(row["cost_cents"]) <= 0,
        "fuel_log_empty",
        "fuel log states no fuel or no cost",
    )


def complete_licence_check(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a driver licence check to checked when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "driver_licence_check",
        record_id,
        "due",
        "checked",
        lambda row: str(row["expires_on"]) <= str(row["checked_on"]) or int(row["points"]) >= 12,
        "licence_invalid",
        "licence expired at check or points at disqualification",
    )


def close_vehicle_service(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a vehicle service record to closed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "vehicle_service_record",
        record_id,
        "serviced",
        "closed",
        lambda row: str(row["next_due_on"]) <= str(row["serviced_on"]),
        "service_dates_unordered",
        "next service due before this service",
    )
