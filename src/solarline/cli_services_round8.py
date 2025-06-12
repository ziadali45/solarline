"""Round 8 service command declarations, merged by cli_services."""

from __future__ import annotations

from typing import Any

ROUND8_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {}

ROUND8_PARSER_SPECS: dict[
    str, tuple[str, tuple[str, ...], tuple[str, ...], dict[str, int], tuple[str, ...]]
] = {}
