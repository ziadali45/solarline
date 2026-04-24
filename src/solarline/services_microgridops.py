"""
Microgrid operations workflows: Islanding tests, dispatch schedules and
resynchronisation keep islandable arrays dependable.
"""

from __future__ import annotations

from solarline import workflow

pass_islanding_test_record = workflow.field_gate(
    "engineering.manage islanding_test_record booked passed island_load_kw > "
    "island_capacity_kw island_load_over_capacity|island load above island "
    "capacity"
)

dispatch_microgrid_dispatch_schedule = workflow.field_gate(
    "ops.manage microgrid_dispatch_schedule scheduled dispatched "
    "genset_kw_scheduled > genset_kw_available "
    "genset_dispatch_over_available|genset kilowatts scheduled above kilowatts "
    "available"
)

reconcile_community_load_metering = workflow.field_gate(
    "commercial.manage community_load_metering open reconciled "
    "households_metered < households_connected households_unmetered|households "
    "metered below households connected"
)

synchronise_grid_resynchronisation_test = workflow.field_gate(
    "ops.manage grid_resynchronisation_test scheduled synchronised "
    "resync_seconds > resync_limit_seconds resync_too_slow|resynchronisation "
    "slower than the limit"
)

certify_diesel_displacement_account = workflow.field_gate(
    "finance.manage diesel_displacement_account draft certified "
    "diesel_litres_displaced > diesel_litres_baseline "
    "diesel_displaced_over_baseline|diesel litres displaced above baseline "
    "litres"
)
