"""Workforce workflows: insurance, segregation and fleet gates."""

from solarline import services_workforce
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_expense_claim,
    make_staff_member,
    make_subcontractor,
    make_timesheet,
    make_vehicle,
)


def test_approve_subcontractor_needs_live_insurance(seeded_engine: Engine) -> None:
    make_subcontractor(seeded_engine, insurance_expires_on="2027-01-31")
    with assert_refusal("subcontractor_insurance_lapsed"):
        services_workforce.approve_subcontractor(seeded_engine, "sub1", "2027-02-01", "boss")
    make_subcontractor(seeded_engine, "sub2", name="CivilWorks", trade="civil")
    approved = services_workforce.approve_subcontractor(seeded_engine, "sub2", "2027-02-01", "boss")
    assert approved["state"] == "approved"


def test_timesheet_minutes_fit_the_week(seeded_engine: Engine) -> None:
    make_timesheet(seeded_engine, minutes_worked="11000", overtime_minutes="0")
    with assert_refusal("timesheet_exceeds_week"):
        services_workforce.submit_timesheet(seeded_engine, "ts1", "boss")
    make_timesheet(seeded_engine, "ts2", week_starting="2027-03-15", overtime_minutes="3000")
    with assert_refusal("overtime_exceeds_worked"):
        services_workforce.submit_timesheet(seeded_engine, "ts2", "boss")


def test_timesheet_approval_is_segregated(seeded_engine: Engine) -> None:
    make_staff_member(seeded_engine, "ops-lead", "Olive Lead", "operations")
    make_timesheet(seeded_engine)
    services_workforce.submit_timesheet(seeded_engine, "ts1", "boss")
    with assert_refusal("timesheet_self_approval"):
        services_workforce.approve_timesheet(seeded_engine, "ts1", "boss")
    approved = services_workforce.approve_timesheet(seeded_engine, "ts1", "ops-lead")
    assert approved["state"] == "approved"
    assert services_workforce.pay_timesheet(seeded_engine, "ts1", "boss")["state"] == "paid"


def test_expense_needs_receipt_and_segregation(seeded_engine: Engine) -> None:
    make_staff_member(seeded_engine, "fin-lead", "Faye Lead", "finance")
    seeded_engine.create(
        "expense_claim",
        "exp1",
        {
            "staff_id": "boss",
            "category": "fuel",
            "amount_cents": "86.40",
            "incurred_on": "2027-03-09",
        },
        "boss",
    )
    seeded_engine.transition("expense_claim", "exp1", "submitted", "boss")
    with assert_refusal("expense_receipt_missing"):
        services_workforce.approve_expense(seeded_engine, "exp1", "fin-lead")
    make_expense_claim(seeded_engine, "exp2")
    seeded_engine.transition("expense_claim", "exp2", "submitted", "boss")
    with assert_refusal("expense_self_approval"):
        services_workforce.approve_expense(seeded_engine, "exp2", "boss")
    approved = services_workforce.approve_expense(seeded_engine, "exp2", "fin-lead")
    assert approved["state"] == "approved"
    reimbursed = services_workforce.reimburse_expense(seeded_engine, "exp2", "fin-lead")
    assert reimbursed["state"] == "reimbursed"


def test_return_vehicle_needs_mot_and_insurance(seeded_engine: Engine) -> None:
    make_vehicle(seeded_engine)
    seeded_engine.transition("vehicle", "van1", "in_service", "boss")
    with assert_refusal("vehicle_mot_lapsed"):
        services_workforce.return_vehicle(seeded_engine, "van1", "2027-12-15", "boss")
    returned = services_workforce.return_vehicle(seeded_engine, "van1", "2027-10-01", "boss")
    assert returned["state"] == "active"
    with assert_refusal("vehicle_not_returnable"):
        services_workforce.return_vehicle(seeded_engine, "van1", "2027-10-02", "boss")
