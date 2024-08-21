"""Customer portal workflows: export generation and access expiry.

An export counts the underlying records for its period and stamps
a checksum over their ids, so the artefact a customer downloaded
can be reproduced and verified against the ledger later.
"""

from __future__ import annotations

import hashlib
import json

from solarline import audit, permissions, validation
from solarline.engine import Engine
from solarline.errors import RefusalError
from solarline.store import Row

# Export queries are scoped to the requesting customer (and site when
# given): one customer's export never contains another's record ids.
_KIND_QUERIES = {
    "generation": (
        "SELECT m.id FROM meter_reading m JOIN site s ON s.id = m.site_id "
        "WHERE s.customer_id = ? AND (? IS NULL OR m.site_id = ?) "
        "AND m.reading_on BETWEEN ? AND ? ORDER BY m.id"
    ),
    "billing": (
        "SELECT id FROM invoice WHERE customer_id = ? AND issued_on BETWEEN ? AND ? ORDER BY id"
    ),
    "maintenance": (
        "SELECT v.id FROM maintenance_visit v "
        "JOIN maintenance_plan p ON p.id = v.plan_id "
        "JOIN site s ON s.id = p.site_id "
        "WHERE s.customer_id = ? AND (? IS NULL OR p.site_id = ?) "
        "AND v.scheduled_on BETWEEN ? AND ? ORDER BY v.id"
    ),
    "documents": (
        "SELECT d.id FROM document d JOIN site s ON s.id = d.site_id "
        "WHERE s.customer_id = ? AND (? IS NULL OR d.site_id = ?) "
        "AND substr(d.created_at, 1, 10) BETWEEN ? AND ? ORDER BY d.id"
    ),
}


def generate_export(
    engine: Engine,
    export_id: str,
    customer_id: str,
    site_id: str | None,
    kind: str,
    period_start: str,
    period_end: str,
    generated_on: str,
    actor: str,
) -> Row:
    """Generate a portal export artefact over a stated period.

    Generation requires an active portal access for the customer;
    an inverted period is refused, never swapped into shape.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    start = validation.parse_date("period_start", period_start)
    end = validation.parse_date("period_end", period_end)
    if end < start:
        raise RefusalError("period_inverted", f"{end} is before {start}")
    if kind not in _KIND_QUERIES:
        raise RefusalError("unknown_export_kind", f"unknown export kind: {kind}")
    with engine.store.transaction():
        access = engine.store.aggregate(
            "SELECT COUNT(*) AS n FROM portal_access "
            "WHERE customer_id = ? AND state = 'active' AND expires_on >= ?",
            (customer_id, generated_on),
        )
        if int(access.get("n") or 0) == 0:
            raise RefusalError(
                "no_active_portal_access",
                f"customer {customer_id} has no active portal access",
            )
        rows = engine.store.query(_KIND_QUERIES[kind], (customer_id, site_id, site_id, start, end))
        checksum = hashlib.sha256(json.dumps([row["id"] for row in rows]).encode()).hexdigest()
        payload: dict[str, str] = {
            "customer_id": customer_id,
            "kind": kind,
            "period_start": start,
            "period_end": end,
            "row_count": str(len(rows)),
            "checksum": f"sha256:{checksum}",
            "generated_on": validation.parse_date("generated_on", generated_on),
        }
        if site_id:
            payload["site_id"] = site_id
        engine.create("portal_export", export_id, payload, actor)
        return engine.transition("portal_export", export_id, "generated", actor)


def expire_portal_access(engine: Engine, as_of: str, actor: str) -> dict[str, object]:
    """Expire active portal grants whose expiry date has passed."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    day = validation.parse_date("as_of", as_of)
    moved: list[str] = []
    with engine.store.transaction():
        rows = engine.store.query(
            "SELECT id FROM portal_access WHERE state = 'active' AND expires_on < ? ORDER BY id",
            (day,),
        )
        for row in rows:
            engine.transition("portal_access", str(row["id"]), "expired", actor)
            moved.append(str(row["id"]))
    return {"as_of": day, "expired": moved}
