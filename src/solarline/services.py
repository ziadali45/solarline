"""Domain services: multi-record operations in one transaction.

These compose the engine's single-record path into the workflows a
contractor actually runs. Each service is one transaction boundary;
a failure anywhere leaves no partial workflow behind.
"""

from __future__ import annotations

from solarline import audit, permissions
from solarline.electrical_math import cold_voc_mv, dc_ac_ratio_bp
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.finance_math import quote_total_cents
from solarline.reliability_math import next_due_date
from solarline.store import Row
from solarline.validation import parse_date, parse_int
from solarline.yield_math import performance_ratio_bp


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


def check_string_layout(engine: Engine, layout_id: str, actor: str) -> Row:
    """Verify a string layout against cold Voc and inverter limits.

    The layout moves draft -> checked only when cold open-circuit
    voltage stays under the inverter maximum and the DC/AC ratio is
    within the stated oversizing bound; otherwise it is refused with
    the figures, never silently adjusted.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    with engine.store.transaction():
        layout = engine.store.fetch("string_layout", layout_id)
        if layout is None:
            raise not_found("string_layout", layout_id)
        panel = engine.store.fetch("panel_model", str(layout["panel_model_id"]))
        inverter = engine.store.fetch("inverter_model", str(layout["inverter_model_id"]))
        if panel is None or inverter is None:
            raise not_found("equipment", layout_id)
        cold_mv = cold_voc_mv(int(layout["string_voc_mv"]), 27, 20)
        limit_mv = int(inverter["max_dc_v"]) * 1000
        if cold_mv > limit_mv:
            raise RefusalError(
                "string_overvoltage",
                f"cold Voc {cold_mv} mV exceeds inverter limit {limit_mv} mV",
            )
        ratio = dc_ac_ratio_bp(int(layout["array_w"]), int(inverter["rated_w"]))
        if ratio > 15000:
            raise RefusalError(
                "dc_ac_ratio_excessive",
                f"DC/AC ratio {ratio} bp exceeds 15000 bp bound",
            )
        checked = engine.transition("string_layout", layout_id, "checked", actor)
    return checked


def invoice_milestone(
    engine: Engine,
    milestone_id: str,
    invoice_id: str,
    number: str,
    tax_bp: int,
    issued_on: str,
    due_on: str,
    actor: str,
) -> Row:
    """Raise an invoice for a reached milestone and mark it invoiced."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        milestone = engine.store.fetch("milestone", milestone_id)
        if milestone is None:
            raise not_found("milestone", milestone_id)
        if milestone["state"] != "reached":
            raise RefusalError(
                "milestone_not_reached",
                f"milestone {milestone_id} is {milestone['state']}",
            )
        project = engine.store.fetch("project", str(milestone["project_id"]))
        site = engine.store.fetch("site", str(project["site_id"])) if project is not None else None
        if project is None or site is None:
            raise not_found("project", str(milestone["project_id"]))
        subtotal = int(milestone["amount_cents"])
        total = quote_total_cents(subtotal, 0, tax_bp)
        invoice = engine.create(
            "invoice",
            invoice_id,
            {
                "customer_id": str(site["customer_id"]),
                "milestone_id": milestone_id,
                "number": number,
                "subtotal_cents": f"{subtotal / 100:.2f}",
                "tax_bp": str(tax_bp),
                "total_cents": f"{total / 100:.2f}",
                "issued_on": issued_on,
                "due_on": due_on,
            },
            actor,
        )
        engine.transition("invoice", invoice_id, "issued", actor)
        engine.transition("milestone", milestone_id, "invoiced", actor)
    return invoice


def record_payment(
    engine: Engine,
    invoice_id: str,
    payment_id: str,
    amount_cents: int,
    received_on: str,
    method: str,
    actor: str,
) -> Row:
    """Record a cleared payment and settle the invoice state from cover."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        invoice = engine.store.fetch("invoice", invoice_id)
        if invoice is None:
            raise not_found("invoice", invoice_id)
        if invoice["state"] not in ("issued", "part_paid", "overdue"):
            raise RefusalError("invoice_not_open", f"invoice {invoice_id} is {invoice['state']}")
        payment = engine.create(
            "payment",
            payment_id,
            {
                "invoice_id": invoice_id,
                "amount_cents": f"{amount_cents / 100:.2f}",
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
    engine: Engine, site_id: str, as_of: str, threshold_bp: int, actor: str
) -> dict[str, object]:
    """Compare generation with the issued estimate; alert if below threshold.

    Returns the figures either way. An alert is raised only when an
    estimate exists and performance is under the stated threshold, so
    unknown performance never masquerades as a fault.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    if not 0 <= threshold_bp <= 10000:
        raise RefusalError("bad_value", "threshold_bp out of range")
    with engine.store.transaction():
        site = engine.store.fetch("site", site_id)
        if site is None:
            raise not_found("site", site_id)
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


def overdue_invoices(engine: Engine, as_of: str, actor: str) -> list[Row]:
    """Move issued/part-paid invoices past due date to overdue, audited."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    moved: list[Row] = []
    with engine.store.transaction():
        rows = engine.store.query(
            "SELECT id FROM invoice WHERE state IN ('issued', 'part_paid') "
            "AND due_on < ? ORDER BY id",
            (as_of,),
        )
        for row in rows:
            moved.append(engine.transition("invoice", str(row["id"]), "overdue", actor))
    return moved


def expire_warranties(engine: Engine, as_of: str, actor: str) -> list[Row]:
    """Expire active warranties and approved permits past their dates."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    moved: list[Row] = []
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


