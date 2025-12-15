"""
Water operations: Panel washing water, borehole abstraction, runoff sampling and tank
levels keep water use permitted.
"""

from __future__ import annotations

from solarline import declarations

WASH_WATER_RECORD = declarations.chain(
    "ops",
    name="wash_water_record",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:washed_on", "int:litres", "int:permitted_litres", "int:modules"
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "washed_on"),
    summary_fields=("site_id", "washed_on", "litres", "permitted_litres"),
    unique_fields=("site_id", "washed_on"),
)

BOREHOLE_ABSTRACTION = declarations.chain(
    "ops",
    name="borehole_abstraction",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:recorded_on", "int:cubic_metres", "int:limit_m3", "text:meter_ref"
    ),
    states=("recorded", "reported", "closed"),
    readonly_fields=("site_id", "recorded_on"),
    summary_fields=("site_id", "recorded_on", "cubic_metres", "limit_m3"),
    unique_fields=("meter_ref", "recorded_on"),
)

RUNOFF_SAMPLE = declarations.chain(
    "engineering",
    name="runoff_sample",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:sampled_on",
        "int:sediment_mg_l",
        "int:limit_mg_l",
        "enum:verdict:pass|fail",
    ),
    states=("taken", "analysed", "reported"),
    readonly_fields=("site_id", "sampled_on"),
    summary_fields=("site_id", "sampled_on", "sediment_mg_l", "limit_mg_l"),
    unique_fields=("site_id", "sampled_on"),
)

WATER_TANK_LEVEL = declarations.chain(
    "ops",
    name="water_tank_level",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:measured_on", "bp:level_bp", "bp:minimum_bp", "text:tank_ref"
    ),
    states=("measured", "reviewed", "closed"),
    readonly_fields=("site_id", "measured_on"),
    summary_fields=("site_id", "measured_on", "level_bp", "minimum_bp"),
    unique_fields=("tank_ref", "measured_on"),
)

ENTITIES = (WASH_WATER_RECORD, BOREHOLE_ABSTRACTION, RUNOFF_SAMPLE, WATER_TANK_LEVEL)
