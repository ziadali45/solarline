"""Access book: tracks, laydown capacity, movements and loads."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def access_book(store: store.Store, as_of: str) -> Book:
    """Track ratings, laydown use, booked movements, abnormal loads."""
    tracks = store.query(
        """
        SELECT surface, COUNT(*) AS tracks,
               COALESCE(SUM(length_m), 0) AS length_m,
               MAX(load_rating_kg) AS max_load_rating_kg
        FROM access_track WHERE state IN ('built', 'in_use')
        GROUP BY surface ORDER BY surface
        """
    )
    laydown = store.query(
        "SELECT id, site_id, name, capacity_m2, used_m2, state "
        "FROM laydown_area WHERE state IN ('available', 'full') ORDER BY name"
    )
    capacity = sum(int(row["capacity_m2"]) for row in laydown)
    used = sum(int(row["used_m2"]) for row in laydown)
    movements = store.query(
        """
        SELECT booked_on, COUNT(*) AS movements,
               COALESCE(SUM(vehicle_kg), 0) AS vehicle_kg
        FROM delivery_booking
        WHERE state != 'cancelled' AND booked_on >= ?
        GROUP BY booked_on ORDER BY booked_on
        """,
        (validation.parse_date("as_of", as_of),),
    )
    loads = store.aggregate(
        "SELECT COUNT(*) AS loads, "
        "SUM(CASE WHEN state = 'moved' THEN 1 ELSE 0 END) AS moved, "
        "COALESCE(MAX(mass_kg), 0) AS heaviest_kg "
        "FROM abnormal_load WHERE state != 'cancelled'"
    )
    plans = store.aggregate(
        "SELECT COUNT(*) AS plans, "
        "SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved "
        "FROM traffic_management_plan"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "tracks_by_surface": tracks,
        "laydown": laydown,
        "laydown_used_bp": validation.ratio_bp("used", used, "capacity", capacity),
        "upcoming_movements": movements,
        "abnormal_loads_moved": validation.int_or_zero(loads, "moved"),
        "heaviest_load_kg": validation.int_or_zero(loads, "heaviest_kg"),
        "traffic_plans_approved": validation.int_or_zero(plans, "approved"),
    }
