"""Customer care workflow gates assert outcomes."""

import pytest

from solarline import errors, services_care
from solarline.engine import Engine
from tests.conftest import (
    make_complaint_case,
    make_escalation_record,
    make_satisfaction_survey,
    make_service_credit_note,
)


def test_resolve_complaint_gate(seeded_engine: Engine) -> None:
    make_complaint_case(seeded_engine, "r8care1bad", due_on="2027-01-01")
    seeded_engine.transition("complaint_case", "r8care1bad", "investigating", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_care.resolve_complaint(seeded_engine, "r8care1bad", "boss")
    assert caught.value.code == "complaint_dates_unordered"
    make_complaint_case(seeded_engine, "r8care1", category="billing")
    seeded_engine.transition("complaint_case", "r8care1", "investigating", "boss")
    done = services_care.resolve_complaint(seeded_engine, "r8care1", "boss")
    assert done["state"] == "resolved"


def test_report_satisfaction_gate(seeded_engine: Engine) -> None:
    make_satisfaction_survey(seeded_engine, "r8care2bad", score="11")
    seeded_engine.transition("satisfaction_survey", "r8care2bad", "answered", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_care.report_satisfaction(seeded_engine, "r8care2bad", "boss")
    assert caught.value.code == "satisfaction_implausible"
    make_satisfaction_survey(seeded_engine, "r8care2", sent_on="2027-08-15")
    seeded_engine.transition("satisfaction_survey", "r8care2", "answered", "boss")
    done = services_care.report_satisfaction(seeded_engine, "r8care2", "boss")
    assert done["state"] == "reported"


def test_close_escalation_gate(seeded_engine: Engine) -> None:
    make_escalation_record(seeded_engine, "r8care3bad", level="9")
    seeded_engine.transition("escalation_record", "r8care3bad", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_care.close_escalation(seeded_engine, "r8care3bad", "boss")
    assert caught.value.code == "escalation_level_invalid"
    make_escalation_record(seeded_engine, "r8care3", escalated_on="2027-08-15")
    seeded_engine.transition("escalation_record", "r8care3", "in_progress", "boss")
    done = services_care.close_escalation(seeded_engine, "r8care3", "boss")
    assert done["state"] == "closed"


def test_issue_service_credit_gate(seeded_engine: Engine) -> None:
    make_service_credit_note(seeded_engine, "r8care4bad", amount_cents="9999.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_care.issue_service_credit(seeded_engine, "r8care4bad", "boss")
    assert caught.value.code == "credit_over_invoice"
    make_service_credit_note(seeded_engine, "r8care4", reason="outage-2")
    done = services_care.issue_service_credit(seeded_engine, "r8care4", "boss")
    assert done["state"] == "issued"
