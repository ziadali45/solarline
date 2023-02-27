"""Entity declarations: the single home for record shape knowledge.

Each operational area declares its entities as data. The store, engine
and CLI are generated from these declarations, so a field, state or
permission is stated once and enforced everywhere.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import pairwise

KINDS = ("text", "int", "cents", "bp", "date", "ref", "enum", "bool")


@dataclass(frozen=True)
class Field:
    """One stored attribute of an entity."""

    name: str
    kind: str = "text"
    required: bool = True
    ref: str | None = None
    choices: tuple[str, ...] = ()
    minimum: int | None = None
    maximum: int | None = None
    unique: bool = False

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"unknown field kind {self.kind!r}")
        if self.kind == "ref" and not self.ref:
            raise ValueError(f"ref field {self.name} needs a target entity")
        if self.kind == "enum" and not self.choices:
            raise ValueError(f"enum field {self.name} needs choices")


def text(name: str, **kw: object) -> Field:
    return Field(name, "text", **kw)  # type: ignore[arg-type]


def integer(name: str, **kw: object) -> Field:
    return Field(name, "int", **kw)  # type: ignore[arg-type]


def cents(name: str, **kw: object) -> Field:
    return Field(name, "cents", **kw)  # type: ignore[arg-type]


def bp(name: str, **kw: object) -> Field:
    return Field(name, "bp", **kw)  # type: ignore[arg-type]


def day(name: str, **kw: object) -> Field:
    return Field(name, "date", **kw)  # type: ignore[arg-type]


def ref(name: str, target: str, **kw: object) -> Field:
    return Field(name, "ref", ref=target, **kw)  # type: ignore[arg-type]


def enum(name: str, choices: tuple[str, ...], **kw: object) -> Field:
    return Field(name, "enum", choices=choices, **kw)  # type: ignore[arg-type]


def boolean(name: str, **kw: object) -> Field:
    return Field(name, "bool", **kw)  # type: ignore[arg-type]


@dataclass(frozen=True)
class Entity:
    """A record type with lifecycle states and seat permissions."""

    name: str
    fields: tuple[Field, ...]
    states: tuple[str, ...]
    transitions: dict[str, tuple[str, ...]] = field(default_factory=dict)
    create_permission: str = "ops.write"
    update_permission: str = "ops.write"
    manage_permission: str = "ops.manage"
    readonly_fields: tuple[str, ...] = ()
    summary_fields: tuple[str, ...] = ()

    @property
    def table(self) -> str:
        return self.name.replace("-", "_")

    @property
    def initial_state(self) -> str:
        return self.states[0]

    def field_named(self, name: str) -> Field | None:
        for item in self.fields:
            if item.name == name:
                return item
        return None

    def allowed_from(self, state: str) -> tuple[str, ...]:
        return self.transitions.get(state, ())

    def columns(self) -> tuple[str, ...]:
        base = ("id", "state")
        declared = tuple(item.name for item in self.fields)
        stamps = ("created_by", "created_at", "updated_at")
        return base + declared + stamps


def linear(name: str, states: tuple[str, ...], **kw: object) -> Entity:
    """Entity whose lifecycle walks ``states`` in order, plus cancel."""
    transitions: dict[str, tuple[str, ...]] = {}
    for current, following in pairwise(states):
        transitions[current] = (following, "cancelled")
    transitions[states[-1]] = ()
    all_states = (*states, "cancelled")
    transitions["cancelled"] = ()
    return Entity(name=name, states=all_states, transitions=transitions, **kw)  # type: ignore[arg-type]


SEATS: dict[str, tuple[str, str]] = {
    "ops": ("ops.write", "ops.manage"),
    "engineering": ("engineering.write", "engineering.manage"),
    "commercial": ("commercial.write", "commercial.manage"),
    "finance": ("finance.write", "finance.manage"),
}


def seated(seat: str, **kw: object) -> Entity:
    """Entity whose create/update/manage seats follow one discipline."""
    write, manage = SEATS[seat]
    return Entity(
        create_permission=write,
        update_permission=write,
        manage_permission=manage,
        **kw,  # type: ignore[arg-type]
    )


def seated_linear(seat: str, **kw: object) -> Entity:
    write, manage = SEATS[seat]
    return linear(
        create_permission=write,
        update_permission=write,
        manage_permission=manage,
        **kw,
    )