def build_quote(
    engine: Engine,
    quote_id: str,
    customer_id: str,
    site_id: str,
    panel_model_id: str,
    panel_count: int,
    inverter_model_id: str,
    battery_model_id: str | None,
    labour_cents: int,
    discount_bp: int,
    tax_bp: int,
    valid_until: str,
    actor: str,
) -> Row:
    """Price a system from catalogue equipment into a draft quote.

    Lines are created from catalogue unit prices, capacity derives
    from panel count and watt-peak, and totals use the same discount
    then tax arithmetic printed on the proposal.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    if panel_count < 1:
        raise RefusalError("bad_value", "panel_count must be positive")
    if labour_cents < 0:
        raise RefusalError("bad_value", "labour_cents must not be negative")
    with engine.store.transaction():
        panel = engine.store.fetch("panel_model", panel_model_id)
        if panel is None:
            raise not_found("panel_model", panel_model_id)
        inverter = engine.store.fetch("inverter_model", inverter_model_id)
        if inverter is None:
            raise not_found("inverter_model", inverter_model_id)
        battery = None
        if battery_model_id is not None:
            battery = engine.store.fetch("battery_model", battery_model_id)
            if battery is None:
                raise not_found("battery_model", battery_model_id)
        capacity_w = panel_count * int(panel["watt_peak"])
        lines: list[tuple[str, str, int, int]] = [
            (
                "panel",
                f"{panel['manufacturer']} {panel['model_code']}",
                panel_count,
                int(panel["unit_price_cents"]),
            ),
            (
                "inverter",
                f"{inverter['manufacturer']} {inverter['model_code']}",
                1,
                int(inverter["unit_price_cents"]),
            ),
        ]
        if battery is not None:
            lines.append(
                (
                    "battery",
                    f"{battery['manufacturer']} {battery['model_code']}",
                    1,
                    int(battery["unit_price_cents"]),
                )
            )
        lines.append(("labour", "Installation labour", 1, labour_cents))
        subtotal = sum(quantity * unit for _, _, quantity, unit in lines)
        total = quote_total_cents(subtotal, discount_bp, tax_bp)
        quote = engine.create(
            "quote",
            quote_id,
            {
                "customer_id": customer_id,
                "site_id": site_id,
                "capacity_w": str(capacity_w),
                "subtotal_cents": f"{subtotal / 100:.2f}",
                "discount_bp": str(discount_bp),
                "tax_bp": str(tax_bp),
                "total_cents": f"{total / 100:.2f}",
                "valid_until": valid_until,
                "finance": "cash",
            },
            actor,
        )
        for index, (kind, description, quantity, unit) in enumerate(lines):
            engine.create(
                "quote_line",
                f"{quote_id}-line{index + 1}",
                {
                    "quote_id": quote_id,
                    "kind": kind,
                    "description": description,
                    "quantity": str(quantity),
                    "unit_price_cents": f"{unit / 100:.2f}",
                    "line_total_cents": f"{quantity * unit / 100:.2f}",
                },
                actor,
            )
    return quote


def import_telemetry_csv(
    engine: Engine, site_id: str, import_id: str, text: str, actor: str
) -> dict[str, object]:
    """Import daily generation rows: ``date,energy_wh`` per line.

    Malformed rows are counted and reported, never silently skipped;
    accepted rows land as meter readings in one transaction.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    rows: list[tuple[str, int]] = []
    failures: list[dict[str, object]] = []
    for index, line in enumerate(text.strip().splitlines()):
        if not line.strip() or line.startswith("date,"):
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 2:
            failures.append({"line": index + 1, "code": "bad_row"})
            continue
        day_text, energy_text = parts
        try:
            day = parse_date("reading_on", day_text)
            energy = parse_int("energy_wh", energy_text)
            if energy < 0:
                raise RefusalError("bad_value", "energy_wh negative")
        except Exception as error:
            code = getattr(error, "code", "bad_row")
            failures.append({"line": index + 1, "code": code})
            continue
        rows.append((day, energy))
    with engine.store.transaction():
        if engine.store.fetch("site", site_id) is None:
            raise not_found("site", site_id)
        first = rows[0][0] if rows else "1970-01-01"
        last = rows[-1][0] if rows else first
        engine.create(
            "telemetry_import",
            import_id,
            {
                "site_id": site_id,
                "source": "meter_csv",
                "period_start": first,
                "period_end": last,
                "rows_received": str(len(rows) + len(failures)),
                "rows_accepted": str(len(rows)),
            },
            actor,
        )
        for day, energy in rows:
            engine.create(
                "meter_reading",
                f"{import_id}-{day}",
                {
                    "site_id": site_id,
                    "channel": "generation",
                    "reading_on": day,
                    "energy_wh": str(energy),
                    "quality": "measured",
                },
                actor,
            )
        engine.transition("telemetry_import", import_id, "validated", actor)
        engine.transition("telemetry_import", import_id, "applied", actor)
    return {
        "import_id": import_id,
        "accepted": len(rows),
        "failures": failures,
    }
