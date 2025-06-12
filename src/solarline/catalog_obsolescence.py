"""Obsolescence and spares planning for long-life plant.

Inverters are discontinued long before panels retire.  Notices
state the last order day, last-time buys size cover to end of
life, forecasts state demand against stock, and supersessions
name the part that replaces the part.
"""

from __future__ import annotations

from solarline import declarations

OBSOLESCENCE_NOTICE = declarations.seated(
    "engineering",
    name="obsolescence_notice",
    fields=(
        declarations.text("part_ref"),
        declarations.text("manufacturer"),
        declarations.day("notice_on"),
        declarations.day("last_order_on"),
        declarations.enum("severity", ("critical", "major", "minor")),
    ),
    states=("received", "assessed", "actioned"),
    transitions={
        "received": ("assessed",),
        "assessed": ("actioned",),
        "actioned": (),
    },
    readonly_fields=("part_ref", "manufacturer", "notice_on"),
    summary_fields=("part_ref", "manufacturer", "last_order_on", "severity"),
)

LAST_TIME_BUY = declarations.seated(
    "finance",
    name="last_time_buy",
    fields=(
        declarations.ref("notice_id", "obsolescence_notice"),
        declarations.integer("quantity", minimum=0),
        declarations.cents("unit_cost_cents"),
        declarations.day("order_by_on"),
        declarations.integer("cover_years", minimum=0),
    ),
    states=("proposed", "approved", "ordered", "received"),
    transitions={
        "proposed": ("approved",),
        "approved": ("ordered",),
        "ordered": ("received",),
        "received": (),
    },
    readonly_fields=("notice_id",),
    summary_fields=("notice_id", "quantity", "order_by_on", "cover_years"),
)

SPARE_FORECAST = declarations.seated(
    "engineering",
    name="spare_forecast",
    fields=(
        declarations.text("part_ref"),
        declarations.integer("installed_base", minimum=0),
        declarations.bp("annual_failure_bp"),
        declarations.integer("stock_on_hand", minimum=0),
        declarations.integer("horizon_years", minimum=0),
    ),
    states=("draft", "issued", "superseded"),
    transitions={
        "draft": ("issued",),
        "issued": ("superseded",),
        "superseded": (),
    },
    readonly_fields=("part_ref",),
    summary_fields=("part_ref", "installed_base", "stock_on_hand", "horizon_years"),
)

SUPERSESSION = declarations.seated(
    "engineering",
    name="supersession",
    fields=(
        declarations.text("old_part_ref"),
        declarations.text("new_part_ref"),
        declarations.enum("compatibility", ("drop_in", "adapter", "rewire", "none")),
        declarations.day("effective_on"),
        declarations.text("notes"),
    ),
    states=("proposed", "approved", "effective"),
    transitions={
        "proposed": ("approved",),
        "approved": ("effective",),
        "effective": (),
    },
    readonly_fields=("old_part_ref", "new_part_ref"),
    summary_fields=("old_part_ref", "new_part_ref", "compatibility", "effective_on"),
)

ENTITIES = (OBSOLESCENCE_NOTICE, LAST_TIME_BUY, SPARE_FORECAST, SUPERSESSION)
