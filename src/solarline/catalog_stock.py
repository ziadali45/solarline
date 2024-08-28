"""Spare parts and stock movements for O&M work."""

from __future__ import annotations

from solarline import declarations

SPARE_PART = declarations.Entity(
    name="spare_part",
    fields=(
        declarations.text("sku", unique=True),
        declarations.text("description"),
        declarations.enum(
            "category", ("panel", "inverter", "battery", "connector", "cable", "mounting", "other")
        ),
        declarations.integer("reorder_level", minimum=0),
        declarations.cents("unit_cost_cents", minimum=0),
    ),
    states=("stocked", "discontinued"),
    transitions={"stocked": ("discontinued",), "discontinued": ("stocked",)},
    summary_fields=("sku", "description", "reorder_level"),
)

STOCK_MOVEMENT = declarations.Entity(
    name="stock_movement",
    fields=(
        declarations.ref("part_id", "spare_part"),
        declarations.enum("kind", ("receipt", "issue", "return", "adjustment", "write_off")),
        declarations.integer("quantity_delta"),
        declarations.day("moved_on"),
        declarations.ref("site_id", "site", required=False),
        declarations.text("reference", required=False),
    ),
    states=("recorded", "verified", "reversed"),
    transitions={
        "recorded": ("verified", "reversed"),
        "verified": ("reversed",),
        "reversed": (),
    },
    readonly_fields=("part_id", "quantity_delta"),
    summary_fields=("part_id", "kind", "quantity_delta"),
)


ENTITIES = (
    SPARE_PART,
    STOCK_MOVEMENT,
)
