"""Domain services: multi-record operations in one transaction.

These compose the engine's single-record path into the workflows a
contractor actually runs. Each service is one transaction boundary;
a failure anywhere leaves no partial workflow behind.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation
from solarline.electrical_math import cold_voc_mv, dc_ac_ratio_bp
from solarline.finance_math import quote_total_cents
from solarline.reliability_math import next_due_date
from solarline.yield_math import performance_ratio_bp


def accept_quote_to_project(
    engine: engine.Engine,
    quote_id: str,
    project_id: str,
    manager_id: str,
    planned_start: str,
    planned_finish: str,
    actor: str,
) -> store.Row:
    """Accept a sent quote and open its installation project atomically."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        quote = engine.store.fetch_required("quote", quote_id)
        if quote["state"] != "sent":
            raise errors.RefusalError(
                "quote_not_sent", f"quote {quote_id} is {quote['state']}, not sent"
            )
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
                "budget_cents": validation.format_cents(int(quote["total_cents"])),
                "progress_bp": "0",
            },
            actor,
        )
    return project


def generate_milestones(
    engine: engine.Engine,
    project_id: str,
    shares: list[tuple[str, int, str, str]],
    actor: str,
) -> list[store.Row]:
    """Create payment milestones whose shares sum to exactly 100 percent.

    ``shares`` is (label, share_bp, due_on, trigger) per milestone.
    Amounts derive from the project budget with the final milestone
    absorbing truncation so the sum equals the budget exactly.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    total_share = sum(share for _, share, _, _ in shares)
    if total_share != 10000:
        raise errors.RefusalError(
            "milestone_shares_exceed",
            f"shares sum to {total_share} bp, must be exactly 10000",
        )
    created: list[store.Row] = []
    with engine.store.transaction():
        project = engine.store.fetch_required("project", project_id)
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
                        "amount_cents": validation.format_cents(amount),
                        "due_on": due_on,
                        "trigger": trigger,
                    },
                    actor,
                )
            )
    return created


def schedule_maintenance_visits(
    engine: engine.Engine, plan_id: str, count: int, actor: str
) -> list[store.Row]:
    """Book the next ``count`` visits from a plan's interval and due date."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    if count < 1 or count > 24:
        raise errors.RefusalError("bad_value", "count must be between 1 and 24")
    created: list[store.Row] = []
    with engine.store.transaction():
        plan = engine.store.fetch_required("maintenance_plan", plan_id)
        if plan["state"] != "active":
            raise errors.RefusalError("plan_not_active", f"plan {plan_id} is {plan['state']}")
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
    engine: engine.Engine, alert_id: str, ticket_id: str, due_on: str, actor: str
) -> store.Row:
    """Escalate a monitoring alert into a fault ticket, linked both ways."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        alert = engine.store.fetch_required("monitoring_alert", alert_id)
        if alert["state"] == "cleared":
            raise errors.RefusalError("alert_cleared", f"alert {alert_id} already cleared")
        category = {
            "offline": "monitoring",
            "underperformance": "panel",
            "overtemperature": "inverter",
            "grid_fault": "wiring",
        }.get(str(alert["kind"]))
        if category is None:
            raise errors.RefusalError(
                "alert_kind_unknown", f"no fault category for {alert['kind']}"
            )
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


def check_string_layout(engine: engine.Engine, layout_id: str, actor: str) -> store.Row:
    """Verify a string layout against cold Voc and inverter limits.

    The layout moves draft -> checked only when cold open-circuit
    voltage stays under the inverter maximum and the DC/AC ratio is
    within the stated oversizing bound; otherwise it is refused with
    the figures, never silently adjusted.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    with engine.store.transaction():
        layout = engine.store.fetch_required("string_layout", layout_id)
        panel = engine.store.fetch("panel_model", str(layout["panel_model_id"]))
        inverter = engine.store.fetch("inverter_model", str(layout["inverter_model_id"]))
        if panel is None or inverter is None:
            raise errors.not_found("equipment", layout_id)
        cold_mv = cold_voc_mv(
            int(layout["string_voc_mv"]),
            engine.config.cold_voc_bp_per_degree_c,
            engine.config.cold_voc_reference_degree_c,
        )
        limit_mv = int(inverter["max_dc_v"]) * 1000
        if cold_mv > limit_mv:
            raise errors.RefusalError(
                "string_overvoltage",
                f"cold Voc {cold_mv} mV exceeds inverter limit {limit_mv} mV",
            )
        ratio = dc_ac_ratio_bp(int(layout["array_w"]), int(inverter["rated_w"]))
        if ratio > engine.config.dc_ac_ratio_limit_bp:
            raise errors.RefusalError(
                "dc_ac_ratio_excessive",
                f"DC/AC ratio {ratio} bp exceeds {engine.config.dc_ac_ratio_limit_bp} bp bound",
            )
        checked = engine.transition("string_layout", layout_id, "checked", actor)
    return checked


