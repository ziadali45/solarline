"""Seats: single-operator mode, locking, role permissions, reads."""

import pytest

from solarline import permissions
from solarline.engine import Engine
from solarline.errors import PermissionDeniedError
from solarline.store import Store
from tests.conftest import create, make_admin


def test_single_operator_mode_open(engine: Engine, store: Store) -> None:
    assert permissions.registry_locked(store) is False
    assert permissions.permissions_of(store, "anyone") == permissions.ALL_PERMISSIONS
    permissions.authorize(store, "anyone", "staff.manage")
    permissions.authorize_read(store, None)


def test_registry_locks_on_first_admin(engine: Engine, store: Store) -> None:
    make_admin(engine)
    assert permissions.registry_locked(store) is True
    assert permissions.role_of(store, "boss") == "admin"
    assert permissions.role_of(store, "ghost") is None
    assert permissions.permissions_of(store, "ghost") == frozenset()
    with pytest.raises(PermissionDeniedError):
        permissions.authorize(store, "ghost", "read")
    with pytest.raises(PermissionDeniedError):
        permissions.authorize_read(store, None)


def test_viewer_read_only(engine: Engine, store: Store) -> None:
    make_admin(engine)
    create(
        engine,
        "staff",
        "vera",
        full_name="Vera",
        role="viewer",
        email="vera@example.com",
    )
    permissions.authorize(store, "vera", "read")
    with pytest.raises(PermissionDeniedError):
        permissions.authorize(store, "vera", "ops.write")
    with pytest.raises(PermissionDeniedError):
        create(
            engine,
            "task",
            "t1",
            actor="vera",
            title="Nope",
            due_on="2027-02-01",
            priority="low",
        )


def test_inactive_staff_loses_seat(engine: Engine, store: Store) -> None:
    make_admin(engine)
    create(
        engine,
        "staff",
        "eng",
        full_name="Eng",
        role="engineer",
        email="eng@example.com",
    )
    assert permissions.role_of(store, "eng") == "engineer"
    engine.transition("staff", "eng", "suspended", "boss")
    assert permissions.role_of(store, "eng") is None
    assert permissions.permissions_of(store, "eng") == frozenset()


def test_role_seat_matrix() -> None:
    assert "finance.manage" in permissions.ROLES["finance"]
    assert "finance.manage" not in permissions.ROLES["commercial"]
    assert "engineering.manage" not in permissions.ROLES["engineer"]
    assert permissions.ROLES["viewer"] == frozenset({"read"})
    assert permissions.ROLES["admin"] == permissions.ALL_PERMISSIONS
