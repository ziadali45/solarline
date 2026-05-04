"""
Snow operations workflows: Snow load checks, clearing rounds and melt reviews keep
winter yield honest.
"""

from __future__ import annotations

from solarline import workflow

accept_snow_load_review_record = workflow.field_gate(
    "engineering.manage snow_load_review_record draft accepted load_kg_m2 > "
    "load_limit_kg_m2 snow_load_over_limit|snow load above the assessed limit"
)

complete_snow_clearing_round = workflow.field_gate(
    "ops.manage snow_clearing_round scheduled completed rows_cleared < "
    "rows_planned snow_clearing_short|rows cleared below rows planned"
)

pass_ice_dam_inspection = workflow.field_gate(
    "ops.manage ice_dam_inspection planned passed dams_found > dams_allowed "
    "ice_dams_over|ice dams above the allowed count"
)

verify_meltwater_drainage_check = workflow.field_gate(
    "ops.manage meltwater_drainage_check planned verified channels_clear < "
    "channels_total meltwater_channels_blocked|meltwater channels below total "
    "clear"
)

accept_winter_yield_review = workflow.field_gate(
    "engineering.manage winter_yield_review draft accepted yield_bp < "
    "yield_floor_bp winter_yield_below_floor|winter yield below the review floor"
)
