"""Safety workflows: incident closure and training expiry sweep."""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.store import Row
from solarline.validation import parse_date


def close_incident(engine: Engine, incident_id: str, actor: str) -> Row:
    """Close an incident only once its actions are complete.

    An incident still reported or investigating cannot skip straight
    to closed: the lifecycle requires actions_open first, and this
    guard keeps severity minor/major handling honest.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    incident = engine.store.fetch("incident_report", incident_id)
    if incident is None:
        raise not_found("incident_report", incident_id)
    if incident["state"] != "actions_open":
        raise RefusalError(
            "incident_not_closable",
            f"incident {incident_id} is {incident['state']}, not actions_open",
        )
    return engine.transition("incident_report", incident_id, "closed", actor)


def expire_training(engine: Engine, as_of: str, actor: str) -> dict[str, object]:
    """Expire verified training records past their expiry date.

    Each record transitions in its own audited step inside one
    transaction, so a failure mid-sweep rolls the whole sweep back.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    day = parse_date("as_of", as_of)
    expired: list[str] = []
    with engine.store.transaction():
        rows = engine.store.query(
            "SELECT id FROM training_record "
            "WHERE state = 'verified' AND expires_on < ? ORDER BY id",
            (day,),
        )
        for row in rows:
            engine.transition("training_record", str(row["id"]), "expired", actor)
            expired.append(str(row["id"]))
    return {"as_of": day, "expired": expired, "count": len(expired)}
