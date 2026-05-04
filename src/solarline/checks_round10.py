"""Round-ten reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

__all__ = ["CHECKS_ROUND10", "checks_from", "field_checks"]

CHECKS_ROUND10: tuple[Check, ...] = field_checks()
