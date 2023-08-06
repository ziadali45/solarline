"""Operations reporting books: crews, projects and assignments."""

from __future__ import annotations

from typing import Any

from solarline.store import Store
from solarline.validation import parse_date

Book = dict[str, Any]


def crew_book(store: Store, as_of: str) -> Book:
    """Crew capacity and booked assignment load at the as-of date."""
    day = parse_date("as_of", as_of)
    crews = store.query(
        """
        SELECT c.id AS crew_id, c.name, c.specialism, c.size, c.state,
               COUNT(a.id) AS assignments
        FROM crew c
        LEFT JOIN assignment a
          ON a.crew_id = c.id AND a.state IN ('booked', 'on_site')
        GROUP BY c.id ORDER BY c.name
        """
    )
    active = store.aggregate(
        "SELECT COALESCE(SUM(size), 0) AS people FROM crew WHERE state = 'active'"
    )
    return {
        "as_of": day,
        "crews": crews,
        "active_people": int(active.get("people") or 0),
    }


def project_book(store: Store, as_of: str) -> Book:
    """Project pipeline: capacity, budget and progress by state."""
    day = parse_date("as_of", as_of)
    by_state = store.query(
        """
        SELECT state, COUNT(*) AS projects,
               COALESCE(SUM(capacity_w), 0) AS capacity_w,
               COALESCE(SUM(budget_cents), 0) AS budget_cents,
               COALESCE(AVG(progress_bp), 0) AS avg_progress_bp
        FROM project WHERE state != 'cancelled'
        GROUP BY state ORDER BY state
        """
    )
    overdue = store.query(
        "SELECT id, site_id, planned_finish, progress_bp FROM project "
        "WHERE state NOT IN ('complete', 'cancelled') AND planned_finish < ? "
        "ORDER BY planned_finish",
        (day,),
    )
    return {"as_of": day, "by_state": by_state, "overdue_projects": overdue}
