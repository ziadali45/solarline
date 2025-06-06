"""Search depth: hits carry entity identity, wildcards literal."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_search_finds_seeded_records(seeded_engine: Engine, store: Store) -> None:
    makers.make_lightning_protection(seeded_engine)
    result = reports.search(store, seeded_engine.catalog, "site1", limit=200)
    entities = {hit["entity"] for hit in result["hits"]}
    assert "lightning_protection" in entities


def test_search_wildcard_is_literal(seeded_engine: Engine, store: Store) -> None:
    makers.make_surge_device(seeded_engine)
    result = reports.search(store, seeded_engine.catalog, "%")
    assert result["hits"] == []


def test_search_unknown_text_empty(seeded_engine: Engine, store: Store) -> None:
    result = reports.search(store, seeded_engine.catalog, "no-such-record-xyz")
    assert result["hits"] == []
    assert result["query"] == "no-such-record-xyz"


def test_search_blank_text_refused(seeded_engine: Engine, store: Store) -> None:
    import pytest

    from solarline import errors

    with pytest.raises(errors.InputError):
        reports.search(store, seeded_engine.catalog, "  ")


def test_search_limit_respected(seeded_engine: Engine, store: Store) -> None:
    makers.make_lightning_protection(seeded_engine)
    makers.make_surge_device(seeded_engine)
    result = reports.search(store, seeded_engine.catalog, "site1", limit=1)
    assert len(result["hits"]) <= 1


def test_search_hits_carry_state(seeded_engine: Engine, store: Store) -> None:
    makers.make_lightning_protection(seeded_engine)
    result = reports.search(store, seeded_engine.catalog, "site1", limit=200)
    hit = next(h for h in result["hits"] if h["entity"] == "lightning_protection")
    assert hit["id"] == "lp1"
    assert hit["state"]
