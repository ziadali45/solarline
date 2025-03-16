"""Access workflows: movement limits and load ratings enforced.

A delivery books only inside the approved traffic plan's daily
movement limit and vehicle mass cap, an abnormal load moves only
with an escort stated, and laydown usage never exceeds capacity.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def approved_plan(engine: engine.Engine, site_id: str) -> store.Row | None:
    """The approved traffic plan for a site, if one is in force."""
    return engine.store.query_one(
        "SELECT * FROM traffic_management_plan "
        "WHERE site_id = ? AND state = 'approved' ORDER BY approved_on DESC LIMIT 1",
        (site_id,),
    )


def book_delivery(
    engine: engine.Engine,
    booking_id: str,
    site_id: str,
    supplier: str,
    booked_on: str,
    vehicle_kg: int,
    load_ref: str,
    actor: str,
) -> store.Row:
    """Book a delivery inside the traffic plan limits for that day."""
    day = validation.parse_date("booked_on", booked_on)
    validation.require_non_negative("vehicle_kg", vehicle_kg)
    with workflow.guarded(engine, actor, "ops.write") as actor:
        plan = approved_plan(engine, site_id)
        if plan is None:
            raise errors.RefusalError(
                "no_traffic_plan", "no approved traffic management plan for this site"
            )
        if vehicle_kg > int(plan["max_vehicle_kg"]):
            raise errors.RefusalError(
                "vehicle_over_plan_mass",
                f"vehicle {vehicle_kg}kg over plan cap {plan['max_vehicle_kg']}kg",
            )
        movements = engine.store.aggregate(
            "SELECT COUNT(*) AS n FROM delivery_booking "
            "WHERE site_id = ? AND booked_on = ? AND state != 'cancelled'",
            (site_id, day),
        )
        if int(movements.get("n") or 0) >= int(plan["max_movements_per_day"]):
            raise errors.RefusalError(
                "movement_limit_reached",
                f"daily movement limit {plan['max_movements_per_day']} reached",
            )
        return engine.create(
            "delivery_booking",
            booking_id,
            {
                "site_id": site_id,
                "supplier": supplier,
                "booked_on": day,
                "vehicle_kg": str(vehicle_kg),
                "load_ref": load_ref,
            },
            actor,
        )


def move_abnormal_load(engine: engine.Engine, load_id: str, actor: str) -> store.Row:
    """Move an approved abnormal load with its escort stated."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        load = workflow.fetch_in_state(
            engine, "abnormal_load", load_id, "approved", "load_not_approved"
        )
        if not str(load["escort_ref"] or "").strip():
            raise errors.RefusalError("load_no_escort", "abnormal load states no escort")
        track = engine.store.query_one(
            "SELECT MAX(load_rating_kg) AS rating FROM access_track "
            "WHERE site_id = ? AND state IN ('built', 'in_use')",
            (str(load["site_id"]),),
        )
        rating = track.get("rating") if track else None
        if rating is None:
            raise errors.RefusalError("no_rated_track", "no built access track rates this movement")
        return engine.transition("abnormal_load", load_id, "moved", actor)


def record_laydown_use(engine: engine.Engine, area_id: str, used_m2: int, actor: str) -> store.Row:
    """Record laydown usage, refusing beyond stated capacity."""
    validation.require_non_negative("used_m2", used_m2)
    with workflow.guarded(engine, actor, "ops.write") as actor:
        area = workflow.fetch_in_state(
            engine, "laydown_area", area_id, "available", "laydown_not_available"
        )
        if used_m2 > int(area["capacity_m2"]):
            raise errors.RefusalError(
                "laydown_over_capacity",
                f"usage {used_m2}m2 over capacity {area['capacity_m2']}m2",
            )
        updated = engine.update("laydown_area", area_id, {"used_m2": str(used_m2)}, actor)
        if used_m2 == int(area["capacity_m2"]):
            return engine.transition("laydown_area", area_id, "full", actor)
        return updated


def open_access_track(engine: engine.Engine, track_id: str, actor: str) -> store.Row:
    """Open a built track whose load rating is stated."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        track = workflow.fetch_in_state(
            engine, "access_track", track_id, "built", "track_not_built"
        )
        if int(track["load_rating_kg"]) <= 0 or int(track["length_m"]) <= 0:
            raise errors.RefusalError(
                "track_unrated", "access track states no length or load rating"
            )
        return engine.transition("access_track", track_id, "in_use", actor)
