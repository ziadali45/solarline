"""Environment book: habitat condition, actions, noise and glare."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def environment_book(store: store.Store, as_of: str) -> Book:
    """Habitat by kind, biodiversity delivery and receptor verdicts."""
    day = validation.parse_date("as_of", as_of)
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
        (day,),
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
    action_count = int(totals.get("actions") or 0)
    completed = int(totals.get("completed") or 0)
    return {
        "as_of": day,
        "habitats": habitats,
        "biodiversity": actions,
        "overdue_actions": overdue,
        "biodiversity_completed_bp": validation.ratio_bp(
            "completed", completed, "actions", action_count
        ),
        "noise_reported": int(noise.get("reported") or 0),
        "noise_failed": int(noise.get("failed") or 0),
        "glare_reported": int(glare.get("reported") or 0),
        "glare_failed": int(glare.get("failed") or 0),
        "glare_minutes_per_year": int(glare.get("glare_minutes") or 0),
    }
