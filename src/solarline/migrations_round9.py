"""Literal migration DDL, round-nine era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

__all__ = ["MIGRATIONS_ROUND9", "entity_tables"]

MIGRATIONS_ROUND9: list[Migration] = []
