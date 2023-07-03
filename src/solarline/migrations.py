"""Migration registry assembled from era modules, append-only."""

from __future__ import annotations

from solarline.migrations_core import MIGRATIONS_CORE, Migration
from solarline.migrations_ops import MIGRATIONS_OPS

__all__ = ["MIGRATIONS", "Migration"]

MIGRATIONS: list[Migration] = [*MIGRATIONS_CORE, *MIGRATIONS_OPS]
