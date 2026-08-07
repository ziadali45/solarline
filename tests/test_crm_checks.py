"""CRM reconciliation checks catch planted drift by name."""

from solarline import checks
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_campaign, make_lead, make_opportunity, make_sales_activity


def failing_names(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-06-01")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def test_campaign_spend_over_budget_drift(seeded_engine: Engine, store: Store) -> None:
    make_campaign(seeded_engine)
    store.execute("UPDATE campaign SET spent_cents = budget_cents + 1 WHERE id = 'camp1'")
    assert "campaign_spend_over_budget" in failing_names(store)


def test_campaign_period_inverted_drift(seeded_engine: Engine, store: Store) -> None:
    make_campaign(seeded_engine)
    store.execute("UPDATE campaign SET ends_on = '2026-12-01' WHERE id = 'camp1'")
    assert "campaign_period_inverted" in failing_names(store)


def test_converted_lead_without_opportunity_drift(seeded_engine: Engine, store: Store) -> None:
    make_lead(seeded_engine)
    seeded_engine.transition("lead", "lead1", "qualified", "boss")
    store.execute("UPDATE lead SET state = 'converted' WHERE id = 'lead1'")
    assert "converted_lead_without_opportunity" in failing_names(store)
    make_opportunity(seeded_engine)
    assert "converted_lead_without_opportunity" not in failing_names(store)


def test_activity_done_without_outcome_drift(seeded_engine: Engine, store: Store) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    seeded_engine.transition("sales_activity", "act1", "done", "boss")
    assert "activity_done_without_outcome" in failing_names(store)


def test_crm_checks_pass_on_clean_pipeline(seeded_engine: Engine, store: Store) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_campaign(seeded_engine)
    names = failing_names(store)
    assert "campaign_spend_over_budget" not in names
    assert "converted_lead_without_opportunity" not in names
    assert len(checks.CHECKS) == 537
