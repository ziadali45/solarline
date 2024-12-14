"""Shared service-workflow guards: actor, seat and state checks.

Every cross-record workflow starts the same way: a named actor, a
seat permission, one write transaction, and a record in the state
the workflow expects.  Stating that once keeps each service about
its own rules instead of the ceremony around them.
"""

from __future__ import annotations

import contextlib
from collections.abc import Iterator

from solarline import audit, engine, errors, permissions, store


@contextlib.contextmanager
def guarded(engine: engine.Engine, actor: str, permission: str) -> Iterator[str]:
    """Yield the checked actor inside one authorised write transaction."""
    checked = audit.require_actor(actor)
    permissions.authorize(engine.store, checked, permission)
    with engine.store.transaction():
        yield checked


def require_state(row: store.Row, label: str, state: str, code: str) -> store.Row:
    """Return the row when it is in ``state``, else refuse by code."""
    if row["state"] != state:
        raise errors.RefusalError(code, f"{label} {row['id']} is {row['state']}")
    return row


def fetch_in_state(
    engine: engine.Engine, entity: str, record_id: str, state: str, code: str
) -> store.Row:
    """Fetch a record and require its lifecycle state in one step."""
    row = engine.store.fetch_required(entity, record_id)
    return require_state(row, entity.replace("_", " "), state, code)
