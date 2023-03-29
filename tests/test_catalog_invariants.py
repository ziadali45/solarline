"""Catalog invariants: every declaration is internally consistent."""

import pytest

from solarline.catalog import build_catalog
from solarline.declarations import KINDS, Entity
from solarline.permissions import ALL_PERMISSIONS, ROLES

CATALOG = build_catalog()
ENTITIES = CATALOG.entities()


@pytest.mark.parametrize("entity", ENTITIES, ids=lambda e: e.name)
def test_entity_shape(entity: Entity) -> None:
    assert entity.states, entity.name
    assert len(set(entity.states)) == len(entity.states)
    field_names = [f.name for f in entity.fields]
    assert len(set(field_names)) == len(field_names), entity.name
    for field in entity.fields:
        assert field.kind in KINDS
        if field.kind == "ref":
            assert field.ref in CATALOG.names(), (entity.name, field.name)
        if field.kind == "enum":
            assert field.choices
            assert len(set(field.choices)) == len(field.choices)
        if field.minimum is not None and field.maximum is not None:
            assert field.minimum <= field.maximum
    for name in entity.readonly_fields:
        assert entity.field_named(name) is not None, (entity.name, name)
    for name in entity.summary_fields:
        assert entity.field_named(name) is not None, (entity.name, name)


@pytest.mark.parametrize("entity", ENTITIES, ids=lambda e: e.name)
def test_entity_lifecycle(entity: Entity) -> None:
    for state, targets in entity.transitions.items():
        assert state in entity.states, (entity.name, state)
        for target in targets:
            assert target in entity.states, (entity.name, target)
            assert target != state, (entity.name, state)
    # Every state is reachable from the initial state or is initial.
    reachable = {entity.initial_state}
    frontier = [entity.initial_state]
    while frontier:
        current = frontier.pop()
        for target in entity.allowed_from(current):
            if target not in reachable:
                reachable.add(target)
                frontier.append(target)
    assert reachable == set(entity.states), entity.name


@pytest.mark.parametrize("entity", ENTITIES, ids=lambda e: e.name)
def test_entity_seats_exist(entity: Entity) -> None:
    for permission in (
        entity.create_permission,
        entity.update_permission,
        entity.manage_permission,
    ):
        assert permission in ALL_PERMISSIONS, (entity.name, permission)


def test_catalog_size_and_roles() -> None:
    assert len(ENTITIES) >= 30
    assert set(ROLES) == {"admin", "operations", "engineer", "commercial", "finance", "viewer"}
    assert ROLES["viewer"] == frozenset({"read"})
    assert "staff.manage" in ROLES["admin"]
    for role, permissions in ROLES.items():
        if role != "admin":
            assert "staff.manage" not in permissions
