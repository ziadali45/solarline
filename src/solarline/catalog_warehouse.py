"""
Warehouse and stores: Pallets, locations and cycle counts keep spares findable when a
site is down.
"""

from __future__ import annotations

from solarline import declarations

WAREHOUSE_LOCATION = declarations.chain(
    "ops",
    name="warehouse_location",
    fields=(
        declarations.text("code"),
        declarations.text("zone"),
        declarations.integer("capacity_pallets", minimum=0),
        declarations.integer("used_pallets", minimum=0),
    ),
    states=("active", "full", "closed"),
    readonly_fields=("code", "zone"),
    summary_fields=("code", "zone", "capacity_pallets", "used_pallets"),
    unique_fields=("code",),
)

CYCLE_COUNT = declarations.chain(
    "ops",
    name="cycle_count",
    fields=(
        declarations.text("location_code"),
        declarations.day("counted_on"),
        declarations.integer("expected_units", minimum=0),
        declarations.integer("counted_units", minimum=0),
        declarations.text("counter"),
    ),
    states=("planned", "counted", "reconciled"),
    readonly_fields=("location_code", "counted_on"),
    summary_fields=("location_code", "counted_on", "expected_units", "counted_units"),
    unique_fields=("location_code", "counted_on"),
)

PALLET_RECORD = declarations.chain(
    "ops",
    name="pallet_record",
    fields=(
        declarations.text("pallet_ref"),
        declarations.text("location_code"),
        declarations.integer("weight_kg", minimum=0),
        declarations.integer("rated_kg", minimum=0),
        declarations.text("contents"),
    ),
    states=("stored", "picked", "shipped", "returned"),
    readonly_fields=("pallet_ref", "location_code"),
    summary_fields=("pallet_ref", "location_code", "weight_kg", "rated_kg"),
    unique_fields=("pallet_ref",),
)

GOODS_ISSUE = declarations.chain(
    "ops",
    name="goods_issue",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("part_ref"),
        declarations.integer("quantity", minimum=0),
        declarations.integer("stock_before", minimum=0),
        declarations.day("issued_on"),
    ),
    states=("requested", "issued", "returned"),
    readonly_fields=("site_id", "part_ref"),
    summary_fields=("site_id", "part_ref", "quantity", "stock_before"),
    unique_fields=("site_id", "part_ref", "issued_on"),
)

ENTITIES = (WAREHOUSE_LOCATION, CYCLE_COUNT, PALLET_RECORD, GOODS_ISSUE)
