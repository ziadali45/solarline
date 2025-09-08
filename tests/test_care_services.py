"""Customer care workflow gates assert outcomes."""

from solarline import services_care
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_complaint_case,
    make_escalation_record,
    make_satisfaction_survey,
    make_service_credit_note,
)


def test_resolve_complaint_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_complaint_case,
        services_care.resolve_complaint,
        "complaint_case",
        "r8care1bad",
        "r8care1",
        "complaint_dates_unordered",
        "resolved",
        path=("investigating",),
        bad={"due_on": "2027-01-01"},
        good={"category": "billing"},
    )


def test_report_satisfaction_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_satisfaction_survey,
        services_care.report_satisfaction,
        "satisfaction_survey",
        "r8care2bad",
        "r8care2",
        "satisfaction_implausible",
        "reported",
        path=("answered",),
        bad={"score": "11"},
        good={"sent_on": "2027-08-15"},
    )


def test_close_escalation_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_escalation_record,
        services_care.close_escalation,
        "escalation_record",
        "r8care3bad",
        "r8care3",
        "escalation_level_invalid",
        "closed",
        path=("in_progress",),
        bad={"level": "9"},
        good={"escalated_on": "2027-08-15"},
    )


def test_issue_service_credit_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_service_credit_note,
        services_care.issue_service_credit,
        "service_credit_note",
        "r8care4bad",
        "r8care4",
        "credit_over_invoice",
        "issued",
        path=(),
        bad={"amount_cents": "9999.00"},
        good={"reason": "outage-2"},
    )
