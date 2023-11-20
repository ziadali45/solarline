"""Battery dispatch execution against an active schedule.

Execution refuses events that breach the schedule reserve floor,
exceed the daily cycle budget or run outside the validity window;
the executed event and its audit land in one transaction.
"""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.store import Row
from solarline.validation import format_cents, parse_date


def execute_dispatch(
    engine: Engine,
    schedule_id: str,
    event_id: str,
    event_on: str,
    direction: str,
    energy_wh: int,
    peak_power_w: int,
    starting_soc_bp: int,
    ending_soc_bp: int,
    revenue_cents: int,
    trigger: str,
    actor: str,
) -> Row:
    """Record an executed dispatch event, enforcing schedule limits."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    day = parse_date("event_on", event_on)
    with engine.store.transaction():
        schedule = engine.store.fetch("dispatch_schedule", schedule_id)
        if schedule is None:
            raise not_found("dispatch_schedule", schedule_id)
        if schedule["state"] != "active":
            raise RefusalError(
                "schedule_not_active", f"schedule {schedule_id} is {schedule['state']}"
            )
        if not str(schedule["valid_from"]) <= day <= str(schedule["valid_until"]):
            raise RefusalError(
                "event_outside_validity",
                f"{day} outside {schedule['valid_from']}..{schedule['valid_until']}",
            )
        if direction == "discharge" and ending_soc_bp < int(schedule["reserve_floor_bp"]):
            raise RefusalError(
                "reserve_floor_breach",
                f"ending SoC {ending_soc_bp}bp below reserve floor "
                f"{schedule['reserve_floor_bp']}bp",
            )
        todays = engine.store.aggregate(
            "SELECT COUNT(*) AS n FROM dispatch_event "
            "WHERE schedule_id = ? AND event_on = ? AND state = 'executed' "
            "AND direction = 'discharge'",
            (schedule_id, day),
        )
        if direction == "discharge" and int(todays.get("n") or 0) >= int(
            schedule["max_cycles_per_day"]
        ):
            raise RefusalError(
                "cycle_budget_exhausted",
                f"daily discharge budget {schedule['max_cycles_per_day']} reached",
            )
        engine.create(
            "dispatch_event",
            event_id,
            {
                "schedule_id": schedule_id,
                "event_on": day,
                "direction": direction,
                "energy_wh": str(energy_wh),
                "peak_power_w": str(peak_power_w),
                "starting_soc_bp": str(starting_soc_bp),
                "ending_soc_bp": str(ending_soc_bp),
                "revenue_cents": format_cents(revenue_cents),
                "trigger": trigger,
            },
            actor,
        )
        return engine.transition("dispatch_event", event_id, "executed", actor)


def suspend_schedule(engine: Engine, schedule_id: str, actor: str) -> Row:
    """Suspend an active schedule; planned events stay planned."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        schedule = engine.store.fetch("dispatch_schedule", schedule_id)
        if schedule is None:
            raise not_found("dispatch_schedule", schedule_id)
        if schedule["state"] != "active":
            raise RefusalError(
                "schedule_not_active", f"schedule {schedule_id} is {schedule['state']}"
            )
        return engine.transition("dispatch_schedule", schedule_id, "suspended", actor)
