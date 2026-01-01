"""Calculator registry: every arithmetic module, reachable from the CLI.

Domain arithmetic lives in ``*_math`` modules as pure exact-integer
functions.  This registry discovers them by package scan, so a new
module is callable through ``solarline calc`` in the same commit
that adds it, with no second list to keep in step.  Arguments are
parsed as whole numbers at the boundary; unknown modules,
functions and arities are typed refusals, never guesses.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil
from collections.abc import Callable
from types import ModuleType

import solarline
from solarline import errors, validation

Calculator = Callable[..., int | None]


def _modules() -> dict[str, ModuleType]:
    found: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(solarline.__path__):
        if info.name.endswith("_math"):
            found[info.name] = importlib.import_module(f"solarline.{info.name}")
    return found


def module_names() -> list[str]:
    """Sorted arithmetic module names available to the calculator."""
    return sorted(_modules())


def function_names(module_name: str) -> list[str]:
    """Sorted public calculator functions in one module."""
    module = _modules().get(module_name)
    if module is None:
        raise errors.InputError("bad_value", f"unknown calculator module {module_name}")
    return sorted(
        name
        for name, function in inspect.getmembers(module, inspect.isfunction)
        if function.__module__ == module.__name__ and not name.startswith("_")
    )


def _resolve(module_name: str, function_name: str) -> Calculator:
    module = _modules().get(module_name)
    if module is None:
        raise errors.InputError("bad_value", f"unknown calculator module {module_name}")
    if function_name not in function_names(module_name):
        raise errors.InputError("bad_value", f"unknown calculator {module_name}.{function_name}")
    function: Calculator = getattr(module, function_name)
    return function


def describe(module_name: str, function_name: str) -> dict[str, object]:
    """Parameter names and summary for one calculator function."""
    function = _resolve(module_name, function_name)
    return {
        "module": module_name,
        "function": function_name,
        "parameters": list(inspect.signature(function).parameters),
        "summary": inspect.getdoc(function) or "",
    }


def run(module_name: str, function_name: str, raw_values: list[str]) -> dict[str, object]:
    """Parse whole-number arguments and evaluate one calculator.

    The result keeps ``None`` for genuinely unknown shares rather
    than fabricating a zero, matching the arithmetic modules.
    """
    function = _resolve(module_name, function_name)
    parameters = list(inspect.signature(function).parameters)
    if len(raw_values) != len(parameters):
        raise errors.InputError(
            "bad_value",
            f"{module_name}.{function_name} takes {len(parameters)} values"
            f" ({', '.join(parameters)}), got {len(raw_values)}",
        )
    values = [
        validation.parse_int(parameter, raw)
        for parameter, raw in zip(parameters, raw_values, strict=True)
    ]
    return {
        "module": module_name,
        "function": function_name,
        "inputs": dict(zip(parameters, values, strict=True)),
        "result": function(*values),
    }
