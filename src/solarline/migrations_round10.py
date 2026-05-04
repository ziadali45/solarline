"""Literal migration DDL, round-ten era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

__all__ = ["MIGRATIONS_ROUND10", "entity_tables"]

MIGRATIONS_ROUND10: list[Migration] = [
    (
        97,
        entity_tables(
            "snow_load_review_record site_id>site load_kg_m2:i load_limit_kg_m2:i assessed_on:t "
            "method:t",
            "snow_clearing_round site_id>site rows_cleared:i rows_planned:i due_on:t cost_cents:i",
            "ice_dam_inspection site_id>site dams_found:i dams_allowed:i inspected_on:t "
            "inspector:t",
            "meltwater_drainage_check site_id>site channels_clear:i channels_total:i "
            "checked_on:t route_ref:t",
            "winter_yield_review site_id>site yield_bp:i yield_floor_bp:i reviewed_on:t "
            "snow_days:i",
        ),
    ),
]
