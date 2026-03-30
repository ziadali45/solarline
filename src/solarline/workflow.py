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


def gated_transition(
    engine: engine.Engine,
    actor: str,
    permission: str,
    entity: str,
    record_id: str,
    from_state: str,
    to_state: str,
    refusal: object,
    code: str,
    message: str,
) -> store.Row:
    """Transition when a row predicate holds, else refuse by code.

    ``refusal`` is a callable taking the fetched row and returning
    True when the move must be refused; the check and the move
    share one authorised write transaction.
    """
    with guarded(engine, actor, permission) as checked:
        row = fetch_in_state(engine, entity, record_id, from_state, f"{entity}_not_{from_state}")
        if refusal(row):  # type: ignore[operator]
            raise errors.RefusalError(code, message)
        return engine.transition(entity, record_id, to_state, checked)


def gate(
    permission: str,
    entity: str,
    from_state: str,
    to_state: str,
    refusal: object,
    code: str,
    message: str,
) -> object:
    """Build a workflow gate function from its stated terms."""

    def run(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
        return gated_transition(
            engine,
            actor,
            permission,
            entity,
            record_id,
            from_state,
            to_state,
            refusal,
            code,
            message,
        )

    run.__doc__ = f"Move a {entity.replace('_', ' ')} to {to_state} when its terms hold."
    run.gate = True  # type: ignore[attr-defined]
    return run


_FIELD_OPS = {
    "<": lambda actual, expected: actual < expected,
    "<=": lambda actual, expected: actual <= expected,
    ">": lambda actual, expected: actual > expected,
    ">=": lambda actual, expected: actual >= expected,
    "==": lambda actual, expected: actual == expected,
    "!=": lambda actual, expected: actual != expected,
}


def field_gate(spec: str) -> object:
    """Workflow gate from a compact field-comparison spec.

    The spec is ``permission entity from to actual op expected code``
    followed by ``|message``; the gate refuses when the row's actual
    field compares to its expected field by the stated operator.
    Unknown operators raise ``ValueError`` at declaration time.
    """
    head, _, message = spec.partition("|")
    permission, entity, from_state, to_state, actual, op, expected, code = head.split()
    if op not in _FIELD_OPS:
        raise ValueError(f"unknown field gate operator {op!r} in {spec!r}")
    compare = _FIELD_OPS[op]
    return gate(
        permission,
        entity,
        from_state,
        to_state,
        lambda row: compare(int(row[actual]), int(row[expected])),
        code,
        message,
    )
