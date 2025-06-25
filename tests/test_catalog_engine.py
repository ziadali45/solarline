"""Catalog registry and engine transition discipline."""

import pytest

from solarline import declarations as d
from solarline import errors
from solarline.catalog import build_catalog
from solarline.engine import Catalog, Engine
from tests.conftest import create


def test_catalog_registers_77_entities() -> None:
    catalog = build_catalog()
    names = [entity.name for entity in catalog.entities()]
    assert len(names) == 152
    assert len(set(names)) == 152


def test_duplicate_registration_refused() -> None:
    catalog = Catalog()
    entity = d.linear("thing", ("draft",), (d.text("name"),))
    catalog.register(entity)
    with pytest.raises(ValueError, match="duplicate entity"):
        catalog.register(entity)


def test_unknown_entity_typed() -> None:
    with pytest.raises(errors.InputError) as caught:
        build_catalog().get("nope")
    assert caught.value.code == "unknown_entity"


def test_duplicate_id_conflict(seeded_engine: Engine) -> None:
    with pytest.raises(errors.ConflictError) as caught:
        create(
            seeded_engine,
            "customer",
            "acme",
            name="Again",
            kind="commercial",
            email="again@example.com",
            credit_limit_cents="0",
        )
    assert caught.value.code == "duplicate_id"


def test_unique_field_conflict(seeded_engine: Engine) -> None:
    with pytest.raises(errors.ConflictError):
        create(
            seeded_engine,
            "customer",
            "globex",
            name="Globex",
            kind="commercial",
            email="acme@example.com",
            credit_limit_cents="0",
        )


def test_illegal_transition_refused(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "quote",
        "q1",
        customer_id="acme",
        site_id="site1",
        capacity_w="10000",
        subtotal_cents="100.00",
        discount_bp="0",
        tax_bp="0",
        total_cents="100.00",
        valid_until="2027-01-31",
        finance="cash",
    )
    with pytest.raises(errors.RefusalError):
        seeded_engine.transition("quote", "q1", "accepted", "boss")
    row = seeded_engine.transition("quote", "q1", "sent", "boss")
    assert row["state"] == "sent"
    row = seeded_engine.transition("quote", "q1", "accepted", "boss")
    assert row["state"] == "accepted"
    with pytest.raises(errors.RefusalError):
        seeded_engine.transition("quote", "q1", "sent", "boss")


def test_readonly_field_update_refused(seeded_engine: Engine) -> None:
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("site", "site1", {"customer_id": "globex"}, "boss")
    assert caught.value.code == "readonly_field"
