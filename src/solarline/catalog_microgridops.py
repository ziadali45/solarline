"""
Microgrid operations: Islanding tests, dispatch schedules and resynchronisation keep
islandable arrays dependable.
"""

from __future__ import annotations

from solarline import declarations

ISLANDING_TEST_RECORD = declarations.chain(
    "engineering",
    name="islanding_test_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:island_load_kw",
        "int:island_capacity_kw",
        "day:tested_on",
        "text:islanding_switch_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "island_load_kw"),
    summary_fields=("site_id", "island_load_kw", "island_capacity_kw", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

MICROGRID_DISPATCH_SCHEDULE = declarations.chain(
    "ops",
    name="microgrid_dispatch_schedule",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:genset_kw_scheduled",
        "int:genset_kw_available",
        "day:scheduled_on",
        "bp:battery_soc_bp",
    ),
    states=("scheduled", "dispatched", "closed"),
    readonly_fields=("site_id", "genset_kw_scheduled"),
    summary_fields=("site_id", "genset_kw_scheduled", "genset_kw_available", "scheduled_on"),
    unique_fields=("site_id", "scheduled_on"),
)

COMMUNITY_LOAD_METERING = declarations.chain(
    "commercial",
    name="community_load_metering",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:households_metered",
        "int:households_connected",
        "day:metered_on",
        "cents:community_tariff_cents",
    ),
    states=("open", "reconciled", "closed"),
    readonly_fields=("customer_id", "households_metered"),
    summary_fields=("customer_id", "households_metered", "households_connected", "metered_on"),
    unique_fields=("customer_id", "metered_on"),
)

GRID_RESYNCHRONISATION_TEST = declarations.chain(
    "ops",
    name="grid_resynchronisation_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:resync_seconds",
        "int:resync_limit_seconds",
        "day:due_on",
        "text:protection_relay_ref",
    ),
    states=("scheduled", "synchronised", "closed"),
    readonly_fields=("site_id", "resync_seconds"),
    summary_fields=("site_id", "resync_seconds", "resync_limit_seconds", "due_on"),
    unique_fields=("site_id", "due_on"),
)

DIESEL_DISPLACEMENT_ACCOUNT = declarations.chain(
    "finance",
    name="diesel_displacement_account",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:diesel_litres_displaced",
        "int:diesel_litres_baseline",
        "day:accounted_on",
        "cents:diesel_saving_cents",
    ),
    states=("draft", "certified", "filed"),
    readonly_fields=("site_id", "diesel_litres_displaced"),
    summary_fields=("site_id", "diesel_litres_displaced", "diesel_litres_baseline", "accounted_on"),
    unique_fields=("site_id", "accounted_on"),
)

ENTITIES = (
    ISLANDING_TEST_RECORD,
    MICROGRID_DISPATCH_SCHEDULE,
    COMMUNITY_LOAD_METERING,
    GRID_RESYNCHRONISATION_TEST,
    DIESEL_DISPLACEMENT_ACCOUNT,
)