def invoice_milestone(
    engine: engine.Engine,
    milestone_id: str,
    invoice_id: str,
    number: str,
    tax_bp: int,
    issued_on: str,
    due_on: str,
    actor: str,
) -> store.Row:
    """Raise an invoice for a reached milestone and mark it invoiced."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        milestone = engine.store.fetch_required("milestone", milestone_id)
        if milestone["state"] != "reached":
            raise errors.RefusalError(
                "milestone_not_reached",
                f"milestone {milestone_id} is {milestone['state']}",
            )
        project = engine.store.fetch("project", str(milestone["project_id"]))
        site = engine.store.fetch("site", str(project["site_id"])) if project is not None else None
        if project is None or site is None:
            raise errors.not_found("project", str(milestone["project_id"]))
        subtotal = int(milestone["amount_cents"])
        total = quote_total_cents(subtotal, 0, tax_bp)
        invoice = engine.create(
            "invoice",
            invoice_id,
            {
                "customer_id": str(site["customer_id"]),
                "milestone_id": milestone_id,
                "number": number,
                "subtotal_cents": validation.format_cents(subtotal),
                "tax_bp": str(tax_bp),
                "total_cents": validation.format_cents(total),
                "issued_on": issued_on,
                "due_on": due_on,
            },
            actor,
        )
        engine.transition("invoice", invoice_id, "issued", actor)
        engine.transition("milestone", milestone_id, "invoiced", actor)
    return invoice


def record_payment(
    engine: engine.Engine,
    invoice_id: str,
    payment_id: str,
    amount_cents: int,
    received_on: str,
    method: str,
    actor: str,
) -> store.Row:
    """Record a cleared payment and settle the invoice state from cover."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        invoice = engine.store.fetch_required("invoice", invoice_id)
        if invoice["state"] not in ("issued", "part_paid", "overdue"):
            raise errors.RefusalError(
                "invoice_not_open", f"invoice {invoice_id} is {invoice['state']}"
            )
        payment = engine.create(
            "payment",
            payment_id,
            {
                "invoice_id": invoice_id,
                "amount_cents": validation.format_cents(amount_cents),
                "received_on": received_on,
                "method": method,
            },
            actor,
        )
        engine.transition("payment", payment_id, "cleared", actor)
        paid = engine.store.aggregate(
            "SELECT COALESCE(SUM(amount_cents), 0) AS paid FROM payment "
            "WHERE invoice_id = ? AND state = 'cleared'",
            (invoice_id,),
        )
        covered = int(paid.get("paid") or 0)
        if covered >= int(invoice["total_cents"]):
            engine.transition("invoice", invoice_id, "paid", actor)
            milestone_id = invoice.get("milestone_id")
            if milestone_id:
                milestone = engine.store.fetch("milestone", str(milestone_id))
                if milestone is not None and milestone["state"] == "invoiced":
                    engine.transition("milestone", str(milestone_id), "paid", actor)
        elif invoice["state"] == "issued":
            engine.transition("invoice", invoice_id, "part_paid", actor)
    return payment


def assess_performance(
    engine: engine.Engine, site_id: str, as_of: str, threshold_bp: int, actor: str
) -> dict[str, object]:
    """Compare generation with the issued estimate; alert if below threshold.

    Returns the figures either way. An alert is raised only when an
    estimate exists and performance is under the stated threshold, so
    unknown performance never masquerades as a fault.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    if not 0 <= threshold_bp <= 10000:
        raise errors.RefusalError("bad_value", "threshold_bp out of range")
    with engine.store.transaction():
        engine.store.fetch_required("site", site_id)
        generation = engine.store.aggregate(
            "SELECT COALESCE(SUM(energy_wh), 0) AS wh FROM meter_reading "
            "WHERE site_id = ? AND channel = 'generation' "
            "AND state IN ('recorded', 'verified')",
            (site_id,),
        )
        estimate = engine.store.query_one(
            "SELECT annual_yield_wh FROM yield_estimate WHERE site_id = ? "
            "AND state IN ('issued', 'accepted') "
            "ORDER BY created_at DESC LIMIT 1",
            (site_id,),
        )
        actual = int(generation.get("wh") or 0)
        if estimate is None:
            return {
                "site_id": site_id,
                "generation_wh": actual,
                "expected_wh": None,
                "performance_ratio_bp": None,
                "alert_raised": False,
            }
        expected = int(estimate["annual_yield_wh"])
        ratio = performance_ratio_bp(actual, expected)
        alert_raised = False
        if ratio < threshold_bp:
            alert_id = f"perf-{site_id}-{as_of}"
            if engine.store.fetch("monitoring_alert", alert_id) is None:
                engine.create(
                    "monitoring_alert",
                    alert_id,
                    {
                        "site_id": site_id,
                        "kind": "underperformance",
                        "raised_on": as_of,
                        "lost_yield_wh": str(max(0, expected - actual)),
                    },
                    actor,
                )
                alert_raised = True
        return {
            "site_id": site_id,
            "generation_wh": actual,
            "expected_wh": expected,
            "performance_ratio_bp": ratio,
            "alert_raised": alert_raised,
        }


def overdue_invoices(engine: engine.Engine, as_of: str, actor: str) -> list[store.Row]:
    """Move issued/part-paid invoices past due date to overdue, audited."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    moved: list[store.Row] = []
    with engine.store.transaction():
        rows = engine.store.query(
            "SELECT id FROM invoice WHERE state IN ('issued', 'part_paid') "
            "AND due_on < ? ORDER BY id",
            (as_of,),
        )
        for row in rows:
            moved.append(engine.transition("invoice", str(row["id"]), "overdue", actor))
    return moved


def expire_warranties(engine: engine.Engine, as_of: str, actor: str) -> list[store.Row]:
    """Expire active warranties and approved permits past their dates."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    moved: list[store.Row] = []
    with engine.store.transaction():
        warranties = engine.store.query(
            "SELECT id FROM warranty WHERE state = 'active' AND expires_on < ?",
            (as_of,),
        )
        for row in warranties:
            moved.append(engine.transition("warranty", str(row["id"]), "expired", actor))
        permits = engine.store.query(
            "SELECT id FROM permit WHERE state = 'approved' "
            "AND expires_on IS NOT NULL AND expires_on < ?",
            (as_of,),
        )
        for row in permits:
            moved.append(engine.transition("permit", str(row["id"]), "expired", actor))
    return moved
