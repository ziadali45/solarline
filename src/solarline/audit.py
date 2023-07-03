"""Audit trail: every mutation records who did it and what changed."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from solarline.errors import InputError
from solarline.store import Row, Store


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def require_actor(actor: str | None) -> str:
    if actor is None or not actor.strip():
        raise InputError("missing_actor", "an actor is required for every mutation")
    return actor.strip()


def record(
    store: Store,
    actor: str,
    entity: str,
    record_id: str,
    action: str,
    detail: dict[str, Any],
) -> None:
    store.insert_row(
        "audit_log",
        {
            "at": now_iso(),
            "actor": require_actor(actor),
            "entity": entity,
            "record_id": record_id,
            "action": action,
            "detail": json.dumps(detail, sort_keys=True),
        },
    )


def history(store: Store, entity: str | None, record_id: str | None, limit: int) -> list[Row]:
    sql = (
        "SELECT seq, at, actor, entity, record_id, action, detail FROM audit_log "
        "WHERE (? IS NULL OR entity = ?) AND (? IS NULL OR record_id = ?) "
        "ORDER BY seq DESC LIMIT ?"
    )
    rows = store.query(sql, (entity, entity, record_id, record_id, limit))
    for row in rows:
        row["detail"] = json.loads(str(row["detail"]))
    return rows
