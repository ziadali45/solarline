"""Literal migration DDL, round-nine era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

__all__ = ["MIGRATIONS_ROUND9", "entity_tables"]

MIGRATIONS_ROUND9: list[Migration] = [
    (
        74,
        entity_tables(
            "thermal_scan site_id>site hotspots:i hotspot_limit:i scanned_on:t camera_ref:t",
            "cooling_check site_id>site airflow_bp:i minimum_airflow_bp:i checked_on:t method:t",
            "heat_derating_review site_id>site derating_bp:i derating_limit_bp:i reviewed_on:t "
            "ambient_c:i",
            "junction_box_inspection site_id>site boxes_checked:i boxes_failed:i inspected_on:t "
            "inspector:t",
            "thermal_remediation site_id>site actions_done:i actions_required:i due_on:t "
            "cost_cents:i",
        ),
    ),
]
