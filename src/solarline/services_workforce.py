"""Workforce workflows: approval gates for people, time and vans.

A subcontractor is approved only while their insurance is live, a
timesheet is approved by somebody other than the person who worked
the hours, an expense is reimbursed only against a receipt, and a
vehicle returns to service only with MOT and insurance in date.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow

_MAX_WEEK_MINUTES = 7 * 24 * 60


def approve_subcontractor(
    engine: engine.Engine, subcontractor_id: str, as_of: str, actor: str
) -> store.Row:
    """Approve an onboarding subcontractor with live insurance."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        sub = engine.store.fetch_required("subcontractor", subcontractor_id)
        if sub["state"] not in ("onboarding", "suspended"):
            raise errors.RefusalError(
                "subcontractor_not_approvable",
                f"subcontractor {subcontractor_id} is {sub['state']}",
            )
        if str(sub["insurance_expires_on"]) < day:
            raise errors.RefusalError(
                "subcontractor_insurance_lapsed",
                f"insurance expired {sub['insurance_expires_on']}",
            )
        if int(sub["day_rate_cents"]) <= 0:
            raise errors.RefusalError("subcontractor_rate_missing", "day rate must be positive")
        return engine.transition("subcontractor", subcontractor_id, "approved", actor)


def submit_timesheet(engine: engine.Engine, timesheet_id: str, actor: str) -> store.Row:
    """Submit a draft timesheet whose minutes fit inside a week."""
    with workflow.guarded(engine, actor, "ops.write") as actor:
        sheet = workflow.fetch_in_state(
            engine, "timesheet", timesheet_id, "draft", "timesheet_not_draft"
        )
        if int(sheet["minutes_worked"]) <= 0:
            raise errors.RefusalError("timesheet_no_minutes", "timesheet records no minutes")
        if int(sheet["minutes_worked"]) > _MAX_WEEK_MINUTES:
            raise errors.RefusalError(
                "timesheet_exceeds_week", "minutes worked exceed the hours in a week"
            )
        if int(sheet["overtime_minutes"]) > int(sheet["minutes_worked"]):
            raise errors.RefusalError("overtime_exceeds_worked", "overtime exceeds minutes worked")
        return engine.transition("timesheet", timesheet_id, "submitted", actor)


def approve_timesheet(engine: engine.Engine, timesheet_id: str, actor: str) -> store.Row:
    """Approve a submitted timesheet; nobody approves their own hours."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        sheet = workflow.fetch_in_state(
            engine, "timesheet", timesheet_id, "submitted", "timesheet_not_submitted"
        )
        if str(sheet["staff_id"]) == actor:
            raise errors.RefusalError(
                "timesheet_self_approval", "the worker cannot approve their own timesheet"
            )
        return engine.transition("timesheet", timesheet_id, "approved", actor)


def pay_timesheet(engine: engine.Engine, timesheet_id: str, actor: str) -> store.Row:
    """Mark an approved timesheet paid through payroll."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        workflow.fetch_in_state(
            engine, "timesheet", timesheet_id, "approved", "timesheet_not_approved"
        )
        return engine.transition("timesheet", timesheet_id, "paid", actor)


def approve_expense(engine: engine.Engine, expense_id: str, actor: str) -> store.Row:
    """Approve a submitted expense that states its receipt."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        claim = workflow.fetch_in_state(
            engine, "expense_claim", expense_id, "submitted", "expense_not_submitted"
        )
        if not claim["receipt_ref"]:
            raise errors.RefusalError("expense_receipt_missing", "expense states no receipt")
        if int(claim["amount_cents"]) <= 0:
            raise errors.RefusalError("expense_amount_missing", "expense amount must be positive")
        if str(claim["staff_id"]) == actor:
            raise errors.RefusalError(
                "expense_self_approval", "the claimant cannot approve their own expense"
            )
        return engine.transition("expense_claim", expense_id, "approved", actor)


def reimburse_expense(engine: engine.Engine, expense_id: str, actor: str) -> store.Row:
    """Reimburse an approved expense claim."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        workflow.fetch_in_state(
            engine, "expense_claim", expense_id, "approved", "expense_not_approved"
        )
        return engine.transition("expense_claim", expense_id, "reimbursed", actor)


def return_vehicle(engine: engine.Engine, vehicle_id: str, as_of: str, actor: str) -> store.Row:
    """Return a vehicle to service with MOT and insurance in date."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        vehicle = engine.store.fetch_required("vehicle", vehicle_id)
        if vehicle["state"] not in ("in_service", "off_road"):
            raise errors.RefusalError(
                "vehicle_not_returnable", f"vehicle {vehicle_id} is {vehicle['state']}"
            )
        if str(vehicle["mot_due_on"]) < day:
            raise errors.RefusalError("vehicle_mot_lapsed", f"MOT due {vehicle['mot_due_on']}")
        if str(vehicle["insured_until"]) < day:
            raise errors.RefusalError(
                "vehicle_insurance_lapsed", f"insurance ended {vehicle['insured_until']}"
            )
        return engine.transition("vehicle", vehicle_id, "active", actor)
