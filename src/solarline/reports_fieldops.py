"""Field operations reporting book: cleaning recovery, vegetation risk."""

from __future__ import annotations

from typing import Any

from solarline import validation
from solarline.store import Store

Book = dict[str, Any]


def fieldops_book(store: Store, as_of: str) -> Book:
    """Cleaning visits by state with measured recovery, surveys due."""
    day = validation.parse_date("as_of", as_of)
    cleaning = store.aggregate(
        "SELECT COUNT(*) AS visits, "
        "COALESCE(SUM(cost_cents), 0) AS cost_cents, "
        "COALESCE(SUM(water_litres), 0) AS water_litres "
        "FROM cleaning_visit WHERE state IN ('completed', 'verified')"
    )
    recovery = store.aggregate(
        "SELECT COALESCE(AVG(soiling_before_bp - soiling_after_bp), 0) AS avg_bp "
        "FROM cleaning_visit "
        "WHERE state IN ('completed', 'verified') AND soiling_after_bp IS NOT NULL"
    )
    overdue = store.query(
        "SELECT id, site_id, scheduled_on, method FROM cleaning_visit "
        "WHERE state IN ('scheduled', 'in_progress') AND scheduled_on < ? "
        "ORDER BY scheduled_on",
        (day,),
    )
    vegetation = store.query(
        "SELECT id, site_id, action, shading_loss_bp, next_survey_on "
        "FROM vegetation_survey WHERE state IN ('issued', 'action_open') "
        "ORDER BY shading_loss_bp DESC"
    )
    due = store.aggregate(
        "SELECT COUNT(*) AS n FROM vegetation_survey "
        "WHERE state != 'cancelled' AND next_survey_on < ?",
        (day,),
    )
    return {
        "as_of": day,
        "completed_visits": int(cleaning.get("visits") or 0),
        "cleaning_cost_cents": int(cleaning.get("cost_cents") or 0),
        "water_litres": int(cleaning.get("water_litres") or 0),
        "avg_soiling_recovery_bp": int(recovery.get("avg_bp") or 0),
        "overdue_cleaning": overdue,
        "open_vegetation": vegetation,
        "vegetation_surveys_due": int(due.get("n") or 0),
    }
