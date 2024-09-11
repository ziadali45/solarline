"""Charging workflows: activation, session pricing and bay faults.

A session is priced from a stated tariff at completion: energy at
the per-kWh price plus idle time at the hourly idle fee, each
truncating toward zero separately so the two lines a driver sees
add to the amount recorded.  A charge point with an open session
cannot be faulted out from under the driver using it.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def activate_charge_point(engine: engine.Engine, charge_point_id: str, actor: str) -> store.Row:
    """Activate a planned charge point that states a real rated power."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        point = engine.store.fetch_required("charge_point", charge_point_id)
        if point["state"] != "planned":
            raise errors.RefusalError(
                "charge_point_not_planned", f"charge point {charge_point_id} is {point['state']}"
            )
        if int(point["rated_w"]) <= 0:
            raise errors.RefusalError(
                "charge_point_unrated", "rated power must be positive to activate"
            )
        return engine.transition("charge_point", charge_point_id, "active", actor)


def complete_session(
    engine: engine.Engine, session_id: str, tariff_id: str, actor: str
) -> store.Row:
    """Complete an open session, pricing energy and idle time from a tariff.

    The tariff must be active; pricing from a draft or superseded
    price would bill a driver at a rate nobody agreed to publish.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        session = engine.store.fetch_required("charging_session", session_id)
        if session["state"] != "open":
            raise errors.RefusalError(
                "session_not_open", f"session {session_id} is {session['state']}"
            )
        point = engine.store.fetch_required("charge_point", str(session["charge_point_id"]))
        if point["state"] != "active":
            raise errors.RefusalError(
                "charge_point_not_active", f"charge point {point['id']} is {point['state']}"
            )
        tariff = engine.store.fetch_required("charging_tariff", tariff_id)
        if tariff["state"] != "active":
            raise errors.RefusalError(
                "tariff_not_active", f"tariff {tariff_id} is {tariff['state']}"
            )
        energy_cents = int(session["energy_wh"]) * int(tariff["price_cents_per_kwh"]) // 1000
        idle_cents = int(session["idle_minutes"]) * int(tariff["idle_fee_cents_per_hour"]) // 60
        engine.update(
            "charging_session",
            session_id,
            {"amount_cents": validation.format_cents(energy_cents + idle_cents)},
            actor,
        )
        return engine.transition("charging_session", session_id, "completed", actor)


def bill_session(engine: engine.Engine, session_id: str, actor: str) -> store.Row:
    """Bill a completed session; an open session has no final amount."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        session = engine.store.fetch_required("charging_session", session_id)
        if session["state"] != "completed":
            raise errors.RefusalError(
                "session_not_completed", f"session {session_id} is {session['state']}"
            )
        return engine.transition("charging_session", session_id, "billed", actor)


def fault_charge_point(engine: engine.Engine, charge_point_id: str, actor: str) -> store.Row:
    """Fault an active charge point with no session still open on it."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        point = engine.store.fetch_required("charge_point", charge_point_id)
        if point["state"] != "active":
            raise errors.RefusalError(
                "charge_point_not_active", f"charge point {charge_point_id} is {point['state']}"
            )
        open_sessions = engine.store.query(
            "SELECT id FROM charging_session WHERE charge_point_id = ? AND state = 'open'",
            (charge_point_id,),
        )
        if open_sessions:
            raise errors.RefusalError(
                "charge_point_busy", f"{len(open_sessions)} session(s) still open on this point"
            )
        return engine.transition("charge_point", charge_point_id, "faulted", actor)


def restore_charge_point(engine: engine.Engine, charge_point_id: str, actor: str) -> store.Row:
    """Return a faulted charge point to active service."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        point = engine.store.fetch_required("charge_point", charge_point_id)
        if point["state"] != "faulted":
            raise errors.RefusalError(
                "charge_point_not_faulted", f"charge point {charge_point_id} is {point['state']}"
            )
        return engine.transition("charge_point", charge_point_id, "active", actor)


def activate_charging_tariff(engine: engine.Engine, tariff_id: str, actor: str) -> store.Row:
    """Activate a draft charging tariff, superseding its active namesake."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        tariff = engine.store.fetch_required("charging_tariff", tariff_id)
        if tariff["state"] != "draft":
            raise errors.RefusalError(
                "tariff_not_draft", f"tariff {tariff_id} is {tariff['state']}"
            )
        if str(tariff["valid_until"]) < str(tariff["valid_from"]):
            raise errors.RefusalError("tariff_period_inverted", "tariff ends before it starts")
        previous = engine.store.query(
            "SELECT id FROM charging_tariff WHERE name = ? AND state = 'active' AND id != ?",
            (str(tariff["name"]), tariff_id),
        )
        for row in previous:
            engine.transition("charging_tariff", str(row["id"]), "superseded", actor)
        return engine.transition("charging_tariff", tariff_id, "active", actor)
