"""Generic record engine over the declarations.

Create, update and transition share one path: parse at the boundary,
authorise the seat, re-read inside the write transaction, enforce
references, uniqueness and lifecycle, then audit. Domain hooks may
add invariants but never bypass this path.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from typing import Any

from solarline import audit, declarations, errors, permissions, store, validation
from solarline.config import DEFAULT_CONFIG, DomainConfig

Hook = Callable[[store.Store, declarations.Entity, store.Row, str], None]

_PARSERS: dict[str, Callable[[str, str], Any]] = {
    "text": validation.parse_text,
    "int": validation.parse_int,
    "cents": validation.parse_cents,
    "bp": validation.parse_bp,
    "date": validation.parse_date,
    "bool": validation.parse_bool,
}


class Catalog:
    """Registry of declared entities, keyed by CLI name."""

    def __init__(self) -> None:
        self._entities: dict[str, declarations.Entity] = {}
        self._hooks: dict[str, list[Hook]] = {}
        self._transition_hooks: dict[tuple[str, str], list[Hook]] = {}

    def register(self, entity: declarations.Entity) -> declarations.Entity:
        if entity.name in self._entities:
            raise ValueError(f"duplicate entity {entity.name}")
        self._entities[entity.name] = entity
        return entity

    def on_create(self, entity_name: str, hook: Hook) -> None:
        self._hooks.setdefault(entity_name, []).append(hook)

    def unique_hook(
        self,
        entity_name: str,
        fields: tuple[str, ...],
        clash_states: tuple[str, ...] | None,
        code: str,
        message: str,
    ) -> Hook:
        """Hook refusing a second record matching ``fields`` in clash states.

        Identifiers come only from the declared entity and its field
        names, validated here; values stay bound parameters and the
        state set travels as one JSON parameter.
        """
        entity = self.get(entity_name)
        declared = {field.name for field in entity.fields}
        unknown = [name for name in fields if name not in declared]
        if unknown:
            raise ValueError(f"{entity_name} has no field {unknown[0]}")
        if clash_states is not None:
            bad = [state for state in clash_states if state not in entity.states]
            if bad:
                raise ValueError(f"{entity_name} has no state {bad[0]}")
        clauses = " AND ".join(f"{name} = ?" for name in fields)
        state_clause = ""
        if clash_states is not None:
            state_clause = " AND state IN (SELECT value FROM json_each(?))"
        sql = f"SELECT id FROM {entity.table} WHERE {clauses}{state_clause} AND id != ? LIMIT 1"

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            params: list[Any] = [row[name] for name in fields]
            if clash_states is not None:
                params.append(json.dumps(list(clash_states)))
            params.append(row["id"])
            clash = store.query_one(sql, tuple(params))
            if clash is not None:
                raise errors.RefusalError(code, message.format_map({**row, "id": clash["id"]}))

        return hook

    def unique_on_create(
        self,
        entity_name: str,
        fields: tuple[str, ...],
        clash_states: tuple[str, ...] | None,
        code: str,
        message: str,
    ) -> None:
        """Register a uniqueness invariant checked on create and update."""
        self.on_create(
            entity_name, self.unique_hook(entity_name, fields, clash_states, code, message)
        )

    @staticmethod
    def ordered_hook(
        earlier: str, later: str, code: str, message: str, *, allow_equal: bool = False
    ) -> Hook:
        """Hook refusing a record whose later field precedes its earlier."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            if row[later] < row[earlier] or (not allow_equal and row[later] == row[earlier]):
                raise errors.RefusalError(code, message)

        return hook

    @staticmethod
    def cap_hook(field: str, cap_field: str, code: str, message: str) -> Hook:
        """Hook refusing a field above its stated cap field."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            if int(row[field]) > int(row[cap_field]):
                raise errors.RefusalError(code, message)

        return hook

    @staticmethod
    def product_total_hook(quantity: str, price: str, total: str, code: str) -> Hook:
        """Hook refusing a line total that is not quantity times price."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            expected = int(row[quantity]) * int(row[price])
            if int(row[total]) != expected:
                raise errors.RefusalError(
                    code, f"line total {row[total]} != quantity*price {expected}"
                )

        return hook

    @staticmethod
    def sum_total_hook(parts: tuple[str, ...], total: str, code: str, label: str) -> Hook:
        """Hook refusing a total that is not the sum of its parts."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            expected = sum(int(row[part]) for part in parts)
            if int(row[total]) != expected:
                raise errors.RefusalError(
                    code, f"{label} {row[total]} != {'+'.join(parts)} {expected}"
                )

        return hook

    @staticmethod
    def positive_hook(field: str, code: str, message: str) -> Hook:
        """Hook refusing a field that is not at least one."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            if int(row[field]) < 1:
                raise errors.RefusalError(code, message)

        return hook

    @staticmethod
    def flag_hook(field: str, code: str, message: str) -> Hook:
        """Hook refusing a record whose required flag is not set."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            if not row[field]:
                raise errors.RefusalError(code, message)

        return hook

    @staticmethod
    def differ_hook(first: str, second: str, code: str, message: str) -> Hook:
        """Hook refusing a record whose two fields name the same thing."""

        def hook(
            store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
        ) -> None:
            if str(row[first]) == str(row[second]):
                raise errors.RefusalError(code, message)

        return hook

    def hooks_for(self, entity_name: str) -> list[Hook]:
        return list(self._hooks.get(entity_name, ()))

    def on_transition(self, entity_name: str, target: str, hook: Hook) -> None:
        self._transition_hooks.setdefault((entity_name, target), []).append(hook)

    def transition_hooks_for(self, entity_name: str, target: str) -> list[Hook]:
        return list(self._transition_hooks.get((entity_name, target), ()))

    def get(self, name: str) -> declarations.Entity:
        entity = self._entities.get(name)
        if entity is None:
            raise errors.InputError("unknown_entity", f"unknown entity: {name}")
        return entity

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._entities))

    def entities(self) -> tuple[declarations.Entity, ...]:
        return tuple(self._entities[name] for name in self.names())


def parse_value(field: declarations.Field, raw: str) -> Any:
    if field.kind == "ref":
        return validation.parse_code(field.name, raw)
    if field.kind == "enum":
        value = validation.parse_text(field.name, raw)
        if value not in field.choices:
            allowed = ", ".join(field.choices)
            raise errors.InputError("bad_value", f"{field.name} must be one of: {allowed}")
        return value
    value = _PARSERS[field.kind](field.name, raw)
    if isinstance(value, int) and not isinstance(value, bool):
        validation.check_range(field.name, value, field.minimum, field.maximum)
    if field.kind == "bool":
        return 1 if value else 0
    return value


def parse_values(
    entity: declarations.Entity, raw: Mapping[str, str], *, partial: bool
) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for key, item in raw.items():
        field = entity.field_named(key)
        if field is None:
            raise errors.unknown_field(key)
        values[key] = parse_value(field, item)
    if not partial:
        for field in entity.fields:
            if field.required and field.name not in values:
                raise errors.missing_field(field.name)
    return values


class Engine:
    """Record operations bound to one store and catalog."""

    def __init__(
        self, store: store.Store, catalog: Catalog, config: DomainConfig = DEFAULT_CONFIG
    ) -> None:
        self.store = store
        self.catalog = catalog
        self.config = config

    def _check_refs(self, entity: declarations.Entity, values: Mapping[str, Any]) -> None:
        """Batch reference checks: one query per target table."""
        wanted: dict[str, list[tuple[str, str]]] = {}
        for field in entity.fields:
            if field.kind != "ref" or field.name not in values:
                continue
            target = self.catalog.get(str(field.ref))
            wanted.setdefault(target.table, []).append((target.name, str(values[field.name])))
        for table, refs in wanted.items():
            found = {
                str(row["id"]) for row in self.store.fetch_many(table, [rid for _, rid in refs])
            }
            for target_name, record_id in refs:
                if record_id not in found:
                    raise errors.not_found(target_name, record_id)

    def _check_unique(
        self, entity: declarations.Entity, values: Mapping[str, Any], exclude_id: str | None
    ) -> None:
        for field in entity.fields:
            if not field.unique or field.name not in values:
                continue
            sql = f"SELECT id FROM {entity.table} WHERE {field.name} = ? AND (? IS NULL OR id != ?)"
            clash = self.store.query_one(sql, (values[field.name], exclude_id, exclude_id))
            if clash is not None:
                raise errors.ConflictError(
                    "duplicate_value",
                    f"{entity.name} {field.name} already used by {clash['id']}",
                )

    def create(
        self, entity_name: str, record_id: str, raw: Mapping[str, str], actor: str
    ) -> store.Row:
        entity = self.catalog.get(entity_name)
        actor = audit.require_actor(actor)
        permissions.authorize(self.store, actor, entity.create_permission)
        record_id = validation.parse_code("id", record_id)
        values = parse_values(entity, raw, partial=False)
        with self.store.transaction():
            if self.store.fetch(entity.table, record_id) is not None:
                raise errors.ConflictError("duplicate_id", f"{entity.name} {record_id} exists")
            self._check_refs(entity, values)
            self._check_unique(entity, values, exclude_id=None)
            stamp = audit.now_iso()
            row: store.Row = {
                "id": record_id,
                "state": entity.initial_state,
                **{f.name: values.get(f.name) for f in entity.fields},
                "created_by": actor,
                "created_at": stamp,
                "updated_at": stamp,
            }
            for hook in self.catalog.hooks_for(entity.name):
                hook(self.store, entity, row, actor)
            self.store.insert_row(entity.table, row)
            audit.record(
                self.store, actor, entity.name, record_id, "create", {"state": row["state"]}
            )
        return self.show(entity_name, record_id, actor)

    def update(
        self, entity_name: str, record_id: str, raw: Mapping[str, str], actor: str
    ) -> store.Row:
        entity = self.catalog.get(entity_name)
        actor = audit.require_actor(actor)
        permissions.authorize(self.store, actor, entity.update_permission)
        values = parse_values(entity, raw, partial=True)
        if not values:
            raise errors.InputError("bad_value", "nothing to update")
        for name in values:
            if name in entity.readonly_fields:
                raise errors.RefusalError("readonly_field", f"{name} cannot be updated")
        with self.store.transaction():
            current = self.store.fetch_required(entity.table, record_id)
            if entity.is_terminal(str(current["state"])):
                raise errors.RefusalError(
                    "terminal_state",
                    f"{entity.name} {record_id} is {current['state']} and cannot be updated",
                )
            self._check_refs(entity, values)
            self._check_unique(entity, values, exclude_id=record_id)
            values["updated_at"] = audit.now_iso()
            self.store.update_row(entity.table, record_id, values)
            merged = self.store.fetch_required(entity.table, record_id)
            for hook in self.catalog.hooks_for(entity.name):
                hook(self.store, entity, merged, actor)
            changed = {k: v for k, v in values.items() if k != "updated_at"}
            audit.record(self.store, actor, entity.name, record_id, "update", changed)
        return self.show(entity_name, record_id, actor)

    def transition(self, entity_name: str, record_id: str, target: str, actor: str) -> store.Row:
        entity = self.catalog.get(entity_name)
        actor = audit.require_actor(actor)
        permissions.authorize(self.store, actor, entity.manage_permission)
        if target not in entity.states:
            raise errors.InputError("bad_value", f"unknown state {target} for {entity.name}")
        with self.store.transaction():
            current = self.store.fetch_required(entity.table, record_id)
            state = str(current["state"])
            if target not in entity.allowed_from(state):
                raise errors.RefusalError(
                    "bad_transition",
                    f"{entity.name} cannot move {state} -> {target}",
                )
            for hook in self.catalog.transition_hooks_for(entity.name, target):
                hook(self.store, entity, current, actor)
            self.store.update_row(
                entity.table, record_id, {"state": target, "updated_at": audit.now_iso()}
            )
            audit.record(
                self.store,
                actor,
                entity.name,
                record_id,
                "transition",
                {"from": state, "to": target},
            )
        return self.show(entity_name, record_id, actor)

    def show(self, entity_name: str, record_id: str, actor: str | None) -> store.Row:
        entity = self.catalog.get(entity_name)
        permissions.authorize_read(self.store, actor)
        return self.store.fetch_required(entity.table, record_id)

    def list(
        self,
        entity_name: str,
        actor: str | None,
        state: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[store.Row]:
        entity = self.catalog.get(entity_name)
        permissions.authorize_read(self.store, actor)
        if state is not None and state not in entity.states:
            raise errors.InputError("bad_value", f"unknown state {state} for {entity.name}")
        if limit < 1 or limit > 1000:
            raise errors.InputError("bad_value", "limit must be between 1 and 1000")
        if offset < 0:
            raise errors.InputError("bad_value", "offset must not be negative")
        return self.store.list_rows(entity.table, state, limit, offset)
