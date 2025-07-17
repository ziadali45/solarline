"""
Fleet operations workflows: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def pass_vehicle_inspection(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a vehicle inspection to passed when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "vehicle_inspection", record_id, "inspected", "vehicle_inspection_not_inspected"
        )
        if int(row["defect_count"]) > 0:
            raise errors.RefusalError("vehicle_defects_open", "vehicle passed with open defects")
        return engine.transition("vehicle_inspection", record_id, "passed", actor)


def post_fuel_log(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fuel log to posted when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "fuel_log", record_id, "checked", "fuel_log_not_checked"
        )
        if int(row["litres_x10"]) <= 0 or int(row["cost_cents"]) <= 0:
            raise errors.RefusalError("fuel_log_empty", "fuel log states no fuel or no cost")
        return engine.transition("fuel_log", record_id, "posted", actor)


def complete_licence_check(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a driver licence check to checked when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "driver_licence_check", record_id, "due", "driver_licence_check_not_due"
        )
        if str(row["expires_on"]) <= str(row["checked_on"]) or int(row["points"]) >= 12:
            raise errors.RefusalError(
                "licence_invalid", "licence expired at check or points at disqualification"
            )
        return engine.transition("driver_licence_check", record_id, "checked", actor)


def close_vehicle_service(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a vehicle service record to closed when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "vehicle_service_record",
            record_id,
            "serviced",
            "vehicle_service_record_not_serviced",
        )
        if str(row["next_due_on"]) <= str(row["serviced_on"]):
            raise errors.RefusalError(
                "service_dates_unordered", "next service due before this service"
            )
        return engine.transition("vehicle_service_record", record_id, "closed", actor)
