"""Check declaration shape shared by every checks registry."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    """One reconciliation query returning offending rows."""

    name: str
    description: str
    sql: str
    needs_as_of: bool = False
