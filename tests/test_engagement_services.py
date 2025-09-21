"""Community engagement workflow gates assert outcomes."""

import pytest

from solarline import errors, services_engagement
from solarline.engine import Engine
from tests.conftest import (
    make_community_benefit_fund,
    make_neighbour_notification,
    make_planning_objection,
    make_stakeholder_consultation,
)


def test_close_consultation_gate(seeded_engine: Engine) -> None:
    make_stakeholder_consultation(seeded_engine, "r8engagement1bad", closes_on="2027-01-01")
    seeded_engine.transition("stakeholder_consultation", "r8engagement1bad", "open", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_engagement.close_consultation(seeded_engine, "r8engagement1bad", "boss")
    assert caught.value.code == "consultation_terms_invalid"
    make_stakeholder_consultation(seeded_engine, "r8engagement1", opened_on="2027-04-01")
    seeded_engine.transition("stakeholder_consultation", "r8engagement1", "open", "boss")
    done = services_engagement.close_consultation(seeded_engine, "r8engagement1", "boss")
    assert done["state"] == "closed"


def test_disburse_benefit_fund_gate(seeded_engine: Engine) -> None:
    make_community_benefit_fund(seeded_engine, "r8engagement2bad", disbursed_cents="99000.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_engagement.disburse_benefit_fund(seeded_engine, "r8engagement2bad", "boss")
    assert caught.value.code == "benefit_over_fund"
    make_community_benefit_fund(seeded_engine, "r8engagement2", year="2028")
    done = services_engagement.disburse_benefit_fund(seeded_engine, "r8engagement2", "boss")
    assert done["state"] == "disbursing"


def test_respond_to_objection_gate(seeded_engine: Engine) -> None:
    make_planning_objection(seeded_engine, "r8engagement3bad", response_due_on="2027-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_engagement.respond_to_objection(seeded_engine, "r8engagement3bad", "boss")
    assert caught.value.code == "objection_dates_unordered"
    make_planning_objection(seeded_engine, "r8engagement3", objector="Resident A-2")
    done = services_engagement.respond_to_objection(seeded_engine, "r8engagement3", "boss")
    assert done["state"] == "responded"


def test_send_neighbour_notification_gate(seeded_engine: Engine) -> None:
    make_neighbour_notification(seeded_engine, "r8engagement4bad", households="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_engagement.send_neighbour_notification(seeded_engine, "r8engagement4bad", "boss")
    assert caught.value.code == "notification_empty"
    make_neighbour_notification(seeded_engine, "r8engagement4", method="letter-2")
    done = services_engagement.send_neighbour_notification(seeded_engine, "r8engagement4", "boss")
    assert done["state"] == "sent"
