"""Environment book: habitat condition, actions, noise and glare."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def environment_book(store: store.Store, as_of: str) -> Book:
    """Habitat by kind, biodiversity delivery and receptor verdicts."""
    habitats = store.query(
        """
        SELECT habitat_kind, COUNT(*) AS surveys,
               SUM(CASE WHEN state = 'issued' THEN 1 ELSE 0 END) AS issued,
               COALESCE(SUM(species_count), 0) AS species,
               MIN(condition_bp) AS thinnest_condition_bp
        FROM habitat_survey GROUP BY habitat_kind ORDER BY habitat_kind
        """
    )
    actions = store.query(
        """
        SELECT action_kind, COUNT(*) AS actions,
               SUM(CASE WHEN state = 'completed' THEN 1 ELSE 0 END) AS completed,
               COALESCE(SUM(CASE WHEN state = 'completed'
                   THEN area_m2 ELSE 0 END), 0) AS delivered_area_m2
        FROM biodiversity_action GROUP BY action_kind ORDER BY action_kind
        """
    )
    overdue = store.query(
        "SELECT id, site_id, action_kind, due_on FROM biodiversity_action "
        "WHERE state IN ('planned', 'in_progress', 'overdue') AND due_on < ? "
        "ORDER BY due_on",
        (validation.parse_date("as_of", as_of),),
    )
    noise = store.aggregate(
        "SELECT COUNT(*) AS reported, "
        "SUM(CASE WHEN verdict = 'fail' THEN 1 ELSE 0 END) AS failed "
        "FROM noise_assessment WHERE state = 'reported'"
    )
    glare = store.aggregate(
        "SELECT COUNT(*) AS reported, "
        "SUM(CASE WHEN verdict = 'fail' THEN 1 ELSE 0 END) AS failed, "
        "COALESCE(SUM(minutes_per_year), 0) AS glare_minutes "
        "FROM glare_assessment WHERE state = 'reported'"
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS actions, "
        "SUM(CASE WHEN state = 'completed' THEN 1 ELSE 0 END) AS completed "
        "FROM biodiversity_action"
    )
    action_count = validation.int_or_zero(totals, "actions")
    completed = validation.int_or_zero(totals, "completed")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "habitats": habitats,
        "biodiversity": actions,
        "overdue_actions": overdue,
        "biodiversity_completed_bp": validation.ratio_bp(
            "completed", completed, "actions", action_count
        ),
        "noise_reported": validation.int_or_zero(noise, "reported"),
        "noise_failed": validation.int_or_zero(noise, "failed"),
        "glare_reported": validation.int_or_zero(glare, "reported"),
        "glare_failed": validation.int_or_zero(glare, "failed"),
        "glare_minutes_per_year": validation.int_or_zero(glare, "glare_minutes"),
    }
