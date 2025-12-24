"""Dispatch books: executed energy, revenue and schedule utilisation."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def dispatch_book(store: store.Store, as_of: str) -> Book:
    """Executed dispatch by direction with revenue and success rate."""
    by_direction = store.query(
        """
        SELECT direction, COUNT(*) AS events,
               COALESCE(SUM(energy_wh), 0) AS energy_wh,
               COALESCE(SUM(revenue_cents), 0) AS revenue_cents
        FROM dispatch_event
        WHERE state = 'executed' AND event_on <= ?
        GROUP BY direction ORDER BY direction
        """,
        (validation.parse_date("as_of", as_of),),
    )
    outcomes = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'executed' THEN 1 ELSE 0 END) AS done, "
        "SUM(CASE WHEN state IN ('executed', 'failed', 'curtailed') THEN 1 ELSE 0 END) "
        "AS finished FROM dispatch_event WHERE event_on <= ?",
        (validation.parse_date("as_of", as_of),),
    )
    done = validation.int_or_zero(outcomes, "done")
    finished = validation.int_or_zero(outcomes, "finished")
    active = store.query(
        "SELECT id, site_id, strategy, valid_until, reserve_floor_bp "
        "FROM dispatch_schedule WHERE state = 'active' ORDER BY valid_until"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_direction": by_direction,
        "execution_rate_bp": validation.ratio_bp("executed", done, "finished", finished),
        "active_schedules": active,
    }
