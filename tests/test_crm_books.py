"""CRM books: pipeline, funnel, campaigns and activities."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_campaign, make_lead, make_opportunity, make_sales_activity


def _seed_pipeline(engine: Engine) -> None:
    make_lead(engine)
    make_opportunity(engine)
    engine.create(
        "lead",
        "lead2",
        {
            "contact_name": "Second",
            "email": "second@example.com",
            "source": "web",
            "estimated_capacity_w": "4000",
            "score_bp": "5000",
            "owner_id": "boss",
            "received_on": "2027-01-06",
            "next_action_on": "2027-01-10",
        },
        "boss",
    )


def test_pipeline_book_weighted_value(seeded_engine: Engine, store: Store) -> None:
    _seed_pipeline(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "crm-pipeline", "2027-02-01")
    assert book["open_opportunities"] == 1
    assert book["open_value_cents"] == 2_400_000
    assert book["weighted_value_cents"] == 1_440_000
    assert book["win_rate_bp"] is None
    assert book["overdue_close"] == []


def test_pipeline_book_overdue_and_win_rate(seeded_engine: Engine, store: Store) -> None:
    _seed_pipeline(seeded_engine)
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    seeded_engine.transition("opportunity", "opp1", "won", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "crm-pipeline", "2027-04-01")
    assert book["open_opportunities"] == 0
    assert book["win_rate_bp"] == 10000


def test_lead_funnel_book(seeded_engine: Engine, store: Store) -> None:
    _seed_pipeline(seeded_engine)
    seeded_engine.transition("lead", "lead1", "qualified", "boss")
    seeded_engine.transition("lead", "lead1", "converted", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "lead-funnel", "2027-02-01")
    assert book["leads"] == 2
    assert book["converted"] == 1
    assert book["conversion_rate_bp"] == 10000
    stale = book["stale_next_actions"]
    assert isinstance(stale, list)
    assert [row["id"] for row in stale] == ["lead2"]


def test_campaign_book_burn(seeded_engine: Engine, store: Store) -> None:
    make_campaign(seeded_engine)
    seeded_engine.transition("campaign", "camp1", "running", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "campaigns", "2027-04-15")
    assert book["live_budget_cents"] == 500_000
    assert book["live_spent_cents"] == 120_000
    assert book["live_burn_bp"] == 2400
    campaigns = book["campaigns"]
    assert isinstance(campaigns, list)
    assert campaigns[0]["remaining_cents"] == 380_000
    assert campaigns[0]["overdue"] is True


def test_activity_book_completion(seeded_engine: Engine, store: Store) -> None:
    _seed_pipeline(seeded_engine)
    make_sales_activity(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "sales-activities", "2027-02-01")
    assert book["completion_rate_bp"] is None
    overdue = book["overdue"]
    assert isinstance(overdue, list)
    assert [row["id"] for row in overdue] == ["act1"]
    seeded_engine.transition("sales_activity", "act1", "done", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "sales-activities", "2027-02-01")
    assert book["completion_rate_bp"] == 10000


def test_crm_books_empty_unknown_rates(seeded_engine: Engine, store: Store) -> None:
    for name in ("crm-pipeline", "lead-funnel", "campaigns", "sales-activities"):
        book = reports.run_report(store, seeded_engine.catalog, name, "2027-02-01")
        assert book["as_of"] == "2027-02-01"
    pipeline = reports.run_report(store, seeded_engine.catalog, "crm-pipeline", "2027-02-01")
    assert pipeline["weighted_value_cents"] == 0
    campaigns = reports.run_report(store, seeded_engine.catalog, "campaigns", "2027-02-01")
    assert campaigns["live_burn_bp"] is None
