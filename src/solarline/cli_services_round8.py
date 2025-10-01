"""Round 8 service command declarations, merged by cli_services.

Commands are derived from the gate functions each services module
declares: the command name is the function name hyphenated, every
gate takes one record id, and the parser label is the name spaced.
"""

from __future__ import annotations

from typing import Any

from solarline import (
    services_academy,
    services_carbon,
    services_care,
    services_design,
    services_engagement,
    services_fire,
    services_fleetops,
    services_gridcode,
    services_legal,
    services_logistics,
    services_mounting,
    services_roofing,
    services_storm,
    services_telemetryops,
    services_trading,
    services_treasury,
    services_warehouse,
)

_MODULES = [
    services_academy,
    services_carbon,
    services_care,
    services_design,
    services_engagement,
    services_fire,
    services_fleetops,
    services_gridcode,
    services_legal,
    services_logistics,
    services_mounting,
    services_roofing,
    services_storm,
    services_telemetryops,
    services_trading,
    services_treasury,
    services_warehouse,
]

_GATES = {
    name.replace("_", "-"): func
    for module in _MODULES
    for name, func in vars(module).items()
    if callable(func) and getattr(func, "gate", False) is True
}

ROUND8_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    command: (func, ("record_id",)) for command, func in _GATES.items()
}

ROUND8_PARSER_SPECS: dict[str, tuple[Any, ...]] = {
    command: (command.replace("-", " "), ("record_id",), (), {}, ()) for command in _GATES
}
