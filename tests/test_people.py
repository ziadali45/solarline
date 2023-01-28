"""Staff bootstrap, customer lifecycle and site records."""

import pytest

from solarline.engine import Engine
from solarline.errors import ConflictError, PermissionDeniedError, RefusalError
from tests.conftest import make_admin, make_customer, make_site


def test_first_staff_must_be_admin(engine: Engine) -> None:
    with pytest.raises(RefusalError) as caught:
        engine.create(
            "staff",
            "vic",
            {"full_name": "Vic", "role": "viewer", "email": "vic@example.com"},
            "vic",
        )
    assert caught.value.code == "bootstrap_admin"


def test_registry_locks_and_viewer_is_read_only(engine: Engine) -> None:
    make_admin(engine)
    engine.create(
        "staff",
        "vic",
        {"full_name": "Vic", "role": "viewer", "email": "vic@example.com"},
        "boss",
    )
    make_customer(engine)
    assert engine.show("customer", "acme", "vic")["state"] == "prospect"
    with pytest.raises(PermissionDeniedError):
        engine.create(
            "customer",
            "other",
            {
                "name": "Other",
                "kind": "residential",
                "email": "o@example.com",
                "credit_limit_cents": "0",
            },
            "vic",
        )
    with pytest.raises(PermissionDeniedError):
        engine.show("customer", "acme", "stranger")
    with pytest.raises(PermissionDeniedError):
        engine.show("customer", "acme", None)


def test_customer_lifecycle_and_illegal_transition(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    row = engine.transition("customer", "acme", "active", "boss")
    assert row["state"] == "active"
    with pytest.raises(RefusalError) as caught:
        engine.transition("customer", "acme", "prospect", "boss")
    assert caught.value.code == "bad_transition"
    assert caught.value.exit_code == 1


def test_duplicate_id_and_unique_email_refused(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    with pytest.raises(ConflictError):
        make_customer(engine)
    with pytest.raises(ConflictError) as caught:
        engine.create(
            "customer",
            "acme2",
            {
                "name": "Acme Two",
                "kind": "commercial",
                "email": "acme@example.com",
                "credit_limit_cents": "0",
            },
            "boss",
        )
    assert caught.value.code == "duplicate_value"


def test_site_requires_real_customer_and_readonly_owner(engine: Engine) -> None:
    make_admin(engine)
    with pytest.raises(Exception) as caught:
        make_site(engine)
    assert getattr(caught.value, "code", "") == "not_found"
    make_customer(engine)
    make_site(engine)
    row = engine.show("site", "site1", "boss")
    assert row["mounting"] == "roof"
    assert row["latitude_microdeg"] == 30044000
    with pytest.raises(RefusalError) as readonly:
        engine.update("site", "site1", {"customer_id": "acme"}, "boss")
    assert readonly.value.code == "readonly_field"


def test_site_coordinate_range_refused_not_clamped(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    with pytest.raises(Exception) as caught:
        engine.create(
            "site",
            "pole",
            {
                "customer_id": "acme",
                "address": "Pole",
                "latitude_microdeg": "91000000",
                "longitude_microdeg": "0",
                "mounting": "ground",
                "usable_area_m2": "10",
                "grid_region": "north",
            },
            "boss",
        )
    assert getattr(caught.value, "code", "") == "bad_value"
