"""Spare parts and stock movements for O&M work."""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, integer, ref, text
from solarline.engine import Catalog

SPARE_PART = Entity(
    name="spare_part",
    fields=(
        text("sku", unique=True),
        text("description"),
        enum("category", ("panel", "inverter", "battery", "connector", "cable", "mounting", "other")),
        integer("reorder_level", minimum=0),
        cents("unit_cost_cents", minimum=0),
    ),
    states=("stocked", "discontinued"),
    transitions={"stocked": ("discontinued",), "discontinued": ("stocked",)},
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    summary_fields=("sku", "description", "reorder_level"),
)

STOCK_MOVEMENT = Entity(
    name="stock_movement",
    fields=(
        ref("part_id", "spare_part"),
        enum("kind", ("receipt", "issue", "return", "adjustment", "write_off")),
        integer("quantity_delta"),
        day("moved_on"),
        ref("site_id", "site", required=False),
        text("reference", required=False),
    ),
    states=("recorded", "verified", "reversed"),
    transitions={
        "recorded": ("verified", "reversed"),
        "verified": ("reversed",),
        "reversed": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("part_id", "quantity_delta"),
    summary_fields=("part_id", "kind", "quantity_delta"),
)


def register(catalog: Catalog) -> None:
    catalog.register(SPARE_PART)
    catalog.register(STOCK_MOVEMENT)
