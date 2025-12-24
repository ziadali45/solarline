"""Field operations reporting book: cleaning recovery, vegetation risk."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def fieldops_book(store: store.Store, as_of: str) -> Book:
    """Cleaning visits by state with measured recovery, surveys due."""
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
        (validation.parse_date("as_of", as_of),),
    )
    vegetation = store.query(
        "SELECT id, site_id, action, shading_loss_bp, next_survey_on "
        "FROM vegetation_survey WHERE state IN ('issued', 'action_open') "
        "ORDER BY shading_loss_bp DESC"
    )
    due = store.aggregate(
        "SELECT COUNT(*) AS n FROM vegetation_survey "
        "WHERE state != 'cancelled' AND next_survey_on < ?",
        (validation.parse_date("as_of", as_of),),
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "completed_visits": validation.int_or_zero(cleaning, "visits"),
        "cleaning_cost_cents": validation.int_or_zero(cleaning, "cost_cents"),
        "water_litres": validation.int_or_zero(cleaning, "water_litres"),
        "avg_soiling_recovery_bp": validation.int_or_zero(recovery, "avg_bp"),
        "overdue_cleaning": overdue,
        "open_vegetation": vegetation,
        "vegetation_surveys_due": validation.int_or_zero(due, "n"),
    }
