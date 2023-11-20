"""Battery dispatch: schedules and executed dispatch events.

A schedule states the intended charge/discharge windows for a site
battery; each event records what actually ran, so planned versus
executed energy can be reconciled rather than assumed.
"""

from __future__ import annotations

from solarline.declarations import Entity, bp, cents, day, enum, integer, ref, text

DISPATCH_SCHEDULE = Entity(
    name="dispatch_schedule",
    fields=(
        ref("site_id", "site"),
        ref("battery_model_id", "battery_model"),
        day("valid_from"),
        day("valid_until"),
        enum("strategy", ("peak_shaving", "arbitrage", "reserve", "self_consumption")),
        integer("charge_window_start_minute", minimum=0, maximum=1439),
        integer("discharge_window_start_minute", minimum=0, maximum=1439),
        bp("reserve_floor_bp"),
        integer("max_cycles_per_day", minimum=1),
    ),
    states=("draft", "active", "suspended", "retired"),
    transitions={
        "draft": ("active", "retired"),
        "active": ("suspended", "retired"),
        "suspended": ("active", "retired"),
        "retired": (),
    },
    readonly_fields=("site_id", "battery_model_id"),
    summary_fields=("site_id", "strategy", "valid_until"),
)

DISPATCH_EVENT = Entity(
    name="dispatch_event",
    fields=(
        ref("schedule_id", "dispatch_schedule"),
        day("event_on"),
        enum("direction", ("charge", "discharge", "reserve_hold")),
        integer("energy_wh", minimum=0),
        integer("peak_power_w", minimum=0),
        bp("starting_soc_bp"),
        bp("ending_soc_bp"),
        cents("revenue_cents"),
        text("trigger"),
    ),
    states=("planned", "executed", "curtailed", "failed", "cancelled"),
    transitions={
        "planned": ("executed", "curtailed", "failed", "cancelled"),
        "executed": (),
        "curtailed": (),
        "failed": (),
        "cancelled": (),
    },
    readonly_fields=("schedule_id",),
    summary_fields=("schedule_id", "event_on", "direction", "energy_wh"),
)

ENTITIES = (DISPATCH_SCHEDULE, DISPATCH_EVENT)
