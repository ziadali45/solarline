"""Round 8 service command declarations, merged by cli_services.

Commands are derived from the gate functions each services module
declares: the command name is the function name hyphenated, every
gate takes one record id, and the parser label is the name spaced.
"""

from __future__ import annotations

import importlib
from typing import Any

_NAMES = (
    "services_assetops",
    "services_waterops",
    "services_evops",
    "services_batteryops",
    "services_commercialops",
    "services_safetyops",
    "services_panelops",
    "services_gridops",
    "services_landops",
    "services_billingops",
    "services_ecology",
    "services_inverterops",
    "services_academy",
    "services_carbon",
    "services_care",
    "services_design",
    "services_engagement",
    "services_fire",
    "services_fleetops",
    "services_gridcode",
    "services_legal",
    "services_logistics",
    "services_mounting",
    "services_roofing",
    "services_storm",
    "services_telemetryops",
    "services_trading",
    "services_treasury",
    "services_warehouse",
)

_MODULES = [importlib.import_module(f"solarline.{name}") for name in _NAMES]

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
