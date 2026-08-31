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


def _field(
    name: str,
    kind: str,
    required: bool = True,
    minimum: int | None = None,
    maximum: int | None = None,
    unique: bool = False,
) -> Field:
    return Field(
        name,
        kind,
        required=required,
        minimum=minimum,
        maximum=maximum,
        unique=unique,
    )


def text(name: str, required: bool = True, unique: bool = False) -> Field:
    return _field(name, "text", required=required, unique=unique)


def integer(
    name: str,
    required: bool = True,
    minimum: int | None = None,
    maximum: int | None = None,
) -> Field:
    return _field(name, "int", required=required, minimum=minimum, maximum=maximum)


def cents(
    name: str,
    required: bool = True,
    minimum: int | None = None,
    maximum: int | None = None,
) -> Field:
    return _field(name, "cents", required=required, minimum=minimum, maximum=maximum)


def bp(name: str, required: bool = True) -> Field:
    return _field(name, "bp", required=required)


def day(name: str, required: bool = True) -> Field:
    return _field(name, "date", required=required)


def ref(name: str, target: str, required: bool = True) -> Field:
    return Field(name, "ref", required=required, ref=target)


def enum(name: str, choices: tuple[str, ...], required: bool = True) -> Field:
    return Field(name, "enum", required=required, choices=choices)


def boolean(name: str, required: bool = True) -> Field:
    return _field(name, "bool", required=required)


def field_spec(*specs: str) -> tuple[Field, ...]:
    """Fields from compact specs: ``kind:name`` plus ref/enum detail.

    Kinds are ref (``ref:site_id:site``), int, cents, bp, day,
    bool, text and enum (``enum:verdict:pass|fail``). Integer and
    cents fields are non-negative, matching the explicit form.
    """
    fields = []
    for spec in specs:
        kind, name, *detail = spec.split(":")
        if kind == "ref":
            fields.append(ref(name, detail[0]))
        elif kind == "enum":
            fields.append(enum(name, tuple(detail[0].split("|"))))
        elif kind == "int":
            fields.append(integer(name, minimum=0))
        elif kind == "cents":
            fields.append(cents(name, minimum=0))
        elif kind == "bp":
            fields.append(bp(name))
        elif kind == "day":
            fields.append(day(name))
        elif kind == "bool":
            fields.append(boolean(name))
        elif kind == "text":
            fields.append(text(name))
        else:
            raise ValueError(f"unknown field kind {kind!r} in {spec!r}")
    return tuple(fields)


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
    unique_fields: tuple[str, ...] = ()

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

    @property
    def terminal_states(self) -> tuple[str, ...]:
        """States a declared lifecycle cannot leave.

        Only entities that declare transitions have terminal states:
        a descriptive record with no lifecycle stays editable, while
        a finished or cancelled record is frozen against updates.
        """
        if not self.transitions:
            return ()
        return tuple(
            state
            for state in self.states
            if state != self.initial_state and not self.allowed_from(state)
        )

    def is_terminal(self, state: str) -> bool:
        return state in self.terminal_states

    def columns(self) -> tuple[str, ...]:
        base = ("id", "state")
        declared = tuple(item.name for item in self.fields)
        stamps = ("created_by", "created_at", "updated_at")
        return base + declared + stamps


def linear(
    name: str,
    states: tuple[str, ...],
    fields: tuple[Field, ...],
    create_permission: str = "ops.write",
    update_permission: str = "ops.write",
    manage_permission: str = "ops.manage",
    readonly_fields: tuple[str, ...] = (),
    summary_fields: tuple[str, ...] = (),
) -> Entity:
    """Entity whose lifecycle walks ``states`` in order, plus cancel."""
    transitions: dict[str, tuple[str, ...]] = {}
    for current, following in pairwise(states):
        transitions[current] = (following, "cancelled")
    transitions[states[-1]] = ()
    transitions["cancelled"] = ()
    return Entity(
        name=name,
        fields=fields,
        states=(*states, "cancelled"),
        transitions=transitions,
        create_permission=create_permission,
        update_permission=update_permission,
        manage_permission=manage_permission,
        readonly_fields=readonly_fields,
        summary_fields=summary_fields,
    )


VALIDITY_STATES: tuple[str, ...] = ("draft", "active", "superseded", "expired")
"""Lifecycle for validity-window records such as tariffs."""

VALIDITY_TRANSITIONS: dict[str, tuple[str, ...]] = {
    "draft": ("active", "expired"),
    "active": ("superseded", "expired"),
    "superseded": (),
    "expired": (),
}

SEATS: dict[str, tuple[str, str]] = {
    "ops": ("ops.write", "ops.manage"),
    "engineering": ("engineering.write", "engineering.manage"),
    "commercial": ("commercial.write", "commercial.manage"),
    "finance": ("finance.write", "finance.manage"),
}


def seated(
    seat: str,
    name: str,
    fields: tuple[Field, ...],
    states: tuple[str, ...],
    transitions: dict[str, tuple[str, ...]] | None = None,
    readonly_fields: tuple[str, ...] = (),
    summary_fields: tuple[str, ...] = (),
    unique_fields: tuple[str, ...] = (),
) -> Entity:
    """Entity whose create/update/manage seats follow one discipline."""
    write, manage = SEATS[seat]
    return Entity(
        name=name,
        fields=fields,
        states=states,
        transitions=transitions or {},
        create_permission=write,
        update_permission=write,
        manage_permission=manage,
        readonly_fields=readonly_fields,
        summary_fields=summary_fields,
        unique_fields=unique_fields,
    )


def seated_linear(
    seat: str,
    name: str,
    states: tuple[str, ...],
    fields: tuple[Field, ...],
    readonly_fields: tuple[str, ...] = (),
    summary_fields: tuple[str, ...] = (),
) -> Entity:
    write, manage = SEATS[seat]
    return linear(
        name,
        states,
        fields,
        create_permission=write,
        update_permission=write,
        manage_permission=manage,
        readonly_fields=readonly_fields,
        summary_fields=summary_fields,
    )


def chain(
    seat: str,
    name: str,
    fields: tuple[Field, ...],
    states: tuple[str, ...],
    readonly_fields: tuple[str, ...] = (),
    summary_fields: tuple[str, ...] = (),
    unique_fields: tuple[str, ...] = (),
) -> Entity:
    """Seated entity whose lifecycle walks ``states`` in order.

    Unlike ``linear`` no cancelled state is added: the declared
    states are the whole lifecycle, each moving only to the next.
    """
    transitions: dict[str, tuple[str, ...]] = {
        current: (following,) for current, following in pairwise(states)
    }
    transitions[states[-1]] = ()
    return seated(
        seat,
        name=name,
        fields=fields,
        states=states,
        transitions=transitions,
        readonly_fields=readonly_fields,
        summary_fields=summary_fields,
        unique_fields=unique_fields,
    )


def site_chain(
    seat: str,
    name: str,
    measures: tuple[str, str, str, str],
    states: tuple[str, str, str],
) -> Entity:
    """Site-scoped measurement record: two measures, a day, a note.

    The site reference leads the fields; the first measure is the
    recorded actual and stays readonly, the day anchors the summary
    and the one-record-per-site-per-day uniqueness rule.
    """
    names = tuple(spec.split(":")[1] for spec in measures)
    return chain(
        seat,
        name=name,
        fields=field_spec("ref:site_id:site", *measures),
        states=states,
        readonly_fields=("site_id", names[0]),
        summary_fields=("site_id", names[0], names[1], names[2]),
        unique_fields=("site_id", names[2]),
    )
