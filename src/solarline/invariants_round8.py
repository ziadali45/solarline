"""Round-eight uniqueness invariants, declared on each entity.

The identifying fields live in the catalog declaration; this
registry turns them into create-time uniqueness hooks re-read
inside the write lock, with every non-terminal state clashing.
"""

from __future__ import annotations

from solarline import engine


def register(catalog: engine.Catalog) -> None:
    """Register uniqueness hooks for entities declaring unique fields."""
    for entity in catalog.entities():
        if not entity.unique_fields:
            continue
        label = entity.name.replace("_", " ")
        catalog.unique_on_create(
            entity.name,
            entity.unique_fields,
            entity.states[:-1],
            f"duplicate_{entity.name}",
            f"{label} already recorded as {{id}}",
        )
