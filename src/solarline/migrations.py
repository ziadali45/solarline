"""Migration registry assembled from era modules, append-only."""

from __future__ import annotations

from solarline.migrations_core import MIGRATIONS_CORE, Migration
from solarline.migrations_ops import MIGRATIONS_OPS
from solarline.migrations_round2 import MIGRATIONS_ROUND2
from solarline.migrations_round3 import MIGRATIONS_ROUND3
from solarline.migrations_round4 import MIGRATIONS_ROUND4
from solarline.migrations_round5 import MIGRATIONS_ROUND5
from solarline.migrations_round7 import MIGRATIONS_ROUND7
from solarline.migrations_round7b import MIGRATIONS_ROUND7B
from solarline.migrations_round8 import MIGRATIONS_ROUND8
from solarline.migrations_round8b import MIGRATIONS_ROUND8B
from solarline.migrations_round8c import MIGRATIONS_ROUND8C
from solarline.migrations_round9 import MIGRATIONS_ROUND9
from solarline.migrations_round10 import MIGRATIONS_ROUND10

__all__ = ["MIGRATIONS", "Migration"]

MIGRATIONS: list[Migration] = [
    *MIGRATIONS_CORE,
    *MIGRATIONS_OPS,
    *MIGRATIONS_ROUND2,
    *MIGRATIONS_ROUND3,
    *MIGRATIONS_ROUND4,
    *MIGRATIONS_ROUND5,
    *MIGRATIONS_ROUND7,
    *MIGRATIONS_ROUND7B,
    *MIGRATIONS_ROUND8,
    *MIGRATIONS_ROUND8B,
    *MIGRATIONS_ROUND8C,
    *MIGRATIONS_ROUND9,
    *MIGRATIONS_ROUND10,
]
