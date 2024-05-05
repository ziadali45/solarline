"""CRM workflow refusals: missing records, wrong states, blank input."""

import pytest

from solarline import services_crm
from solarline.engine import Engine
from solarline.errors import DomainError, RefusalError
from tests.conftest import make_campaign, make_lead, make_opportunity, make_sales_activity


def test_qualify_missing_lead(seeded_engine: Engine) -> None:
    with pytest.raises(DomainError):
        services_crm.qualify_lead(seeded_engine, "ghost", 5000, "boss")


def test_qualify_disqualified_lead_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    seeded_engine.transition("lead", "lead1", "disqualified", "boss")
    with pytest.raises(RefusalError) as caught:
        services_crm.qualify_lead(seeded_engine, "lead1", 5000, "boss")
    assert caught.value.code == "lead_not_qualifiable"


def test_complete_activity_blank_outcome_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_crm.complete_activity(seeded_engine, "act1", "2027-01-20", "  ", "boss")
    assert caught.value.code == "bad_value"


def test_win_opportunity_closed_customer_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    seeded_engine.transition("customer", "acme", "closed", "boss")
    with pytest.raises(RefusalError) as caught:
        services_crm.win_opportunity(seeded_engine, "opp1", "boss")
    assert caught.value.code == "customer_closed"


def test_record_spend_missing_campaign(seeded_engine: Engine) -> None:
    with pytest.raises(DomainError):
        services_crm.record_campaign_spend(seeded_engine, "ghost", 100, "boss")


def test_record_spend_draft_campaign_refused(seeded_engine: Engine) -> None:
    make_campaign(seeded_engine)
    with pytest.raises(RefusalError):
        services_crm.record_campaign_spend(seeded_engine, "camp1", 100, "boss")
