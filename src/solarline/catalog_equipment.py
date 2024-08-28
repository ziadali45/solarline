"""Equipment catalogue: panels, inverters and batteries on offer."""

from __future__ import annotations

from solarline import declarations

PANEL_MODEL = declarations.seated_linear(
    "engineering",
    name="panel_model",
    fields=(
        declarations.text("manufacturer"),
        declarations.text("model_code", unique=True),
        declarations.integer("watt_peak", minimum=1),
        declarations.integer("area_cm2", minimum=1),
        declarations.bp("efficiency_bp"),
        declarations.integer("voc_mv", minimum=1),
        declarations.integer("isc_ma", minimum=1),
        declarations.cents("unit_price_cents", minimum=0),
        declarations.integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    summary_fields=("manufacturer", "model_code", "watt_peak"),
)

INVERTER_MODEL = declarations.seated_linear(
    "engineering",
    name="inverter_model",
    fields=(
        declarations.text("manufacturer"),
        declarations.text("model_code", unique=True),
        declarations.integer("rated_w", minimum=1),
        declarations.integer("max_dc_v", minimum=1),
        declarations.integer("mppt_count", minimum=1),
        declarations.bp("peak_efficiency_bp"),
        declarations.enum("phase", ("single", "three")),
        declarations.cents("unit_price_cents", minimum=0),
        declarations.integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    summary_fields=("manufacturer", "model_code", "rated_w"),
)

BATTERY_MODEL = declarations.seated_linear(
    "engineering",
    name="battery_model",
    fields=(
        declarations.text("manufacturer"),
        declarations.text("model_code", unique=True),
        declarations.integer("capacity_wh", minimum=1),
        declarations.integer("max_discharge_w", minimum=1),
        declarations.bp("depth_of_discharge_bp"),
        declarations.integer("cycle_life", minimum=1),
        declarations.enum("chemistry", ("lfp", "nmc", "lead_acid", "sodium")),
        declarations.cents("unit_price_cents", minimum=0),
        declarations.integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    summary_fields=("manufacturer", "model_code", "capacity_wh"),
)


ENTITIES = (
    PANEL_MODEL,
    INVERTER_MODEL,
    BATTERY_MODEL,
)
