"""Diary deadline sources: one literal query per operational area.

Each source selects id, label and due_on for records falling due
on or before the diary day.  Queries are literal and bound; the
diary book in reports.py runs them in order.
"""

from __future__ import annotations

DIARY_SOURCES: list[tuple[str, str]] = []
