"""Search finds round-four records by their summary fields."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _hits(store: Store, engine: Engine, text: str) -> set[str]:
    book = reports.search(store, engine.catalog, text)
    results = book["hits"]
    assert isinstance(results, list)
    return {str(row["entity"]) for row in results}


def test_search_finds_lead_by_contact(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    assert "lead" in _hits(store, seeded_engine, "Lena")


def test_search_finds_campaign_by_name(seeded_engine: Engine, store: Store) -> None:
    makers.make_campaign(seeded_engine)
    assert "campaign" in _hits(store, seeded_engine, "Spring")


def test_search_finds_plan_by_code(seeded_engine: Engine, store: Store) -> None:
    makers.make_tariff_plan(seeded_engine)
    assert "tariff_plan" in _hits(store, seeded_engine, "TOU-2027")


def test_search_no_match_empty(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    assert _hits(store, seeded_engine, "zzzz-no-match") == set()
