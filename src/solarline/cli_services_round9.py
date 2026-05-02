"""Round 9 service command declarations, merged by cli_services.

Commands are derived from the gate functions each services module
declares: the command name is the function name hyphenated, every
gate takes one record id, and the parser label is the name spaced.
"""

from __future__ import annotations

import importlib
from typing import Any

_NAMES: tuple[str, ...] = (
    "services_thermalops",
    "services_trackerops",
    "services_cableops",
    "services_earthingops",
    "services_lightningops",
    "services_floodops",
    "services_seismicops",
    "services_windops",
    "services_hailops",
    "services_cleaningops",
    "services_vegetationops",
    "services_imageryops",
    "services_scadaops",
    "services_settlementops",
    "services_exportops",
    "services_capacityops",
    "services_reserveops",
    "services_ancillaryops",
    "services_offsetops",
    "services_recyclingops",
    "services_decommissioningops",
    "services_retrofitops",
    "services_microgridops",
)

_MODULES = [importlib.import_module(f"solarline.{name}") for name in _NAMES]

_GATES = {
    name.replace("_", "-"): func
    for module in _MODULES
    for name, func in vars(module).items()
    if callable(func) and getattr(func, "gate", False) is True
}

ROUND9_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    command: (func, ("record_id",)) for command, func in _GATES.items()
}

ROUND9_PARSER_SPECS: dict[str, tuple[Any, ...]] = {
    command: (command.replace("-", " "), ("record_id",), (), {}, ()) for command in _GATES
}
