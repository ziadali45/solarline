"""Domain services: multi-record operations in one transaction.

These compose the engine's single-record path into the workflows a
contractor actually runs. Each service is one transaction boundary;
a failure anywhere leaves no partial workflow behind.
"""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.reliability_math import next_due_date
from solarline.store import Row


def accept_quote_to_project(
    engine: Engine,
    quote_id: str,
    project_id: str,
    manager_id: str,
    planned_start: str,
    planned_finish: str,
    actor: str,
) -> Row:
    """Accept a sent quote and open its installation project atomically."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        quote = engine.store.fetch("quote", quote_id)
        if quote is None:
            raise not_found("quote", quote_id)
        if quote["state"] != "sent":
            raise RefusalError("quote_not_sent", f"quote {quote_id} is {quote['state']}, not sent")
        engine.transition("quote", quote_id, "accepted", actor)
        project = engine.create(
            "project",
            project_id,
            {
                "site_id": str(quote["site_id"]),
                "quote_id": quote_id,
                "manager_id": manager_id,
                "capacity_w": str(quote["capacity_w"]),
                "planned_start": planned_start,
                "planned_finish": planned_finish,
                "budget_cents": f"{int(quote['total_cents']) / 100:.2f}",
                "progress_bp": "0",
            },
            actor,
        )
    return project


def generate_milestones(
    engine: Engine,
    project_id: str,
    shares: list[tuple[str, int, str, str]],
    actor: str,
) -> list[Row]:
    """Create payment milestones whose shares sum to exactly 100 percent.

    ``shares`` is (label, share_bp, due_on, trigger) per milestone.
    Amounts derive from the project budget with the final milestone
    absorbing truncation so the sum equals the budget exactly.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    total_share = sum(share for _, share, _, _ in shares)
    if total_share != 10000:
        raise RefusalError(
            "milestone_shares_exceed",
            f"shares sum to {total_share} bp, must be exactly 10000",
        )
    created: list[Row] = []
    with engine.store.transaction():
        project = engine.store.fetch("project", project_id)
        if project is None:
            raise not_found("project", project_id)
        budget = int(project["budget_cents"])
        allocated = 0
        for index, (label, share, due_on, trigger) in enumerate(shares):
            if index == len(shares) - 1:
                amount = budget - allocated
            else:
                amount = budget * share // 10000
                allocated += amount
            created.append(
                engine.create(
                    "milestone",
                    f"{project_id}-ms{index + 1}",
                    {
                        "project_id": project_id,
                        "label": label,
                        "share_bp": str(share),
                        "amount_cents": f"{amount / 100:.2f}",
                        "due_on": due_on,
                        "trigger": trigger,
                    },
                    actor,
                )
            )
    return created


def schedule_maintenance_visits(engine: Engine, plan_id: str, count: int, actor: str) -> list[Row]:
    """Book the next ``count`` visits from a plan's interval and due date."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    if count < 1 or count > 24:
        raise RefusalError("bad_value", "count must be between 1 and 24")
    created: list[Row] = []
    with engine.store.transaction():
        plan = engine.store.fetch("maintenance_plan", plan_id)
        if plan is None:
            raise not_found("maintenance_plan", plan_id)
        if plan["state"] != "active":
            raise RefusalError("plan_not_active", f"plan {plan_id} is {plan['state']}")
        due = str(plan["next_due_on"])
        for index in range(count):
            created.append(
                engine.create(
                    "maintenance_visit",
                    f"{plan_id}-v{index + 1}-{due}",
                    {"plan_id": plan_id, "scheduled_on": due},
                    actor,
                )
            )
            due = next_due_date(due, int(plan["interval_days"]))
        engine.update("maintenance_plan", plan_id, {"next_due_on": due}, actor)
    return created


def raise_fault_from_alert(
    engine: Engine, alert_id: str, ticket_id: str, due_on: str, actor: str
) -> Row:
    """Escalate a monitoring alert into a fault ticket, linked both ways."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        alert = engine.store.fetch("monitoring_alert", alert_id)
        if alert is None:
            raise not_found("monitoring_alert", alert_id)
        if alert["state"] == "cleared":
            raise RefusalError("alert_cleared", f"alert {alert_id} already cleared")
        category = {
            "offline": "monitoring",
            "underperformance": "panel",
            "overtemperature": "inverter",
            "grid_fault": "wiring",
        }[str(alert["kind"])]
        ticket = engine.create(
            "fault_ticket",
            ticket_id,
            {
                "site_id": str(alert["site_id"]),
                "category": category,
                "severity": "major",
                "summary": f"Alert {alert_id}: {alert['kind']}",
                "reported_on": str(alert["raised_on"]),
                "due_on": due_on,
                "lost_yield_wh": str(alert["lost_yield_wh"]),
            },
            actor,
        )
        engine.update("monitoring_alert", alert_id, {"fault_ticket_id": ticket_id}, actor)
        if alert["state"] == "raised":
            engine.transition("monitoring_alert", alert_id, "acknowledged", actor)
    return ticket
