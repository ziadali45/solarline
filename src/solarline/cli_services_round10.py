"""Round 10 service command declarations, merged by cli_services.

Commands are derived from the gate functions each services module
declares: the command name is the function name hyphenated, every
gate takes one record id, and the parser label is the name spaced.
"""

from __future__ import annotations

import importlib
from typing import Any

_NAMES: tuple[str, ...] = (
    "services_snowops",
    "services_corrosionops",
    "services_pestops",
    "services_harmonicsops",
    "services_insulationops",
    "services_connectorops",
    "services_switchgearops",
    "services_transformerops",
    "services_relayops",
    "services_commsops",
    "services_sensorops",
    "services_ivcurveops",
    "services_degradationops",
    "services_securityops",
    "services_fencingops",
    "services_erosionops",
    "services_ventilationops",
    "services_generatorops",
    "services_lockoutops",
    "services_snaggingops",
    "services_privacyops",
    "services_customsops",
    "services_stocktakeops",
    "services_liaisonops",
    "services_wasteops",
    "services_competencyops",
    "services_archiveops",
    "services_leaseops",
    "services_drainageops",
    "services_accessops",
    "services_heritageops",
    "services_noiseops",
    "services_glareops",
)

_MODULES = [importlib.import_module(f"solarline.{name}") for name in _NAMES]

_GATES = {
    name.replace("_", "-"): func
    for module in _MODULES
    for name, func in vars(module).items()
    if callable(func) and getattr(func, "gate", False) is True
}

ROUND10_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    command: (func, ("record_id",)) for command, func in _GATES.items()
}

ROUND10_PARSER_SPECS: dict[str, tuple[Any, ...]] = {
    command: (command.replace("-", " "), ("record_id",), (), {}, ()) for command in _GATES
}
