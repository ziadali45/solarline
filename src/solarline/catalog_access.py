"""Site access and logistics: tracks, laydown, traffic, deliveries.

Construction traffic is a planning condition, not an afterthought.
Access tracks state their load rating, laydown areas their
capacity, traffic plans their movement limits, and every delivery
and abnormal load is booked against those limits.
"""

from __future__ import annotations

from solarline import declarations

ACCESS_TRACK = declarations.seated(
    "ops",
    name="access_track",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("name"),
        declarations.integer("length_m", minimum=0),
        declarations.integer("load_rating_kg", minimum=0),
        declarations.enum("surface", ("stone", "concrete", "grass_reinforced", "tarmac")),
        declarations.day("inspected_on"),
    ),
    states=("planned", "built", "in_use", "reinstated"),
    transitions={
        "planned": ("built",),
        "built": ("in_use",),
        "in_use": ("reinstated",),
        "reinstated": (),
    },
    readonly_fields=("site_id", "name"),
    summary_fields=("site_id", "name", "load_rating_kg", "surface"),
)

LAYDOWN_AREA = declarations.seated(
    "ops",
    name="laydown_area",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("name"),
        declarations.integer("capacity_m2", minimum=0),
        declarations.integer("used_m2", minimum=0),
        declarations.day("available_from"),
        declarations.day("available_until"),
    ),
    states=("planned", "available", "full", "released"),
    transitions={
        "planned": ("available",),
        "available": ("full", "released"),
        "full": ("available", "released"),
        "released": (),
    },
    readonly_fields=("site_id", "name"),
    summary_fields=("site_id", "name", "capacity_m2", "used_m2"),
)

TRAFFIC_MANAGEMENT_PLAN = declarations.seated(
    "engineering",
    name="traffic_management_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("max_movements_per_day", minimum=0),
        declarations.integer("max_vehicle_kg", minimum=0),
        declarations.text("route_ref"),
        declarations.day("approved_on"),
    ),
    states=("draft", "approved", "superseded"),
    transitions={
        "draft": ("approved",),
        "approved": ("superseded",),
        "superseded": (),
    },
    readonly_fields=("site_id", "route_ref"),
    summary_fields=("site_id", "max_movements_per_day", "max_vehicle_kg", "route_ref"),
)

DELIVERY_BOOKING = declarations.seated(
    "ops",
    name="delivery_booking",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("supplier"),
        declarations.day("booked_on"),
        declarations.integer("vehicle_kg", minimum=0),
        declarations.text("load_ref"),
    ),
    states=("booked", "arrived", "completed", "cancelled"),
    transitions={
        "booked": ("arrived", "cancelled"),
        "arrived": ("completed",),
        "completed": (),
        "cancelled": (),
    },
    readonly_fields=("site_id", "supplier", "booked_on"),
    summary_fields=("site_id", "supplier", "booked_on", "vehicle_kg"),
)

ABNORMAL_LOAD = declarations.seated(
    "ops",
    name="abnormal_load",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("load_ref"),
        declarations.integer("mass_kg", minimum=0),
        declarations.integer("length_m", minimum=0),
        declarations.day("movement_on"),
        declarations.text("escort_ref", required=False),
    ),
    states=("notified", "approved", "moved", "cancelled"),
    transitions={
        "notified": ("approved", "cancelled"),
        "approved": ("moved", "cancelled"),
        "moved": (),
        "cancelled": (),
    },
    readonly_fields=("site_id", "load_ref"),
    summary_fields=("site_id", "load_ref", "mass_kg", "movement_on"),
)

ENTITIES = (
    ACCESS_TRACK,
    LAYDOWN_AREA,
    TRAFFIC_MANAGEMENT_PLAN,
    DELIVERY_BOOKING,
    ABNORMAL_LOAD,
)
