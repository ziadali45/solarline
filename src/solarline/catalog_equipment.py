"""Equipment catalogue: panels, inverters and batteries on offer."""

from __future__ import annotations

from solarline.declarations import bp, cents, enum, integer, linear, text
from solarline.engine import Catalog

PANEL_MODEL = linear(
    name="panel_model",
    fields=(
        text("manufacturer"),
        text("model_code", unique=True),
        integer("watt_peak", minimum=1),
        integer("area_cm2", minimum=1),
        bp("efficiency_bp"),
        integer("voc_mv", minimum=1),
        integer("isc_ma", minimum=1),
        cents("unit_price_cents", minimum=0),
        integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    summary_fields=("manufacturer", "model_code", "watt_peak"),
)

INVERTER_MODEL = linear(
    name="inverter_model",
    fields=(
        text("manufacturer"),
        text("model_code", unique=True),
        integer("rated_w", minimum=1),
        integer("max_dc_v", minimum=1),
        integer("mppt_count", minimum=1),
        bp("peak_efficiency_bp"),
        enum("phase", ("single", "three")),
        cents("unit_price_cents", minimum=0),
        integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    summary_fields=("manufacturer", "model_code", "rated_w"),
)

BATTERY_MODEL = linear(
    name="battery_model",
    fields=(
        text("manufacturer"),
        text("model_code", unique=True),
        integer("capacity_wh", minimum=1),
        integer("max_discharge_w", minimum=1),
        bp("depth_of_discharge_bp"),
        integer("cycle_life", minimum=1),
        enum("chemistry", ("lfp", "nmc", "lead_acid", "sodium")),
        cents("unit_price_cents", minimum=0),
        integer("warranty_years", minimum=0),
    ),
    states=("listed", "preferred", "discontinued"),
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    summary_fields=("manufacturer", "model_code", "capacity_wh"),
)


def register(catalog: Catalog) -> None:
    catalog.register(PANEL_MODEL)
    catalog.register(INVERTER_MODEL)
    catalog.register(BATTERY_MODEL)
