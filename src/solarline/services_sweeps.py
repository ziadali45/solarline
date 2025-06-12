"""Scheduled sweeps: stale leads, overdue work, expiry and ageing.

Each sweep is idempotent: re-running it on the same date changes
nothing twice, because transitions move records out of the swept
state and generated tasks carry deterministic ids that are skipped
when they already exist.  Counts report what this run changed.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from solarline import engine, validation, workflow

Sweep = dict[str, Any]


def _open_task(engine: engine.Engine, task_id: str, title: str, due_on: str, actor: str) -> bool:
    if engine.store.fetch("task", task_id) is not None:
        return False
    engine.create(
        "task",
        task_id,
        {"title": title, "due_on": due_on, "priority": "high"},
        actor,
    )
    return True


def nurture_stale_leads(engine: engine.Engine, as_of: str, stale_days: int, actor: str) -> Sweep:
    """Move untouched new leads whose next action is long overdue."""
    validation.require_non_negative("stale_days", stale_days)
    day = validation.parse_date("as_of", as_of)
    cutoff = (date.fromisoformat(day) - timedelta(days=stale_days)).isoformat()
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        stale = engine.store.query(
            "SELECT id FROM lead WHERE state = 'new' AND next_action_on < ? "
            "ORDER BY next_action_on, id",
            (cutoff,),
        )
        for row in stale:
            engine.transition("lead", str(row["id"]), "nurture", actor)
    return {"as_of": day, "cutoff": cutoff, "nurtured": len(stale)}


def escalate_overdue_activities(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Open one escalation task per overdue planned sales activity."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        overdue = engine.store.query(
            "SELECT id, kind, owner_id, due_on FROM sales_activity "
            "WHERE state = 'planned' AND due_on < ? ORDER BY due_on, id",
            (day,),
        )
        opened = 0
        for row in overdue:
            title = (
                f"Overdue {row['kind']} activity {row['id']} "
                f"for {row['owner_id']} due {row['due_on']}"
            )
            if _open_task(engine, f"esc-{row['id']}", title, day, actor):
                opened += 1
    return {"as_of": day, "overdue": len(overdue), "tasks_opened": opened}


def expire_tariff_plans(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Expire active tariff plans past their validity end."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        lapsed = engine.store.query(
            "SELECT id FROM tariff_plan WHERE state = 'active' "
            "AND valid_until < ? ORDER BY valid_until, id",
            (day,),
        )
        for row in lapsed:
            engine.transition("tariff_plan", str(row["id"]), "expired", actor)
    return {"as_of": day, "expired": len(lapsed)}


def flag_components_past_life(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Open replacement tasks for live components past expected life."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        aged = engine.store.query(
            "SELECT id, asset_id, kind FROM asset_component "
            "WHERE state IN ('in_service', 'degraded') "
            "AND date(installed_on, '+' || expected_life_days || ' days') < ? "
            "ORDER BY installed_on, id",
            (day,),
        )
        opened = 0
        for row in aged:
            title = f"Component {row['id']} ({row['kind']}) on {row['asset_id']} past expected life"
            if _open_task(engine, f"life-{row['id']}", title, day, actor):
                opened += 1
    return {"as_of": day, "past_life": len(aged), "tasks_opened": opened}


def overdue_member_bills(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Move issued member bills past their due day to overdue.

    Idempotent because the sweep selects only issued bills; a second
    run on the same date finds the bills already overdue.
    """
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        late = engine.store.query(
            "SELECT id FROM member_bill WHERE state = 'issued' AND due_on < ? ORDER BY due_on, id",
            (day,),
        )
        for row in late:
            engine.transition("member_bill", str(row["id"]), "overdue", actor)
    return {"as_of": day, "overdue": len(late)}


def expire_charging_tariffs(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Expire active charging tariffs past their validity end."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        lapsed = engine.store.query(
            "SELECT id FROM charging_tariff WHERE state = 'active' "
            "AND valid_until < ? ORDER BY valid_until, id",
            (day,),
        )
        for row in lapsed:
            engine.transition("charging_tariff", str(row["id"]), "expired", actor)
    return {"as_of": day, "expired": len(lapsed)}


def flag_stale_open_sessions(engine: engine.Engine, as_of: str, actor: str) -> Sweep:
    """Open one task per charging session left open before the date.

    A session still open from an earlier day is either a driver who
    never finished or a point that never reported; either way it is
    named work, with a deterministic task id per session.
    """
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        stale = engine.store.query(
            "SELECT id, charge_point_id, started_on FROM charging_session "
            "WHERE state = 'open' AND started_on < ? ORDER BY started_on, id",
            (day,),
        )
        opened = 0
        for row in stale:
            title = (
                f"Session {row['id']} on {row['charge_point_id']} open since {row['started_on']}"
            )
            if _open_task(engine, f"stale-{row['id']}", title, day, actor):
                opened += 1
    return {"as_of": day, "stale": len(stale), "tasks_opened": opened}
