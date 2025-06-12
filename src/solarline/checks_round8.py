"""Round-eight reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND8: tuple[Check, ...] = checks_from()
