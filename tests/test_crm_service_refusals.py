"""CRM workflow refusals: missing records, wrong states, blank input."""

import pytest

from solarline import errors, services_crm
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_campaign,
    make_lead,
    make_opportunity,
    make_sales_activity,
)


def test_qualify_missing_lead(seeded_engine: Engine) -> None:
    with pytest.raises(errors.DomainError):
        services_crm.qualify_lead(seeded_engine, "ghost", 5000, "boss")


def test_qualify_disqualified_lead_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    seeded_engine.transition("lead", "lead1", "disqualified", "boss")
    with assert_refusal("lead_not_qualifiable"):
        services_crm.qualify_lead(seeded_engine, "lead1", 5000, "boss")


def test_complete_activity_blank_outcome_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    with assert_refusal("bad_value"):
        services_crm.complete_activity(seeded_engine, "act1", "2027-01-20", "  ", "boss")


def test_win_opportunity_closed_customer_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    seeded_engine.transition("customer", "acme", "closed", "boss")
    with assert_refusal("customer_closed"):
        services_crm.win_opportunity(seeded_engine, "opp1", "boss")


def test_record_spend_missing_campaign(seeded_engine: Engine) -> None:
    with pytest.raises(errors.DomainError):
        services_crm.record_campaign_spend(seeded_engine, "ghost", 100, "boss")


def test_record_spend_draft_campaign_refused(seeded_engine: Engine) -> None:
    make_campaign(seeded_engine)
    with pytest.raises(errors.RefusalError):
        services_crm.record_campaign_spend(seeded_engine, "camp1", 100, "boss")
