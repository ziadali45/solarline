"""
Warehouse and stores: Pallets, locations and cycle counts keep spares findable when a
site is down.
"""

from __future__ import annotations

from solarline import declarations

WAREHOUSE_LOCATION = declarations.chain(
    "ops",
    name="warehouse_location",
    fields=declarations.field_spec(
        "text:code", "text:zone", "int:capacity_pallets", "int:used_pallets"
    ),
    states=("active", "full", "closed"),
    readonly_fields=("code", "zone"),
    summary_fields=("code", "zone", "capacity_pallets", "used_pallets"),
    unique_fields=("code",),
)

CYCLE_COUNT = declarations.chain(
    "ops",
    name="cycle_count",
    fields=declarations.field_spec(
        "text:location_code",
        "day:counted_on",
        "int:expected_units",
        "int:counted_units",
        "text:counter",
    ),
    states=("planned", "counted", "reconciled"),
    readonly_fields=("location_code", "counted_on"),
    summary_fields=("location_code", "counted_on", "expected_units", "counted_units"),
    unique_fields=("location_code", "counted_on"),
)

PALLET_RECORD = declarations.chain(
    "ops",
    name="pallet_record",
    fields=declarations.field_spec(
        "text:pallet_ref", "text:location_code", "int:weight_kg", "int:rated_kg", "text:contents"
    ),
    states=("stored", "picked", "shipped", "returned"),
    readonly_fields=("pallet_ref", "location_code"),
    summary_fields=("pallet_ref", "location_code", "weight_kg", "rated_kg"),
    unique_fields=("pallet_ref",),
)

GOODS_ISSUE = declarations.chain(
    "ops",
    name="goods_issue",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:part_ref", "int:quantity", "int:stock_before", "day:issued_on"
    ),
    states=("requested", "issued", "returned"),
    readonly_fields=("site_id", "part_ref"),
    summary_fields=("site_id", "part_ref", "quantity", "stock_before"),
    unique_fields=("site_id", "part_ref", "issued_on"),
)

ENTITIES = (WAREHOUSE_LOCATION, CYCLE_COUNT, PALLET_RECORD, GOODS_ISSUE)
