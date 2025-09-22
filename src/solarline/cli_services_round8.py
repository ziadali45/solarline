"""Round 8 service command declarations, merged by cli_services.

Commands are derived from the gate functions each services module
declares: the command name is the function name hyphenated, every
gate takes one record id, and the parser label is the name spaced.
"""

from __future__ import annotations

from typing import Any

_MODULES = [v for k, v in globals().items() if k.startswith("services_")]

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
